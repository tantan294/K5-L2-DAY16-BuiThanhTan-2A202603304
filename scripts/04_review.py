"""Bước 5 (Người 4): lấy mẫu cặp ảnh, tạo trang chấm, ghi evidence/pairs.csv, so hai lần chấm.

Chạy từ thư mục gốc của bài:
    python scripts/04_review.py                         # tạo work/review_pairs.csv và work/review.html
    python scripts/04_review.py --hints FILE            # như trên, hiện thêm nhãn và ghi chú trong FILE để người xem lại
    python scripts/04_review.py --apply FILE            # ghi nhãn trong FILE vào evidence/pairs.csv
    python scripts/04_review.py --compare FILE1 FILE2   # đếm cặp bất đồng giữa hai lần chấm

FILE có các cột pair_no,left_id,right_id,near_duplicate,rater,note (review.html xuất ra đúng dạng này).

Mẫu (chỉ trong pool, seed cố định nên chạy lại ra đúng danh sách cũ):
    A  CLIP gộp, cùng phiên       : lấy hết
    B  CLIP gộp, khác phiên       : mỗi cụm 1 cặp ngẫu nhiên, để cụm lớn không lấn hết mẫu
    C  CLIP không gộp, cùng phiên : 20 cặp ngẫu nhiên, để tìm ca bỏ sót
Thứ tự cặp và vị trí trái/phải được xáo. review_pairs.csv và review.html không ghi nhóm và không ghi
CLIP có gộp hay không, để người chấm không bị ảnh hưởng. Nhóm và cột grouped tính lại từ clusters.csv.

Không chấm cặp CLIP không gộp, khác phiên, nên mẫu không cho biết recall trên toàn pool.
"""
import argparse, collections, csv, itertools, json, pathlib, random, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=16)
ap.add_argument("--n-missed", type=int, default=20, help="số cặp nhóm C")
ap.add_argument("--hints", metavar="FILE", help="không dùng khi chấm độc lập")
ap.add_argument("--apply", metavar="FILE")
ap.add_argument("--compare", nargs=2, metavar="FILE")
args = ap.parse_args()


def read(path):
    with open(ROOT / path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


group = {r["sample_id"]: r["group_id"] for r in read("data_manifest.csv") if r["role"] == "pool"}
cluster = {r["sample_id"]: r["cluster"] for r in read("work/clusters.csv")}
if set(group) != set(cluster):
    sys.exit("clusters.csv và manifest không cùng danh sách ảnh pool.")


def stratum(a, b):
    g, s = cluster[a] == cluster[b], group[a] == group[b]
    return "A" if g and s else "B" if g else "C" if s else "D"


NAME = {"A": "gộp, cùng phiên", "B": "gộp, khác phiên", "C": "không gộp, cùng phiên"}
rng = random.Random(args.seed)
pop = collections.defaultdict(list)
for a, b in itertools.combinations(sorted(group), 2):
    pop[stratum(a, b)].append((a, b))
by_cluster = collections.defaultdict(list)
for p in pop["B"]:
    by_cluster[cluster[p[0]]].append(p)
chosen = list(pop["A"])
chosen += [rng.choice(by_cluster[c]) for c in sorted(by_cluster)]
chosen += rng.sample(pop["C"], min(args.n_missed, len(pop["C"])))
rng.shuffle(chosen)
sample = [(i, *((a, b) if rng.random() < 0.5 else (b, a))) for i, (a, b) in enumerate(chosen, 1)]


def load(path):
    """Đọc tệp nhãn, dừng nếu không đủ hoặc không đúng danh sách cặp trong mẫu."""
    rows = read(path)
    want = {(str(n), a, b) for n, a, b in sample}
    got = [(r["pair_no"], r["left_id"], r["right_id"]) for r in rows]
    if len(got) != len(set(got)) or set(got) != want:
        sys.exit(f"{path}: danh sách cặp không khớp mẫu (thiếu {len(want - set(got))}, lạ {len(set(got) - want)}).")
    bad = [r["pair_no"] for r in rows if r["near_duplicate"] not in ("true", "false")]
    if bad:
        sys.exit(f"{path}: near_duplicate phải là true hoặc false, xem cặp {bad}.")
    return {int(r["pair_no"]): r for r in rows}


def table(labels):
    for s in "ABC":
        v = [labels[n]["near_duplicate"] == "true" for n, a, b in sample if stratum(a, b) == s]
        print(f"  {s} ({NAME[s]}): tổng {len(pop[s])}, kiểm {len(v)}, gần trùng {sum(v)}, không {len(v) - sum(v)}")


HTML = """<!doctype html><meta charset="utf-8"><title>Chấm cặp gần trùng</title>
<style>body{font:15px system-ui;margin:16px;background:#f4f5f7}
header{position:sticky;top:0;background:#fff;padding:10px;border-bottom:1px solid #ccc}
section{background:#fff;margin:14px 0;padding:10px;border-radius:8px}
section div{display:flex;gap:8px}img{width:49%}button.on{background:#1456d9;color:#fff}input{padding:4px}</style>
<header>Người chấm <input id="who"> <b id="count"></b> <button id="out">Xuất CSV</button><br>
Gần trùng = cùng một chỗ, gần như cùng lúc, nhìn ra cùng vật cố định.
Chỉ giống xe, trời tối hay kiểu đường thì không tính.</header><main></main>
<script>
const P = __PAIRS__, H = __HINTS__, K = "day16-review-__SEED__" + (Object.keys(H).length ? "-hints" : ""), S = JSON.parse(localStorage[K] || "{}");
const who = document.querySelector("#who");
function save() {
  localStorage[K] = JSON.stringify(S);
  document.querySelector("#count").textContent = P.filter(p => S[p[0]].v).length + "/" + P.length;
}
for (const [n, a, b] of P) {
  const r = S[n] = S[n] || {}, e = document.createElement("section");
  e.innerHTML = `<p>Cặp ${n}: ${a} | ${b} <b>${H[n] || ""}</b></p>
    <div><img loading="lazy" src="../data/images/${a}.jpg"><img loading="lazy" src="../data/images/${b}.jpg"></div>
    <p><button data-v="true">Gần trùng</button> <button data-v="false">Không</button>
    <input placeholder="ghi chú" size="50"></p>`;
  const bs = [...e.querySelectorAll("button")], t = e.querySelector("input");
  const show = () => bs.forEach(x => x.classList.toggle("on", x.dataset.v === r.v));
  bs.forEach(x => x.onclick = () => { r.v = x.dataset.v; show(); save(); });
  t.value = r.note || "";
  t.oninput = () => { r.note = t.value; save(); };
  show();
  document.querySelector("main").append(e);
}
who.value = S.who || "";
who.oninput = () => { S.who = who.value; save(); };
document.querySelector("#out").onclick = () => {
  const left = P.filter(p => !S[p[0]].v).map(p => p[0]);
  if (left.length) return alert("Chưa chấm cặp: " + left.join(", "));
  if (!who.value.trim()) return alert("Chưa điền người chấm");
  const q = s => '"' + String(s || "").replace(/"/g, '""') + '"';
  const rows = P.map(([n, a, b]) => [n, a, b, S[n].v, q(S.who), q(S[n].note)].join(","));
  const l = document.createElement("a");
  l.href = URL.createObjectURL(new Blob(
    [["pair_no,left_id,right_id,near_duplicate,rater,note", ...rows].join("\\n") + "\\n"], {type: "text/csv"}));
  l.download = "review_labels.csv";
  l.click();
};
save();
</script>"""

if args.apply:
    labels = load(args.apply)
    with open(ROOT / "evidence/pairs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["left_id", "right_id", "grouped", "near_duplicate", "reference"])
        for n, a, b in sample:
            w.writerow([a, b, str(cluster[a] == cluster[b]).lower(), labels[n]["near_duplicate"],
                        f"{pathlib.PurePath(args.apply).as_posix()}#pair_no={n}"])
    print(f"Đã ghi evidence/pairs.csv: {len(sample)} cặp")
    table(labels)
elif args.compare:
    l1, l2 = (load(f) for f in args.compare)
    diff = [(n, a, b) for n, a, b in sample if l1[n]["near_duplicate"] != l2[n]["near_duplicate"]]
    print(f"Bất đồng: {len(diff)}/{len(sample)} cặp")
    for n, a, b in diff:
        print(f"  cặp {n}: {a} {b} | {l1[n]['near_duplicate']} / {l2[n]['near_duplicate']}")
else:
    with open(ROOT / "work/review_pairs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pair_no", "left_id", "right_id"])
        w.writerows(sample)
    hints, shown = {}, sample
    if args.hints:
        labels = load(args.hints)
        hints = {n: f"[{'gần trùng' if r['near_duplicate'] == 'true' else 'không'}] {r['note']}" for n, r in labels.items()}
        shown = sorted(sample, key=lambda p: (not labels[p[0]]["note"], labels[p[0]]["note"][:10], p[0]))
    html = (HTML.replace("__PAIRS__", json.dumps(shown)).replace("__SEED__", str(args.seed))
            .replace("__HINTS__", json.dumps(hints, ensure_ascii=False)))
    (ROOT / "work/review.html").write_text(html, encoding="utf-8")
    print(f"Đã tạo {len(sample)} cặp: work/review_pairs.csv, work/review.html")
