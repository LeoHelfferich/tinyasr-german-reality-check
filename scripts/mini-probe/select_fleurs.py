import csv, random
rows = list(csv.reader(open("data/fleurs_de_test.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
seen = {}
for r in rows:
    sid, fn, raw, norm, chars, nsamp, gender = r[:7]
    if sid in seen: continue
    seen[sid] = (fn, raw, int(nsamp)/16000, gender)
from collections import Counter
print(Counter(v[3] for v in seen.values()))
cands = [(sid,)+v for sid,v in seen.items() if 6.0 <= v[2] <= 14.0]
random.seed(20261230)
random.shuffle(cands)
fem = [c for c in cands if c[4]=="FEMALE"][:4]
male = [c for c in cands if c[4]=="MALE"][:4]
for i,(f,m) in enumerate(zip(fem,male)):
    print("F", f); print("M", m)
