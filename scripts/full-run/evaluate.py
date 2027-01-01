import json, re, csv, os, sys
sys.path.insert(0, 'scripts/full-run')
src = open('scripts/mini-probe/evaluate.py').read()
# reuse normalization + wer from mini-probe unchanged
exec(src.split("ts = json.load(open('results/mini-probe/testset.json'))")[0])
from sentences import KEYS
def key_hit(h, label, pats):
    # num_norm strips leading zeros: 19:05 -> 19:5, 08:45 -> 8:45
    if label.startswith('Uhrzeit') and any(re.search(p, h) for p in pats):
        return True
    if label == 'Uhrzeit 19:05':
        return bool(re.search(r'\b19[:.]0?5\b', h))
    if label == 'Uhrzeit 16:00':
        return bool(re.search(r'\b16[:.]0{1,2}\b', h))
    if label.startswith('Vorwahl') or label.startswith('Rufnummer'):
        digits = re.sub(r'(?<=\d)\s+(?=\d)', '', h)
        return '9131456789' in digits
    return any(re.search(p, h) for p in pats)


ts = json.load(open('results/full-run/testset.json'))
blocks = ['1_hochdeutsch','2_denglisch','3_zahlen','4_telefon','5_leo_sauber','6_leo_telefon']
runs = {'TinyASR fr-de INT4': json.load(open('results/full-run/raw/raw_tinyasr_rep1.json'))}
for m in ['tiny','base','small','large-v3-turbo']:
    runs[f'faster-whisper {m} float32'] = json.load(open(f'results/full-run/raw/raw_whisper_{m}_float32.json'))

disk = {'TinyASR fr-de INT4': os.path.getsize('models/fr-de.tzf.gz')}
for m in ['tiny','base','small','large-v3-turbo']:
    d = f'models/fw-{m}'
    disk[f'faster-whisper {m} float32'] = sum(os.path.getsize(os.path.join(d,f)) for f in os.listdir(d) if os.path.isfile(os.path.join(d,f)))

results, keycheck = {}, {}
for name, rep in runs.items():
    hyp = {i['id']: i['text'] for i in rep['items']}
    row = {}
    for b in blocks + ['gesamt']:
        ids = [t for t in ts if b == 'gesamt' or t['block'] == b]
        ws, n = wer([surface(t['ref']) for t in ids], [surface(hyp[t['id']]) for t in ids])
        wn, nn = wer([num_norm(t['ref']) for t in ids], [num_norm(hyp[t['id']]) for t in ids])
        row[b] = {'wer_surface': ws, 'wer_numnorm': wn, 'ref_words_surface': n, 'ref_words_numnorm': nn, 'clips': len(ids)}
    audio = sum(i['audio_s'] for i in rep['items']); infer = sum(i['infer_s'] for i in rep['items'])
    row.update({'audio_s': audio, 'infer_s': infer, 'speed_x': audio/infer, 'peak_rss_mib': rep['peak_rss_kb']/1024,
                'disk_bytes': disk[name], 'disk_mb': disk[name]/1e6})
    # speed per block
    it = {i['id']: i for i in rep['items']}
    row['speed_by_block'] = {b: sum(it[t['id']]['audio_s'] for t in ts if t['block']==b)/sum(it[t['id']]['infer_s'] for t in ts if t['block']==b) for b in blocks}
    results[name] = row
    kc = {}
    for cid, ks in KEYS.items():
        h = ' '.join(num_norm(hyp[cid]))
        for label, pats in ks:
            kc[f'{cid}: {label}'] = key_hit(h, label, pats)
    keycheck[name] = kc

json.dump({'results': results, 'keycheck': keycheck,
           'notes': {'wer': 'corpus WER per block, fractions', 'speed': 'sum audio / sum inference time, excluding model load', 'peak_rss': 'max RSS of process incl. model'}},
          open('results/full-run/results.json','w'), ensure_ascii=False, indent=1)

with open('results/full-run/transcripts.csv','w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['id','block','source','reference'] + list(runs))
    hyps = {n: {i['id']: i['text'] for i in r['items']} for n, r in runs.items()}
    for t in ts:
        w.writerow([t['id'], t['block'], t['source'] + (f" ({t['voice']})" if t.get('voice') else ''), t['ref']] + [hyps[n][t['id']] for n in runs])

def pct(x): return f'{x*100:.1f}'
lines = []
hdr = '| Modell | ' + ' | '.join(['B1 Hochdeutsch','B2 Denglisch','B3 Zahlen','B4 Telefon','B5 Leo sauber','B6 Leo Telefon','Gesamt']) + ' | Tempo | Peak-RAM | Disk |'
lines.append(hdr); lines.append('|' + '---|'*(len(blocks)+5))
for name, r in results.items():
    cells = [f"{pct(r[b]['wer_numnorm'])} ({pct(r[b]['wer_surface'])})" for b in blocks+['gesamt']]
    lines.append(f"| {name} | " + ' | '.join(cells) + f" | {r['speed_x']:.1f}× | {r['peak_rss_mib']:.0f} MiB | {r['disk_mb']:.1f} MB |")
print('\n'.join(lines))
print()
for name, kc in keycheck.items():
    b3 = {k: v for k, v in kc.items() if k.startswith('b3')}
    leo = {k: v for k, v in kc.items() if k.startswith('leo')}
    leotel = {}
    print(name, f"B3 {sum(b3.values())}/{len(b3)}", 'miss:', [k for k,v in b3.items() if not v])
    print('   leo clean', f"{sum(leo.values())}/{len(leo)}", 'miss:', [k for k,v in leo.items() if not v])
# leo tel key check separately
print()
for name, rep in runs.items():
    hyp = {i['id']: i['text'] for i in rep['items']}
    res = {}
    for cid in ['leo_04','leo_05']:
        h = ' '.join(num_norm(hyp[cid+'_tel']))
        for label, pats in KEYS[cid]:
            res[f'{cid}_tel: {label}'] = key_hit(h, label, pats)
    keycheck[name + ' | leo_tel'] = res
    print(name, 'leo tel', f"{sum(res.values())}/{len(res)}", 'miss:', [k for k,v in res.items() if not v])
json.dump({'results': results, 'keycheck': keycheck}, open('results/full-run/results.json','w'), ensure_ascii=False, indent=1)
open('results/full-run/table.md','w').write('\n'.join(lines)+'\n')
