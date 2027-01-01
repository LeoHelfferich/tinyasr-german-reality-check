import json, subprocess, resource, time
ts = json.load(open('results/full-run/testset.json'))
files = [f"audio/full-run/{t['id']}.wav" for t in ts]
cmd = ['cli/target/release/tinyasr-cli','models/fr-de.tzf','models/silero_vad.onnx','de','4','default'] + files
t0 = time.perf_counter()
p = subprocess.run(cmd, capture_output=True, text=True)
wall = time.perf_counter() - t0
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
out = [json.loads(l) for l in p.stdout.splitlines() if l.startswith('{')]
assert len(out) == len(ts), (len(out), p.stderr)
res = {'model':'TinyASR fr-de INT4','stderr':p.stderr.strip(),'rc':p.returncode,'wall_s':wall,'peak_rss_kb':ru.ru_maxrss,'threads':4,'items':[]}
for t,o in zip(ts,out):
    assert o['file'].endswith(t['id']+'.wav')
    res['items'].append({'id':t['id'],'text':o['text'],'infer_s':o['infer_s'],'audio_s':o['audio_s']})
json.dump(res, open('results/full-run/raw/raw_tinyasr.json','w'), ensure_ascii=False, indent=1)
print(p.stderr, p.returncode, 'peak MiB', ru.ru_maxrss/1024)
