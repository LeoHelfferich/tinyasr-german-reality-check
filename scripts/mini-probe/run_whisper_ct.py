import json, sys, time, resource
import soundfile as sf
from faster_whisper import WhisperModel
name = sys.argv[1]
threads = 4
def load(p):
    x, sr = sf.read(p, dtype='float32'); assert sr == 16000; return x
ts = json.load(open('results/mini-probe/testset.json'))
t0 = time.perf_counter()
m = WhisperModel(f'models/fw-{name}', device='cpu', compute_type=sys.argv[2] if len(sys.argv)>2 else 'int8', cpu_threads=threads)
load_s = time.perf_counter() - t0
# warmup (not timed)
list(m.transcribe(load('audio/mini-probe/b2_01.wav'), language='de', beam_size=5, temperature=0.0)[0])
items = []
for t in ts:
    t1 = time.perf_counter()
    segs, info = m.transcribe(load(f"audio/mini-probe/{t['id']}.wav"), language='de', beam_size=5, temperature=0.0)
    text = ' '.join(s.text.strip() for s in segs).strip()
    dt = time.perf_counter() - t1
    items.append({'id': t['id'], 'text': text, 'infer_s': dt, 'audio_s': info.duration})
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
res = {'model': f'faster-whisper-{name}-{sys.argv[2] if len(sys.argv)>2 else "int8"}', 'threads': threads, 'beam_size': 5, 'load_s': load_s, 'peak_rss_kb': peak, 'items': items}
json.dump(res, open(f'results/mini-probe/raw/raw_whisper_{name}_{(sys.argv[2] if len(sys.argv)>2 else "int8")}.json','w'), ensure_ascii=False, indent=1)
print(name, 'load', round(load_s,2), 'peak MiB', round(peak/1024,1))
for i in items: print(i['id'], '|', i['text'])
