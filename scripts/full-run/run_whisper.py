import json, sys, time, resource
import soundfile as sf
from faster_whisper import WhisperModel
name = sys.argv[1]
threads = 4
def load(p):
    x, sr = sf.read(p, dtype='float32'); assert sr == 16000; return x
ts = json.load(open('results/full-run/testset.json'))
t0 = time.perf_counter()
m = WhisperModel(f'models/fw-{name}', device='cpu', compute_type='float32', cpu_threads=threads)
load_s = time.perf_counter() - t0
# warmup (not timed), clip outside test timing but part of set is fine; use b2_01
list(m.transcribe(load('audio/full-run/b2_01.wav'), language='de', beam_size=5, temperature=0.0)[0])
items = []
for t in ts:
    t1 = time.perf_counter()
    segs, info = m.transcribe(load(f"audio/full-run/{t['id']}.wav"), language='de', beam_size=5, temperature=0.0)
    text = ' '.join(s.text.strip() for s in segs).strip()
    dt = time.perf_counter() - t1
    items.append({'id': t['id'], 'text': text, 'infer_s': dt, 'audio_s': info.duration})
    print(t['id'], round(dt,2), '|', text, flush=True)
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
res = {'model': f'faster-whisper {name} float32', 'threads': threads, 'beam_size': 5, 'temperature': 0.0, 'language': 'de', 'load_s': load_s, 'peak_rss_kb': peak, 'items': items}
json.dump(res, open(f'results/full-run/raw/raw_whisper_{name}_float32.json','w'), ensure_ascii=False, indent=1)
print(name, 'load', round(load_s,2), 'peak MiB', round(peak/1024,1))
