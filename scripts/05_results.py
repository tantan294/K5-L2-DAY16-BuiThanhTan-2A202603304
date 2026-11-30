"""Bước 6 (Người 5): bảng đối chứng và kiểm tra trước khi nộp. Chỉ đọc, không ghi tệp nào.

Chạy từ thư mục gốc của bài:
    python scripts/05_results.py

Ba cách đếm trên cùng tập ảnh pool và cùng các ô trong quota.csv:
    ảnh   : đối chứng, mỗi ảnh tính 1
    phiên : đề xuất, mỗi scene_id trong observations.csv tính 1
    cụm   : chỉ để đối chiếu, mỗi cụm CLIP trong work/clusters.csv tính 1
"""
import collections, csv, json, pathlib, re, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(path):
    with open(ROOT / path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


manifest = {r["sample_id"]: r for r in read("data_manifest.csv")}
obs = read("evidence/observations.csv")
quota = {r["cell_id"]: int(r["target"]) for r in read("evidence/quota.csv")}
cluster = {r["sample_id"]: r["cluster"] for r in read("work/clusters.csv")}
pairs = read("evidence/pairs.csv")

print("| Ô | Chỉ tiêu | Ảnh | Phiên | Cụm CLIP | Thiếu theo ảnh | Thiếu theo phiên | Thiếu theo cụm |")
print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
short = [0, 0, 0]
cells_short = [0, 0, 0]
for cell, target in quota.items():
    rows = [r for r in obs if r["cell_id"] == cell]
    counts = [
        len({r["sample_id"] for r in rows}),
        len({r["scene_id"] for r in rows if r["scene_id"] != "unknown"}),
        len({cluster[r["sample_id"]] for r in rows}),
    ]
    gaps = [max(0, target - n) for n in counts]
    for i, g in enumerate(gaps):
        short[i] += g
        cells_short[i] += g > 0
    print(f"| `{cell}` | {target} | " + " | ".join(map(str, counts + gaps)) + " |")
print(f"| **Tổng thiếu** | {sum(quota.values())} | | | | **{short[0]}** | **{short[1]}** | **{short[2]}** |")
print(f"\nSố ô thiếu (ảnh / phiên / cụm): {cells_short[0]} / {cells_short[1]} / {cells_short[2]} trên {len(quota)} ô")
images = {r["sample_id"] for r in obs}
print(f"Pool: {len(images)} ảnh, {len({r['scene_id'] for r in obs} - {'unknown'})} phiên, "
      f"{len({cluster[s] for s in images})} cụm CLIP, "
      f"{sum(r['cell_id'] == 'unknown' for r in obs)} dòng cell_id=unknown")

# ---------- Kiểm tra trước khi nộp ----------
problems = []
ids = images | {r[k] for r in pairs for k in ("left_id", "right_id")}
if ids - set(manifest):
    problems.append(f"{len(ids - set(manifest))} sample_id trong evidence/ không có trong manifest")
extra = {r["cell_id"] for r in obs} - set(quota) - {"unknown"}
if extra:
    problems.append(f"cell_id không có trong quota.csv: {sorted(extra)}")
pool = {s for s, r in manifest.items() if r["role"] == "pool"}
if images != pool:
    problems.append("observations.csv không đúng danh sách ảnh pool")
stale = sum((r["grouped"] == "true") != (cluster[r["left_id"]] == cluster[r["right_id"]]) for r in pairs)
if stale:
    problems.append(f"{stale} dòng pairs.csv có cột grouped lệch với work/clusters.csv")
if not pairs:
    problems.append("pairs.csv đang trống")

sub = json.loads((ROOT / "submission.json").read_text(encoding="utf-8-sig"))
if not sub["group_id"]:
    problems.append("submission.json: chưa có group_id (mã nhóm)")
if sub["status"] != "completed":
    problems.append(f"submission.json: status đang là '{sub['status']}'")

report = (ROOT / "README.md").read_text(encoding="utf-8-sig").split("## Khung báo cáo nộp bài", 1)[-1]
for n in re.findall(r"\[(?:CẦN ĐIỀN|Ghi |Nêu |Mô tả )[^\]]*\]", report):
    problems.append(f"README còn chỗ chưa điền: {n}")

print("\nCòn phải xử lý:" if problems else "\nKhông phát hiện lỗi tự động.")
for p in problems:
    print(" -", p)
