import json, subprocess, resource, time, os
ts = json.load(open('results/mini-probe/testset.json'))
files = [f"audio/mini-probe/{t['id']}.wav" for t in ts]
cmd = ['cli/target/release/tinyasr-cli','models/fr-de.tzf','models/silero_vad.onnx','de','4','default'] + files
t0 = time.perf_counter()
p = subprocess.run(cmd, capture_output=True, text=True)
wall = time.perf_counter() - t0
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
out = [json.loads(l) for l in p.stdout.splitlines() if l.startswith('{')]
res = {'model':'tinyasr-fr-de','stderr':p.stderr.strip(),'rc':p.returncode,'wall_s':wall,'peak_rss_kb':ru.ru_maxrss,'items':[]}
for t,o in zip(ts,out):
    res['items'].append({'id':t['id'],'text':o['text'],'infer_s':o['infer_s'],'audio_s':o['audio_s']})
json.dump(res, open('results/mini-probe/raw/raw_tinyasr.json','w'), ensure_ascii=False, indent=1)
print(p.stderr, p.returncode, 'peak MiB', ru.ru_maxrss/1024)
for i in res['items']: print(i['id'], '|', i['text'])
