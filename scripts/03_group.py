"""Bước 4 (Người 3): gộp ảnh gần trùng bằng CLIP, chọn ngưỡng trên dev, chạy trên pool.

Chạy từ thư mục gốc của bài:
    python scripts/03_group.py                 # quét ngưỡng trên dev, tự chốt, gộp pool
    python scripts/03_group.py --threshold 0.2 # ép ngưỡng (vẫn ghi bảng dev)

Đầu ra:
    work/embeddings.npy       cache embedding (đã gitignore); xóa file để tính lại
    work/threshold_dev.csv    kết quả quét ngưỡng trên dev
    work/clusters.csv         sample_id,cluster cho pool (đầu vào của bước 5, 6)

Nhãn "đúng" để chấm là group_id (phiên thu, scene_basis=estimate).
Ngưỡng chỉ chọn trên dev. Pool không dùng để chọn ngưỡng.
"""
import argparse, csv, os, pathlib, sys
os.environ.setdefault("USE_TF", "0")        # chỉ dùng torch; tránh transformers nạp TensorFlow bị lỗi DLL
os.environ.setdefault("USE_TORCH", "1")
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--model", default="openai/clip-vit-base-patch32")
ap.add_argument("--threshold", type=float, default=None, help="bỏ qua tự chọn, dùng ngưỡng này")
ap.add_argument("--grid", default="0.02,0.05,0.08,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.50",
                help="các ngưỡng cosine-distance thử trên dev")
ap.add_argument("--batch", type=int, default=32)
args = ap.parse_args()

IMG = ROOT / "data/images"
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
man = list(csv.DictReader(open(ROOT / "data_manifest.csv", encoding="utf-8")))
missing = [r["sample_id"] for r in man if not (IMG / f"{r['sample_id']}.jpg").exists()]
if missing:
    sys.exit(f"Thiếu {len(missing)} ảnh trong {IMG} (ví dụ {missing[:3]}). Chạy 01_sample.py trước.")

# ---------- 1. Embedding (có cache) ----------
cache = WORK / "embeddings.npy"
ids_file = WORK / "embeddings_ids.txt"
ids = [r["sample_id"] for r in man]
if cache.exists() and ids_file.exists() and ids_file.read_text().split() == ids:
    X = np.load(cache)
    print("Dùng cache embedding:", cache)
else:
    import torch, transformers
    from PIL import Image
    from transformers import CLIPModel, CLIPProcessor
    print("torch", torch.__version__, "| transformers", transformers.__version__)
    model = CLIPModel.from_pretrained(args.model).eval()
    proc = CLIPProcessor.from_pretrained(args.model)
    out = []
    with torch.no_grad():
        for i in range(0, len(ids), args.batch):
            ims = [Image.open(IMG / f"{s}.jpg").convert("RGB") for s in ids[i:i + args.batch]]
            e = model.get_image_features(**proc(images=ims, return_tensors="pt"))
            if not torch.is_tensor(e):                       # transformers bản mới có thể trả object
                e = getattr(e, "pooler_output", None) if getattr(e, "pooler_output", None) is not None else e[0]
            out.append(torch.nn.functional.normalize(e, dim=-1).numpy())
            print(f"  {min(i + args.batch, len(ids))}/{len(ids)}", end="\r")
    X = np.concatenate(out)
    np.save(cache, X); ids_file.write_text("\n".join(ids))
    print("\nĐã lưu embedding:", cache, X.shape)

# ---------- 2. Gộp + chấm theo cặp ----------
from sklearn.cluster import AgglomerativeClustering
import sklearn
print("scikit-learn", sklearn.__version__)

def cluster(idx, t):
    return AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average",
                                   distance_threshold=t).fit_predict(X[idx])

def score(idx, lab):
    """Đếm cặp ảnh: grouped = cùng cụm, same = cùng group_id (phiên thu)."""
    g = np.array([man[i]["group_id"] for i in idx])
    same = g[:, None] == g[None, :]
    grp = lab[:, None] == lab[None, :]
    iu = np.triu_indices(len(idx), k=1)
    s, p = same[iu], grp[iu]
    tp, fp, fn = int((s & p).sum()), int((~s & p).sum()), int((s & ~p).sum())
    prec = tp / (tp + fp) if tp + fp else 1.0
    rec = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return tp, fp, fn, prec, rec, f1

dev = [i for i, r in enumerate(man) if r["role"] == "dev"]
pool = [i for i, r in enumerate(man) if r["role"] == "pool"]
n_sess_dev = len({man[i]["group_id"] for i in dev})
print(f"dev: {len(dev)} ảnh, {n_sess_dev} phiên | pool: {len(pool)} ảnh, {len({man[i]['group_id'] for i in pool})} phiên")

rows = []
for t in [float(x) for x in args.grid.split(",")]:
    lab = cluster(dev, t)
    tp, fp, fn, pr, rc, f1 = score(dev, lab)
    rows.append(dict(threshold=t, n_clusters=len(set(lab)), n_sessions=n_sess_dev,
                     true_pairs=tp + fn, merged_correct=tp, merged_wrong=fp, missed=fn,
                     precision=round(pr, 3), recall=round(rc, 3), f1=round(f1, 3)))
with open(WORK / "threshold_dev.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("\nQuét ngưỡng trên DEV (work/threshold_dev.csv):")
print(f"{'t':>5} {'cụm':>4} {'phiên':>5} {'cặp thật':>8} {'gộp đúng':>8} {'gộp sai':>7} {'bỏ sót':>6} {'P':>6} {'R':>6} {'F1':>6}")
for r in rows:
    print(f"{r['threshold']:>5} {r['n_clusters']:>4} {r['n_sessions']:>5} {r['true_pairs']:>8} {r['merged_correct']:>8} "
          f"{r['merged_wrong']:>7} {r['missed']:>6} {r['precision']:>6} {r['recall']:>6} {r['f1']:>6}")

# ---------- 3. Chốt ngưỡng ----------
if args.threshold is not None:
    T, why = args.threshold, "chỉ định bằng --threshold"
else:
    # Tiêu chí: F1 cao nhất; hòa thì chọn ngưỡng nhỏ hơn (ít gộp sai hơn).
    best = max(rows, key=lambda r: (r["f1"], -r["threshold"]))
    T, why = best["threshold"], f"F1 cao nhất trên dev ({best['f1']}), hòa thì lấy ngưỡng nhỏ hơn"
print(f"\nNgưỡng chốt: {T} ({why}). Không đổi sau bước này.")

# ---------- 4. Chạy pool ----------
lab = cluster(pool, T)
with open(WORK / "clusters.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["sample_id", "cluster"])
    for i, c in zip(pool, lab):
        w.writerow([man[i]["sample_id"], f"cl-{c}"])
tp, fp, fn, pr, rc, f1 = score(pool, lab)
print(f"POOL @ {T}: {len(set(lab))} cụm / {len({man[i]['group_id'] for i in pool})} phiên | "
      f"gộp đúng {tp}, gộp sai {fp}, bỏ sót {fn} | P={pr:.3f} R={rc:.3f} F1={f1:.3f}")
print("Đã ghi:", WORK / "clusters.csv")
