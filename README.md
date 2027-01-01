# TinyASR vs. Whisper on German: a reality check

How well does TinyASR, a 32 MB INT4 speech recognition model that runs on a CPU, transcribe German compared with Whisper tiny, base, small and large-v3-turbo?

The comparison covers 80 German clips in six blocks: read high German, tech sentences with English terms, sentences with numbers and dates, simulated telephone audio with noise, and six sentences spoken by the author, once clean and once with the same telephone degradation. All models ran locally on CPU.

## Results

Full run, 80 clips. Word error rate (WER) in %, number-normalized (surface form in brackets).

| Modell | B1 Hochdeutsch | B2 Denglisch | B3 Zahlen | B4 Telefon | B5 Leo sauber | B6 Leo Telefon | Gesamt | Tempo | Peak-RAM | Disk |
|---|---|---|---|---|---|---|---|---|---|---|
| TinyASR fr-de INT4 | 8,6 (8,9) | 11,4 (11,4) | 2,4 (5,9) | 26,6 (27,0) | 5,2 (7,4) | 47,4 (46,7) | 16,6 (17,3) | 59,8× | 104 MiB | 32,3 MB |
| Whisper tiny float32 | 29,3 (29,8) | 27,2 (27,2) | 37,7 (41,9) | 102,9 (102,6) | 40,5 (40,2) | 141,4 (142,6) | 62,4 (63,0) | 22,7× | 465 MiB | 78,2 MB |
| Whisper base float32 | 23,7 (24,2) | 22,3 (22,3) | 19,2 (30,1) | 106,5 (106,5) | 30,2 (30,3) | 144,8 (181,1) | 58,4 (62,9) | 12,7× | 660 MiB | 147,9 MB |
| Whisper small float32 | 11,0 (11,3) | 12,9 (12,9) | 10,2 (11,3) | 41,2 (41,1) | 10,3 (11,5) | 75,0 (73,0) | 25,5 (25,6) | 4,1× | 2095 MiB | 486,2 MB |
| Whisper large-v3-turbo float32 | 5,6 (5,9) | 6,4 (6,4) | 5,4 (8,1) | 16,3 (16,3) | 3,4 (3,3) | 40,5 (39,3) | 11,7 (12,0) | 1,3× | 6648 MiB | 1621,7 MB |

Key values checked separately:

- Block 3 (35 values): TinyASR 35/35, turbo 34/35, small 34/35, base 30/35, tiny 17/35.
- Author clips 04 and 05, clean (8 values): TinyASR 8/8, turbo 8/8, small 6/8, base 4/8, tiny 3/8.
- Author clips 04 and 05, telephone (8 values): turbo 6/8, TinyASR 3/8, small 3/8, base 1/8, tiny 1/8.

TinyASR was run twice on the full test set; the transcripts were identical.

In short: on this test set TinyASR has a lower overall WER than Whisper small (16.6 % vs. 25.5 %) and a higher one than Whisper large-v3-turbo (11.7 %), while using 104 MiB peak RAM instead of about 6.6 GiB. On the author's clean recording TinyASR reaches 5.2 %; with telephone degradation the same six sentences rise to 47.4 % for TinyASR and 40.5 % for turbo.

Speed is audio duration divided by inference time, excluding model loading. Peak RAM is the maximum resident set size of the process including the model. Speed figures are indicative only (see Limitations).

The earlier mini probe with 16 clips, including the INT8 runs, is documented in [`results/mini-probe/summary.md`](results/mini-probe/summary.md).

## Setup

- Hardware: 8-vCPU x86 VM, 15 GiB RAM, no swap. All models ran with 4 threads.
- TinyASR: French+German model package `fr-de` (INT4), language `de`, default beam size 4, plus the Silero VAD model. Compressed model size 32,274,593 bytes (32.3 MB). TinyASR is a library without a command-line tool, so `cli/` adds a small CLI on top of the file API `Transcription` (full context, second pass). Input: 16 kHz mono WAV.
  - Upstream: https://github.com/dkaraush/tinyasr at commit `c2e03f2`.
  - Models: https://huggingface.co/TelegramMessenger/TinyASR (`fr-de.tzf.gz`, `silero_vad.onnx.gz`).
  - Build: Rust 1.101.0. The library uses edition 2024 and does not build with Rust 1.85.
- Whisper: faster-whisper 1.2.1 with CTranslate2 4.9.5, models tiny, base, small and large-v3-turbo, `language="de"`, `beam_size=5`, `temperature=0.0`, `compute_type="float32"`.
- Python 3.12, ffmpeg 7.1. Pinned Python packages are in `requirements.txt`.

### Why Whisper runs in float32

In the mini probe, faster-whisper with `compute_type="int8"` was not deterministic on this CPU: the same file and the same call produced different transcripts, sometimes with garbage output such as repetition loops or foreign characters. This also happened with `temperature=0.0`, with one thread, and with AVX2 or AVX-512 forced. float32 was deterministic in all checks. The mini probe therefore ran INT8 three times (mean and range reported) and float32 as the stable reference. The full run uses float32 for all Whisper models. `scripts/mini-probe/determinism.py` repeats the check.

## Method

### Test set

Full run: 80 clips, 16 kHz mono WAV, 705.6 s in total.

| Block | Clips | Source |
|---|---:|---|
| B1 Hochdeutsch | 20 | Real clips from FLEURS `de_de`, split `test`, 6 to 14 s, selected with seed 20261230, excluding the 8 FLEURS clips of the mini probe. |
| B2 Denglisch | 14 | German tech sentences containing English terms, synthesized with edge-tts (voices `de-DE-ChristophNeural` and `de-DE-TanjaNeural`, alternating). |
| B3 Zahlen | 14 | Sentences with amounts, dates, times, versions, percentages, ticket and postal codes, synthesized with edge-tts. 35 key values are checked. |
| B4 Telefon | 20 | 20 other real FLEURS clips, disjoint from B1 (different sentence IDs), degraded with ffmpeg. |
| B5 Leo sauber | 6 | Six sentences spoken by the author, recorded as one voice memo on a phone and cut into clips. |
| B6 Leo Telefon | 6 | The same six clips with the same degradation as B4. |

Blocks 5/6 use six sentences spoken by the author; the audio is not published. The reference sentences are in [`results/full-run/author_sentences.md`](results/full-run/author_sentences.md), the cut points in [`results/full-run/author_cuts.json`](results/full-run/author_cuts.json), and all model transcripts in [`results/full-run/transcripts.csv`](results/full-run/transcripts.csv).

Telephone degradation (blocks 4 and 6): ffmpeg telephone band-pass 300 to 3400 Hz (two high-pass and two low-pass filters), resampled to 8 kHz and back to 16 kHz, then band-limited noise added at a target SNR drawn uniformly between 8.0 and 10.0 dB (seed 20261230). Target and measured SNR per clip are in `results/full-run/degradation.json`.

The mini probe used 16 clips: 4 FLEURS clips (B1), 4 edge-tts sentences each for B2 and B3, and 4 degraded FLEURS clips (B4). Its FLEURS clips are the first eight male candidates of 6 to 14 s after shuffling the sentence IDs with seed 20261230 (`scripts/mini-probe/select_fleurs.py`).

### Normalization and WER

WER is computed per block over all reference words of the block (corpus WER).

- Surface: lower case; punctuation, including hyphens, becomes a space; `€` becomes `euro`, `%` becomes `prozent`.
- Number-normalized, in addition: thousands separators removed (`14.350` becomes `14350`), decimal comma becomes a dot, `Euro und 80 Cent` is folded into the amount, `8 Uhr 45` becomes `8:45`, leading zeros are dropped (`08:45` becomes `8:45`), ordinals become digits (`dritten` becomes `3`), and spelled-out German cardinal numbers become digits.
- Key-value check for block 3 and author clips 04 and 05: each key value is matched with regular expressions on the number-normalized transcript (`scripts/full-run/sentences.py`).

## Limitations

- Blocks 2 and 3 are synthetic edge-tts voices, not human speech.
- All FLEURS `de_de` test clips are labelled as male speakers, so no female speakers are included in blocks 1 and 4.
- The sample is small: 80 clips in the full run, 6 clips per author block.
- Blocks 5 and 6 are one speaker and one recording device.
- The telephone condition is simulated (band-pass plus noise), not a real phone recording.
- The VM was partly busy with other processes during the runs (load average about 1.5 to 5 in the full run, about 4 to 6 in the mini probe). Speed and timing figures are therefore only indicative.
- Results describe these models and versions on this hardware; other hardware can give different speed and memory figures.

## Repository layout

```
cli/                      TinyASR command-line wrapper (Rust)
scripts/full-run/         test set construction, degradation, model runs, evaluation
scripts/mini-probe/       mini probe: FLEURS selection, model runs, evaluation, determinism check
results/full-run/         test set, degradation log, raw outputs, results, transcripts, summary
results/mini-probe/       same for the mini probe
graphics/                 four charts of the full-run results
```

## How to reproduce

All commands run from the repository root.

1. Python environment and ffmpeg:

   ```bash
   python3.12 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   # ffmpeg must be on PATH
   ```

2. Build the TinyASR CLI with Rust 1.101:

   ```bash
   cargo build --release --locked --manifest-path cli/Cargo.toml
   # binary: cli/target/release/tinyasr-cli
   ```

3. Download models into `models/`:

   ```bash
   mkdir -p models
   curl -L -o models/fr-de.tzf.gz https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/fr-de.tzf.gz
   curl -L -o models/silero_vad.onnx.gz https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/silero_vad.onnx.gz
   gunzip -k models/fr-de.tzf.gz models/silero_vad.onnx.gz
   for m in tiny base small large-v3-turbo; do
     .venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-$m', local_dir='models/fw-$m')"
   done
   ```

   SHA-256: `fr-de.tzf.gz` = `bad824503ae2250abab9004e36e863746e540209e01200a2294314e185a6b226`, `silero_vad.onnx.gz` = `4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13`.

4. Download FLEURS German test data into `data/`:

   ```bash
   mkdir -p data/fleurs
   curl -L -o data/fleurs_de_test.tsv https://huggingface.co/datasets/google/fleurs/resolve/main/data/de_de/test.tsv
   curl -L -o data/fleurs_de_test.tar.gz https://huggingface.co/datasets/google/fleurs/resolve/main/data/de_de/audio/test.tar.gz
   tar xzf data/fleurs_de_test.tar.gz -C data/fleurs
   ```

5. Mini probe audio: `results/mini-probe/testset.json` lists the FLEURS files and the edge-tts sentences and voices. Copy the listed FLEURS files to `audio/mini-probe/b1_XX.wav`, synthesize B2 and B3 with edge-tts as in `scripts/full-run/tts.py`, and degrade the B4 clips as in `scripts/full-run/degrade.py` (SNR values in `results/mini-probe/degradation.json`). No separate build script for the mini probe audio was kept. Then:

   ```bash
   .venv/bin/python scripts/mini-probe/run_tinyasr.py
   for m in tiny base small large-v3-turbo; do
     for k in 1 2 3; do .venv/bin/python scripts/mini-probe/run_whisper_ct.py $m int8; cp results/mini-probe/raw/raw_whisper_${m}_int8.json results/mini-probe/raw/raw_whisper_${m}_int8_rep${k}.json; done
     .venv/bin/python scripts/mini-probe/run_whisper_ct.py $m float32
   done
   .venv/bin/python scripts/mini-probe/evaluate.py
   ```

6. Full run test set, in this order:

   ```bash
   .venv/bin/python scripts/full-run/build_fleurs.py    # B1 and clean B4 source clips
   .venv/bin/python scripts/full-run/tts.py            # B2 and B3
   # place the six author clips as audio/author/leo_01.wav ... leo_06.wav (16 kHz mono); they are not published
   .venv/bin/python scripts/full-run/degrade.py        # B4 and B6
   .venv/bin/python scripts/full-run/build_testset.py
   ```

   Without the author clips, blocks 1 to 4 can still be rebuilt; blocks 5 and 6 cannot. edge-tts output can differ between service versions, so regenerated B2/B3 audio may not be bit-identical.

7. Run the models and evaluate:

   ```bash
   scripts/full-run/run_all.sh
   .venv/bin/python scripts/full-run/evaluate.py
   ```

   The published raw outputs are in `results/full-run/raw/` and `results/mini-probe/raw/`, so the evaluation can be rerun without audio or models. `evaluate.py` reads model sizes from `models/`, so step 3 is needed for a full rerun of the evaluation.

## Graphics

- `graphics/01-scatter-speed-vs-wer.png`: speed vs. WER for the five models.
- `graphics/02-wer-bars.png`: overall WER of the five models.
- `graphics/04-clean-vs-phone-noise.png`: TinyASR on the author's sentences, clean vs. telephone noise.

## License

The code, documentation and graphics in this repository are under the MIT License, see [`LICENSE`](LICENSE). Third-party software, models and data keep their own licenses: TinyASR is Apache-2.0, FLEURS is CC BY 4.0, faster-whisper and the Whisper models are MIT.
