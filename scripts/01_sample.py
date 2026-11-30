"""Bước 1 Bùi Thanh Tân: lấy mẫu từ BDD100K 100K val và tạo data_manifest.csv.

Chạy từ thư mục gốc của bài:
    python scripts/01_sample.py --src D:/archive

Đơn vị gom nhóm: mỗi ảnh BDD100K 100K là 1 khung hình của 1 video 40 giây.
Ảnh có cùng tiền tố tên tệp (8 ký tự hex đầu, ví dụ "bcaf73c1-...") có chung
xe/camera/kính chắn gió, nên được coi là cùng một phiên thu (group_id).
Đây là suy luận từ cách đặt tên, không phải mã chính thức của BDD100K,
nên scene_basis là "estimate" cho tới khi nhóm kiểm bằng mắt.

Tách dev/pool theo phiên thu: không phiên nào có ảnh ở cả hai tập.
"""
import argparse, collections, csv, hashlib, json, pathlib, random, shutil

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="D:/archive", help="thư mục archive BDD100K")
ap.add_argument("--seed", type=int, default=16)
ap.add_argument("--pool-images", type=int, default=240)
ap.add_argument("--dev-images", type=int, default=60)
ap.add_argument("--rights-status", default="review", choices=["allowed", "review", "blocked"],
                help="đổi thành allowed SAU KHI đã đọc điều khoản BDD100K")
ap.add_argument("--checked-by", default="", help="tên người đã kiểm quyền")
ap.add_argument("--checked-on", default="", help="ngày kiểm quyền, YYYY-MM-DD")
ap.add_argument("--source-url", default="https://bdd-data.berkeley.edu/", help="nơi đã tải bản lưu trữ")
ap.add_argument("--license-ref", default="BDD100K License (xem trang tai chinh thuc)", help="tên hoặc URL điều khoản đã đọc")
args = ap.parse_args()

SRC = pathlib.Path(args.src)
IMG_DIR = SRC / "bdd100k/bdd100k/images/100k/val"
LABELS = SRC / "bdd100k_labels_release/bdd100k/labels/bdd100k_labels_images_val.json"
ROOT = pathlib.Path(__file__).resolve().parents[1]          # thư mục D/
OUT_IMG = ROOT / "data/images"
WORK = ROOT / "work"

labels = json.load(open(LABELS, encoding="utf-8"))
attrs = {r["name"]: r["attributes"] for r in labels}
sessions = collections.defaultdict(list)
for name in sorted(attrs):
    if (IMG_DIR / name).exists():
        sessions[name.split("-")[0]].append(name)

keys = sorted(sessions)
random.Random(args.seed).shuffle(keys)
pool, dev, n_pool, n_dev = [], [], 0, 0
for k in keys:
    if n_pool < args.pool_images:
        pool.append(k); n_pool += len(sessions[k])
    elif n_dev < args.dev_images:
        dev.append(k); n_dev += len(sessions[k])
    else:
        break

if OUT_IMG.exists():
    shutil.rmtree(OUT_IMG)
OUT_IMG.mkdir(parents=True)
WORK.mkdir(exist_ok=True)

rows, attr_rows = [], []
for role, ks in (("pool", pool), ("dev", dev)):
    for k in ks:
        for name in sessions[k]:
            sid = f"img-{len(rows) + 1:04d}"
            src = IMG_DIR / name
            shutil.copyfile(src, OUT_IMG / f"{sid}.jpg")
            rows.append(dict(
                sample_id=sid, source_name="BDD100K (ban 100K, tap val)",
                source_url=args.source_url, source_version="100k-val; nhan bdd100k_labels_release",
                source_item_id=name, access_date="2026-11-30", license_ref=args.license_ref,
                rights_status=args.rights_status, approved_use="lab Day16, nghien cuu phi thuong mai",
                rights_checked_on=args.checked_on, rights_checked_by=args.checked_by,
                share_allowed="no", transformations="none",
                checksum="sha256:" + hashlib.sha256(src.read_bytes()).hexdigest(),
                role=role, group_id=k))
            a = attrs[name]
            attr_rows.append(dict(sample_id=sid, role=role, group_id=k, source_item_id=name,
                                  timeofday=a.get("timeofday", ""), weather=a.get("weather", ""),
                                  scene=a.get("scene", "")))

with open(ROOT / "data_manifest.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(WORK / "label_attributes.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(attr_rows[0])); w.writeheader(); w.writerows(attr_rows)

def summary(role, ks):
    sizes = [len(sessions[k]) for k in ks]
    return f"{role}: {sum(sizes)} ảnh, {len(ks)} phiên thu, {sum(s > 1 for s in sizes)} phiên có >1 ảnh, lớn nhất {max(sizes)} ảnh"
print(summary("pool", pool)); print(summary("dev", dev))
print("Đã ghi:", ROOT / "data_manifest.csv", "|", WORK / "label_attributes.csv", "|", OUT_IMG)
