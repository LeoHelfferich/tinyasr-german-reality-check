import subprocess, json, os
import numpy as np, soundfile as sf

def ff(args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y'] + args, check=True)

rng = np.random.default_rng(20261230)
log = {}
os.makedirs('audio/full-run/src_clean', exist_ok=True)
items = [(f'b4_{i:02d}', f'audio/full-run/src_clean/b4_{i:02d}_clean.wav', f'audio/full-run/b4_{i:02d}.wav') for i in range(1,21)]
items += [(f'leo_{i:02d}_tel', f'audio/author/leo_{i:02d}.wav', f'audio/full-run/leo_{i:02d}_tel.wav') for i in range(1,7)]
for cid, src, dst in items:
    tel = f'audio/full-run/src_clean/{cid}_tel.wav'
    ff(['-i', src, '-af', 'highpass=f=300:poles=2,highpass=f=300:poles=2,lowpass=f=3400:poles=2,lowpass=f=3400:poles=2,aresample=8000,aresample=16000', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', tel])
    t, sr = sf.read(tel, dtype='float64'); assert sr == 16000
    target = float(rng.uniform(8.0, 10.0))
    raw = f'audio/full-run/src_clean/{cid}_whitenoise.wav'
    sf.write(raw, rng.standard_normal(len(t)).astype('float32')*0.1, 16000, subtype='FLOAT')
    bp = f'audio/full-run/src_clean/{cid}_bpnoise.wav'
    ff(['-i', raw, '-af', 'highpass=f=300:poles=2,highpass=f=300:poles=2,lowpass=f=3400:poles=2,lowpass=f=3400:poles=2', '-c:a', 'pcm_f32le', bp])
    noise, _ = sf.read(bp, dtype='float64')
    noise = noise[:len(t)] if len(noise) >= len(t) else np.pad(noise, (0, len(t)-len(noise)))
    ps, pn = np.mean(t**2), np.mean(noise**2)
    noise *= np.sqrt(ps / pn / 10**(target/10))
    y = t + noise
    peak = np.abs(y).max()
    if peak > 0.99: y = y * 0.99 / peak
    sf.write(dst, y, 16000, subtype='PCM_16')
    yq, _ = sf.read(dst, dtype='float64')
    # measured SNR: regress tel onto output
    a = np.dot(yq, t)/np.dot(t, t); d = yq - a*t
    meas = 10*np.log10(np.mean((a*t)**2)/np.mean(d**2))
    log[cid] = {'target_snr_db': round(target,2), 'measured_snr_db': round(float(meas),2), 'dur_s': round(len(y)/16000,2)}
json.dump(log, open('results/full-run/degradation.json','w'), indent=1)
for k,v in log.items(): print(k, v)
