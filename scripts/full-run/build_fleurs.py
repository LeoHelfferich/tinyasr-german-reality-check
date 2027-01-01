import csv, random, json, shutil, os
import soundfile as sf
rows = list(csv.reader(open('data/fleurs_de_test.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
mini = {t['fleurs_file'] for t in json.load(open('results/mini-probe/testset.json')) if 'fleurs_file' in t}
by_sid = {}
for r in rows:
    sid, fn, raw, norm, chars, nsamp, gender = r[:7]
    by_sid.setdefault(sid, []).append((fn, raw, int(nsamp)/16000, gender))
# one recording per sentence id: first listed
cands = []
for sid, lst in by_sid.items():
    fn, raw, dur, gender = lst[0]
    if 6.0 <= dur <= 14.0 and fn not in mini:
        cands.append({'sid': sid, 'file': fn, 'ref': raw, 'dur': round(dur,2), 'gender': gender})
cands.sort(key=lambda c: c['sid'] + c['file'])
rng = random.Random(20261230)
rng.shuffle(cands)
picked = cands[:40]  # all de_de test rows are labelled MALE
b1, b4 = picked[:20], picked[20:40]
assert len(b1) == 20 and len(b4) == 20
assert not ({c['sid'] for c in b1} & {c['sid'] for c in b4})
os.makedirs('audio/full-run', exist_ok=True); os.makedirs('audio/full-run/src_clean', exist_ok=True)
out = []
for blk, lst in [('b1', b1), ('b4', b4)]:
    for i, c in enumerate(lst, 1):
        cid = f'{blk}_{i:02d}'
        src = f'data/fleurs/test/{c["file"]}'
        x, sr = sf.read(src)
        assert sr == 16000
        if blk == 'b1':
            sf.write(f'audio/full-run/{cid}.wav', x, 16000, subtype='PCM_16')
        else:
            sf.write(f'audio/full-run/src_clean/{cid}_clean.wav', x, 16000, subtype='PCM_16')
        out.append({'id': cid, 'block': '1_hochdeutsch' if blk=='b1' else '4_telefon', 'source': 'fleurs' if blk=='b1' else 'fleurs+ffmpeg', 'fleurs_file': c['file'], 'fleurs_sid': c['sid'], 'gender': c['gender'], 'dur': c['dur'], 'ref': c['ref']})
json.dump(out, open('results/full-run/fleurs_selection.json','w'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(cands), Counter((o['block'], o['gender']) for o in out))
for o in out: print(o['id'], o['gender'], o['dur'], o['ref'][:70])
