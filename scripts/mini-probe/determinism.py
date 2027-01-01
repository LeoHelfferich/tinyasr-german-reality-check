import sys, soundfile as sf, hashlib
from faster_whisper import WhisperModel
name, ct, threads = sys.argv[1], sys.argv[2], int(sys.argv[3])
m = WhisperModel(f'models/fw-{name}', device='cpu', compute_type=ct, cpu_threads=threads)
ids = ['b1_01','b1_02','b1_04','b2_01','b3_02','b4_03']
res = {}
for rep in range(3):
    for cid in ids:
        x, sr = sf.read(f'audio/mini-probe/{cid}.wav', dtype='float32')
        segs, info = m.transcribe(x, language='de', beam_size=5, temperature=0.0)
        res.setdefault(cid, []).append(' '.join(s.text.strip() for s in segs))
bad = [c for c in ids if len(set(res[c])) > 1]
print(name, ct, 'threads', threads, 'nondeterministic clips:', bad)
for c in bad:
    for t in res[c]: print('    ', t[:140])
