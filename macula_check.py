import csv, glob, os, xml.etree.ElementTree as ET
from collections import Counter
def boxes(path):
    out = []
    if os.path.exists(path):
        for o in ET.parse(path).getroot().iter("object"):
            b = o.find("bndbox"); out.append((o.findtext("name").strip().lower(), *[float(b.findtext(k)) for k in ("xmin", "ymin", "xmax", "ymax")]))
    return out
# index exudate annotations by image number, wherever the folder is and however the files are named
key = lambda name: int("".join(c for c in os.path.splitext(os.path.basename(name))[0] if c.isdigit()) or -1)
xml = [p for p in glob.glob("**/*.xml", recursive=True) if "fovea" not in os.path.dirname(p).lower()]
exu = {key(p): p for p in xml}
print("exudate files:", len(xml), "in", dict(Counter(os.path.dirname(p) for p in xml)), "e.g.", sorted(xml)[:2])
if not xml or len(exu) != len(xml):
    print("folders here:", {d: len(f) for d, _, f in os.walk(".")}); raise SystemExit("STOP: exudate files not found or not uniquely numbered")
rows = list(csv.reader(open(glob.glob("originalImages/drLabels.csv")[0], encoding="utf-8-sig")))[1:]
names, skip, res = Counter(), Counter(), []
for r in rows:
    s = os.path.splitext(r[0].strip())[0]; g = [int(float(v)) for v in r[2:5]]
    if g[0] == 5: skip["laser"] += 1; continue
    of, ex = boxes(f"odFoveaLabels/{s}.xml"), boxes(exu.get(key(s), ""))
    names.update("od:" + b[0] for b in of); names.update("ex:" + b[0] for b in ex)
    fov = [b for b in of if "fovea" in b[0]]; od = [b for b in of if "fovea" not in b[0]]
    d = None; hard = [b for b in ex if b[0] == "ex"]
    if key(s) not in exu: skip["no exudate file"] += 1
    if not fov or not od: skip["no fovea or disc"] += 1; d = "NA"
    elif hard:
        x, y = (fov[0][1] + fov[0][3]) / 2, (fov[0][2] + fov[0][4]) / 2
        dd = ((od[0][3] - od[0][1]) + (od[0][4] - od[0][2])) / 2
        edge = min((max(b[1] - x, 0, x - b[3]) ** 2 + max(b[2] - y, 0, y - b[4]) ** 2) ** .5 for b in hard) / dd
        cen = min((((b[1] + b[3]) / 2 - x) ** 2 + ((b[2] + b[4]) / 2 - y) ** 2) ** .5 for b in hard) / dd
        d = (edge, cen)
    res.append((s, *g, len(hard), d))
print("label names:", dict(names)); print("skipped / missing:", dict(skip)); print("images analysed:", len(res))
if not any(r[4] for r in res): raise SystemExit("STOP: no hard exudates were read, so the counts would be meaningless")
def m2(d, i): return isinstance(d, tuple) and d[i] <= 1
print("\nICDR AAO Scottish | images | any hard exudate | within 1 DD (box edge) | within 1 DD (box centre) | no fovea/disc")
for k in sorted({r[1:4] for r in res}):
    q = [r for r in res if r[1:4] == k]
    print(*k, "|", len(q), "|", sum(r[4] > 0 for r in q), "|", sum(m2(r[5], 0) for r in q), "|", sum(m2(r[5], 1) for r in q), "|", sum(r[5] == "NA" for r in q))
for i, n in ((0, "edge"), (1, "centre")):
    a = [r[1] >= 2 for r in res]; b = [r[3] >= 3 or m2(r[5], i) for r in res]
    print(f"\n{n}: AI rule refers {sum(a)}; Scottish R3+ or M2 refers {sum(b)}; AI only {sum(p and not q for p, q in zip(a, b))}; Scottish only {sum(q and not p for p, q in zip(a, b))}")
csv.writer(open("per_image.csv", "w", newline="")).writerows([["image", "ICDR", "AAO", "Scottish", "hard_exudates", "edge_DD", "centre_DD"]] + [[*r[:5], *(r[5] if isinstance(r[5], tuple) else (r[5] or "", r[5] or ""))] for r in res])
