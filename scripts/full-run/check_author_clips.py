import sys, soundfile as sf
from faster_whisper import WhisperModel
for name in sys.argv[1:]:
    m = WhisperModel(f'models/fw-{name}', device='cpu', compute_type='float32', cpu_threads=4)
    for i in range(1,7):
        x, sr = sf.read(f'audio/author/leo_{i:02d}.wav', dtype='float32')
        segs,_ = m.transcribe(x, language='de', beam_size=5, temperature=0.0, word_timestamps=True)
        segs=list(segs)
        print(name, f'leo_{i:02d}', '|', ' '.join(s.text.strip() for s in segs))
        if i in (4,6):
            print('   ', ' '.join(f"{w.word.strip()}({w.start:.2f}-{w.end:.2f},{w.probability:.2f})" for s in segs for w in s.words))
