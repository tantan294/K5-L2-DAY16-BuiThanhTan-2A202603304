"""Bước 2–3 (Người 2): ghép điều kiện đã kiểm bằng mắt thành evidence/observations.csv.

Chạy từ thư mục gốc của bài:
    python scripts/02_observations.py

Đầu vào:  work/image_conditions.csv  (sample_id,thoi_diem,thoi_tiet; gán theo TỪNG ẢNH)
          data_manifest.csv, evidence/quota.csv
Đầu ra:   evidence/observations.csv  (chỉ ảnh role=pool; scene_id = group_id)
Để trống một trong hai cột điều kiện thì cell_id = unknown.
Script in bảng ảnh / cảnh / chỉ tiêu / thiếu để dùng cho kế hoạch thu bù (bước 7).
"""
import collections, csv, pathlib, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
THOI_DIEM = {"ngay", "hoanghon", "dem"}
THOI_TIET = {"quang", "may", "mua", "suong", "tuyet"}

def read(path):
    with open(ROOT / path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

cond = {}
for r in read("work/image_conditions.csv"):
    sid, t, w = r["sample_id"], r["thoi_diem"].strip(), r["thoi_tiet"].strip()
    if sid in cond:
        sys.exit(f"Trùng sample_id trong image_conditions.csv: {sid}")
    if (t and t not in THOI_DIEM) or (w and w not in THOI_TIET):
        sys.exit(f"Giá trị lạ ở {sid}: {t!r}, {w!r}")
    cond[sid] = f"{t}_{w}" if t and w else "unknown"

pool = [r for r in read("data_manifest.csv") if r["role"] == "pool"]
missing = [r["sample_id"] for r in pool if r["sample_id"] not in cond]
if missing:
    sys.exit(f"Thiếu điều kiện cho {len(missing)} ảnh pool, ví dụ {missing[:3]}")

quota = {r["cell_id"]: int(r["target"]) for r in read("evidence/quota.csv")}
imgs, scenes = collections.Counter(), collections.defaultdict(set)
for r in pool:
    c = cond[r["sample_id"]]
    imgs[c] += 1
    if r["group_id"] != "unknown":
        scenes[c].add(r["group_id"])
no_target = sorted(c for c in imgs if c != "unknown" and c not in quota)
if no_target:
    sys.exit(f"Ô có ảnh nhưng không có trong quota.csv: {no_target}")

with open(ROOT / "evidence/observations.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["sample_id", "cell_id", "scene_id"])
    for r in pool:
        w.writerow([r["sample_id"], cond[r["sample_id"]], r["group_id"]])

print("| Ô | Số ảnh | Số cảnh | Chỉ tiêu | Thiếu nếu đếm ảnh | Thiếu nếu đếm cảnh |")
print("| --- | ---: | ---: | ---: | ---: | ---: |")
tot_i = tot_s = 0
for c, t in quota.items():
    gi, gs = max(0, t - imgs[c]), max(0, t - len(scenes[c]))
    tot_i += gi; tot_s += gs
    print(f"| `{c}` | {imgs[c]} | {len(scenes[c])} | {t} | {gi} | {gs} |")
print(f"| **Tổng** | {sum(imgs[c] for c in quota)} | — | {sum(quota.values())} | **{tot_i}** | **{tot_s}** |")
print(f"\nunknown: {imgs['unknown']} ảnh | tổng {len(pool)} ảnh, {len({r['group_id'] for r in pool})} cảnh khác nhau, "
      f"{sum(len(scenes[c]) for c in quota)} lượt cảnh-ô")
