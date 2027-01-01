#!/bin/bash
# Run from the repository root.
cd "$(dirname "$0")/../.."
P=.venv/bin/python
RAW=results/full-run/raw
mkdir -p "$RAW"
uptime > results/full-run/load_log.txt
$P scripts/full-run/run_tinyasr.py > results/full-run/log_tinyasr.txt 2>&1 && cp "$RAW/raw_tinyasr.json" "$RAW/raw_tinyasr_rep1.json"; uptime >> results/full-run/load_log.txt
for m in tiny base small large-v3-turbo; do
  $P scripts/full-run/run_whisper.py $m > results/full-run/log_whisper_$m.txt 2>&1; uptime >> results/full-run/load_log.txt
done
# determinism check: second TinyASR pass
$P scripts/full-run/run_tinyasr.py > results/full-run/log_tinyasr_rep2.txt 2>&1 && cp "$RAW/raw_tinyasr.json" "$RAW/raw_tinyasr_rep2.json"
echo DONE >> results/full-run/load_log.txt
