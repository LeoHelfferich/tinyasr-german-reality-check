import json, re, csv, unicodedata, statistics

def base_norm(s):
    s = unicodedata.normalize('NFC', s).lower()
    s = s.replace('€', ' euro ').replace('%', ' prozent ')
    # drop punctuation, but keep . , : between digits for now
    s = re.sub(r"[^\w\s.,:]", ' ', s)
    s = s.replace('_', ' ')
    return s

def surface(s):
    s = base_norm(s)
    s = re.sub(r'[.,:]', ' ', s)
    return s.split()

UNITS = {'null':0,'ein':1,'eins':1,'eine':1,'zwei':2,'drei':3,'vier':4,'fünf':5,'sechs':6,'sieben':7,'acht':8,'neun':9}
TEENS = {'zehn':10,'elf':11,'zwölf':12,'dreizehn':13,'vierzehn':14,'fünfzehn':15,'sechzehn':16,'siebzehn':17,'achtzehn':18,'neunzehn':19}
TENS = {'zwanzig':20,'dreißig':30,'dreissig':30,'vierzig':40,'fünfzig':50,'sechzig':60,'siebzig':70,'achtzig':80,'neunzig':90}
ORD = {'ersten':'1','erste':'1','zweiten':'2','dritten':'3','dritte':'3','vierten':'4','fünften':'5','sechsten':'6','siebten':'7','achten':'8','neunten':'9','zehnten':'10'}
PARTS = sorted(list(UNITS)+list(TEENS)+list(TENS)+['hundert','tausend','und'], key=len, reverse=True)

def parse_numword(w):
    """Parse a concatenated German cardinal (e.g. vierzehntausenddreihundertfünfzig) -> int or None."""
    toks = []
    i = 0
    while i < len(w):
        for p in PARTS:
            if w.startswith(p, i):
                toks.append(p); i += len(p); break
        else:
            return None
    if not toks or all(t == 'und' for t in toks): return None
    total, cur, last = 0, 0, None
    for t in toks:
        if t == 'und':
            continue
        if t in UNITS: cur += UNITS[t]
        elif t in TEENS: cur += TEENS[t]
        elif t in TENS: cur += TENS[t]
        elif t == 'hundert': cur = (cur or 1) * 100
        elif t == 'tausend': total += (cur or 1) * 1000; cur = 0
        last = t
    return total + cur

def num_norm(s):
    s = base_norm(s)
    # spoken decimals: "99 komma 95"
    s = re.sub(r'(\d+)\s+komma\s+(\d+)', r'\1.\2', s)
    # "14.350 euro und 80 cent" -> "14350,80 euro"
    def cents(m):
        whole = m.group(1).replace('.', '')
        return f'{whole},{int(m.group(2)):02d} euro'
    s = re.sub(r'(\d[\d.]*)\s+euro\s+und\s+(\d{1,2})\s+cent', cents, s)
    # thousands separators: 14.350 -> 14350 (dot followed by exactly 3 digits, not followed by digit)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'(\d)\.(\d{3})(?!\d)', r'\1\2', s)
    # decimal comma -> dot
    s = re.sub(r'(\d),(\d+)', r'\1.\2', s)
    # times: "8 uhr 45" -> "8:45"; "8:45 uhr" stays
    s = re.sub(r'(\d{1,2})\s+uhr\s+(\d{1,2})\b', r'\1:\2 uhr', s)
    s = re.sub(r'\b0(\d)', r'\1', s)  # 08:45 -> 8:45
    words = []
    for w in re.split(r'\s+', s):
        w = w.strip('.,:')
        if not w: continue
        if w in ORD: w = ORD[w]
        elif not any(c.isdigit() for c in w):
            n = parse_numword(w)
            if n is not None: w = str(n)
        # split remaining punctuation inside token (e.g. version 3.14.2 stays as is)
        w = w.replace(',', ' ').replace(':', ':')
        words.extend(w.split())
    return words

def wer(refs, hyps):
    import jiwer
    r = [' '.join(x) for x in refs]; h = [' '.join(x) if x else '' for x in hyps]
    o = jiwer.process_words(r, h)
    n = sum(len(x) for x in refs)
    return (o.substitutions + o.deletions + o.insertions) / n, n

# sanity checks for number normalization
assert num_norm('vierzehntausenddreihundertfünfzig Komma achtzig') is not None
assert parse_numword('vierzehntausenddreihundertfünfzig') == 14350
assert parse_numword('dritten') is None
assert parse_numword('und') is None
assert num_norm('14.350 Euro und 80 Cent') == ['14350.80', 'euro'], num_norm('14.350 Euro und 80 Cent')
assert num_norm('14350,80 €') == ['14350.80', 'euro']
assert num_norm('um 08:45 Uhr') == num_norm('um 8 Uhr 45') == ['um', '8:45', 'uhr'], (num_norm('um 08:45 Uhr'), num_norm('um 8 Uhr 45'))
assert num_norm('am dritten Januar') == ['am', '3', 'januar']
assert num_norm('Ticket 48.291') == ['ticket', '48291']
assert num_norm('Version 3.14.2') == ['version', '3.14.2']

ts = json.load(open('results/mini-probe/testset.json'))
blocks = ['1_hochdeutsch','2_denglisch','3_zahlen','4_telefon']

def load_runs():
    runs = {'TinyASR fr-de (INT4, beam=4)': [json.load(open('results/mini-probe/raw/raw_tinyasr.json'))]}
    for m in ['tiny','base','small','large-v3-turbo']:
        runs[f'faster-whisper {m} int8'] = [json.load(open(f'results/mini-probe/raw/raw_whisper_{m}_int8_rep{k}.json')) for k in (1,2,3)]
        runs[f'faster-whisper {m} float32'] = [json.load(open(f'results/mini-probe/raw/raw_whisper_{m}_float32.json'))]
    return runs

disk = {
 'TinyASR fr-de (INT4, beam=4)': 32274593,
}
import os
for m in ['tiny','base','small','large-v3-turbo']:
    d = f'models/fw-{m}'
    disk_m = sum(os.path.getsize(os.path.join(d,f)) for f in os.listdir(d) if os.path.isfile(os.path.join(d,f)))
    disk[f'faster-whisper {m} int8'] = disk_m
    disk[f'faster-whisper {m} float32'] = disk_m

results = {}
for name, reps in load_runs().items():
    per_rep = []
    for rep in reps:
        hyp = {i['id']: i['text'] for i in rep['items']}
        row = {}
        for b in blocks + ['gesamt']:
            ids = [t for t in ts if b == 'gesamt' or t['block'] == b]
            row[b] = {
              'wer_surface': wer([surface(t['ref']) for t in ids], [surface(hyp[t['id']]) for t in ids])[0],
              'wer_numnorm': wer([num_norm(t['ref']) for t in ids], [num_norm(hyp[t['id']]) for t in ids])[0],
            }
        audio = sum(i['audio_s'] for i in rep['items'])
        infer = sum(i['infer_s'] for i in rep['items'])
        row['audio_s'] = audio; row['infer_s'] = infer; row['speed_x'] = audio / infer
        row['peak_rss_mib'] = rep['peak_rss_kb'] / 1024
        per_rep.append(row)
    results[name] = {'reps': per_rep, 'disk_bytes': disk[name], 'disk_mb': disk[name]/1e6, 'disk_mib': disk[name]/2**20}

# block 3 key-value check
KEYS = {
 'b3_01': [('Betrag 14.350,80 €', r'14350\.80')],
 'b3_02': [('Tag 3.', r'\b3\b'), ('Jahr 2027', r'\b2027\b'), ('Uhrzeit 8:45', r'\b8[:.]45\b')],
 'b3_03': [('Version 3.14.2', r'\b3\.14\.2\b'), ('99,95 %', r'\b99\.95\b')],
 'b3_04': [('Ticket 48291', r'\b48291\b'), ('PLZ 91052', r'\b91052\b')],
}
keycheck = {}
for name, reps in load_runs().items():
    keycheck[name] = []
    for rep in reps:
        hyp = {i['id']: ' '.join(num_norm(i['text'])) for i in rep['items']}
        res = {}
        for cid, ks in KEYS.items():
            for label, pat in ks:
                res[f'{cid}: {label}'] = bool(re.search(pat, hyp[cid]))
        keycheck[name].append(res)

json.dump({'results': results, 'block3_keycheck': keycheck}, open('results/mini-probe/results.json','w'), ensure_ascii=False, indent=1)

# transcripts csv
runs = load_runs()
with open('results/mini-probe/transcripts.csv','w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    cols = []
    for name, reps in runs.items():
        for k in range(len(reps)): cols.append(name + (f' rep{k+1}' if len(reps) > 1 else ''))
    w.writerow(['id','block','source','reference'] + cols)
    for t in ts:
        row = [t['id'], t['block'], t['source'] + (f" ({t['voice']})" if t.get('voice') else ''), t['ref']]
        for name, reps in runs.items():
            for rep in reps:
                row.append({i['id']: i['text'] for i in rep['items']}[t['id']])
        w.writerow(row)

for name, r in results.items():
    reps = r['reps']
    def agg(b, key):
        vals = [x[b][key]*100 for x in reps]
        return f'{statistics.mean(vals):5.1f}' + (f' [{min(vals):.1f}-{max(vals):.1f}]' if len(vals) > 1 else '')
    sp = statistics.mean(x['speed_x'] for x in reps)
    print(f"{name:38s} disk {r['disk_mb']:7.1f} MB  RAM {statistics.mean(x['peak_rss_mib'] for x in reps):7.1f} MiB  speed {sp:6.1f}x")
    for key in ['wer_surface','wer_numnorm']:
        print('    ', key, ' | '.join(f"{b}: {agg(b,key)}" for b in blocks+['gesamt']))
print()
for name, kc in keycheck.items():
    for k, res in enumerate(kc):
        ok = sum(res.values())
        print(name, f'rep{k+1}', f'{ok}/{len(res)}', [lab for lab, v in res.items() if not v])
