# TinyASR vs. Whisper on German: a reality check

How well does TinyASR, a 32 MB INT4 speech recognition model that runs on a CPU, transcribe German compared with Whisper tiny, base, small and large-v3-turbo?

The comparison covers 80 German clips in six blocks: read high German, tech sentences with English terms, sentences with numbers and dates, simulated telephone audio with noise, and six sentences spoken by the author, once clean and once with the same telephone degradation. All models ran locally on CPU.

The full documentation of the experiment, with all tables, error examples, the mini probe and the INT8 findings, is in [RESULTS.md](RESULTS.md). The data files are described in [results/README.md](results/README.md).

## Main findings

- Overall, TinyASR reaches 16.6 % word error rate, Whisper small 25.5 % and Whisper large-v3-turbo 11.7 %.
- TinyASR runs at 59.8x real time with 104 MiB peak RAM. large-v3-turbo runs at 1.3x real time with 6,648 MiB peak RAM: TinyASR is about 46 times faster (45.5x unrounded) and uses about 64 times less memory.
- On the author's clean voice memo, TinyASR reaches 5.2 %, small 10.3 % and large-v3-turbo 3.4 %.
- Numbers: in the synthetic number block TinyASR gets 35 of 35 key values right, Whisper large-v3-turbo and Whisper small 34 of 35.
- Telephone quality with noise is the limit: on the author's memo with telephone degradation, TinyASR rises to 47.4 % and large-v3-turbo to 40.5 %.

## Results

Full run, 80 clips. Word error rate (WER) in %, number-normalized (surface form in brackets).

| Modell | B1 Hochdeutsch | B2 Denglisch | B3 Zahlen | B4 Telefon | B5 Leo sauber | B6 Leo Telefon | Gesamt | Tempo | Peak-RAM | Disk |
|---|---|---|---|---|---|---|---|---|---|---|
| TinyASR fr-de INT4 | 8,6 (8,9) | 11,4 (11,4) | 2,4 (5,9) | 26,6 (27,0) | 5,2 (7,4) | 47,4 (46,7) | 16,6 (17,3) | 59,8× | 104 MiB | 32,3 MB |
| Whisper tiny float32 | 29,3 (29,8) | 27,2 (27,2) | 37,7 (41,9) | 102,9 (102,6) | 40,5 (40,2) | 141,4 (142,6) | 62,4 (63,0) | 22,7× | 465 MiB | 78,2 MB |
| Whisper base float32 | 23,7 (24,2) | 22,3 (22,3) | 19,2 (30,1) | 106,5 (106,5) | 30,2 (30,3) | 144,8 (181,1) | 58,4 (62,9) | 12,7× | 660 MiB | 147,9 MB |
| Whisper small float32 | 11,0 (11,3) | 12,9 (12,9) | 10,2 (11,3) | 41,2 (41,1) | 10,3 (11,5) | 75,0 (73,0) | 25,5 (25,6) | 4,1× | 2095 MiB | 486,2 MB |
| Whisper large-v3-turbo float32 | 5,6 (5,9) | 6,4 (6,4) | 5,4 (8,1) | 16,3 (16,3) | 3,4 (3,3) | 40,5 (39,3) | 11,7 (12,0) | 1,3× | 6648 MiB | 1621,7 MB |

Speed is audio duration divided by inference time, excluding model loading. Peak RAM is the maximum resident set size of the process including the model. Speed figures are indicative only, because the VM was partly busy with other processes.

## Setup

- Hardware: 8-vCPU x86 VM, 15 GiB RAM, no swap. All models ran with 4 threads.
- TinyASR: French+German model package `fr-de` (INT4), language `de`, default beam size 4, plus the Silero VAD model. Upstream: https://github.com/dkaraush/tinyasr at commit `c2e03f2`. Models: https://huggingface.co/TelegramMessenger/TinyASR. Build: Rust 1.101.0.
- Whisper: faster-whisper 1.2.1 with CTranslate2 4.9.5, `language="de"`, `beam_size=5`, `temperature=0.0`, `compute_type="float32"`. float32 was used because INT8 was not deterministic on this CPU (see [RESULTS.md](RESULTS.md#8-int8-determinism-of-faster-whisper)).
- Python 3.12, ffmpeg 7.1. Pinned Python packages are in `requirements.txt`.
- Blocks 5/6 use six sentences spoken by the author; the audio is not published. The reference sentences are in [results/full-run/author_sentences.md](results/full-run/author_sentences.md), all transcripts in [results/full-run/transcripts.csv](results/full-run/transcripts.csv).

## Limitations

- Blocks 2 and 3 are synthetic edge-tts voices.
- All FLEURS `de_de` test clips are labelled as male speakers.
- The sample is small: 80 clips, 6 clips per author block, one speaker in blocks 5 and 6.
- The telephone condition is simulated, not a real phone recording.
- Only German audio was tested.

## Repository layout

```
cli/                      TinyASR command-line wrapper (Rust)
scripts/full-run/         test set construction, degradation, model runs, evaluation
scripts/mini-probe/       mini probe: FLEURS selection, model runs, evaluation, determinism check
scripts/report.py         builds the derived CSV and Markdown tables
results/                  all result data, see results/README.md
RESULTS.md                full English report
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

8. Regenerate the derived tables:

   ```bash
   .venv/bin/python scripts/report.py
   ```

## License

The code and documentation in this repository are under the MIT License, see [`LICENSE`](LICENSE). Third-party software, models and data keep their own licenses: TinyASR is Apache-2.0, FLEURS is CC BY 4.0, faster-whisper and the Whisper models are MIT.
