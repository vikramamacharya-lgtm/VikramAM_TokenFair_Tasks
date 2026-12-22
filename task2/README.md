# Task 2: run the model on a phone and measure it

This task has two parts: run the supplied llama.cpp commands on the Android phone, then summarize the values you record. The analysis script does not run the model and does not invent measurements.

## Your device

Record the exact phone model, Android version/build, chipset, total RAM, free storage, battery level, power mode, charging state, and room temperature feel in your report. Current notes: Redmi Note 10 Lite, 8 GB RAM, Android 12 build `SKQ1.211019.001`; add the chipset and remaining details from the phone when available.

## Install result-processing dependencies

From the repository root:

```powershell
python -m pip install -r task2/requirements.txt
```

## Run the phone benchmark

Follow [commands.md](commands.md) in Termux. Run the same commands for Q4_K_M and Q8_0. Keep the device conditions comparable, repeat each benchmark at least three times, and save raw terminal output under `task2/logs/`. Keep model files out of Git.

## Enter your measurements

Copy `measurements_template.csv` to `measurements.csv` and enter one row for every run. The columns are:

- `model`: `Q4_K_M` or `Q8_0`
- `threads`: the `-t` value used
- `run`: repeat number
- `pp128_tps`, `tg128_tps`: prefill and decode rates from llama-bench
- `load_time_s`, `peak_ram_mb`: values recorded from llama-cli and `/proc/<pid>/status`
- `ttft20_s`, `ttft100_s`, `ttft300_s`: calculated prompt tokens / prompt-eval tokens per second

For the English-Hindi comparison, copy `language_measurements_template.csv` to `language_measurements.csv`. Add one row per run with prompt-token count and measured prompt-eval duration in milliseconds. Use the same model and thread count for English and Hindi. The script converts the duration to seconds for TTFT.

## Summarize and chart

```powershell
python task2/process_results.py --input task2/measurements.csv --language-input task2/language_measurements.csv --output-dir task2/results
```

The script writes `summary.csv`, `decode_by_threads.png`, `peak_ram.png`, and (when language data is supplied) `language_comparison.csv` and `ttft_by_language.png`. Summary rows include mean, minimum, maximum, and run count for each model/thread configuration.

## Report

Use [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md) after the commands and analysis script have run. Discuss the measured results, phone conditions, and limitations. Never replace an unusual measurement without noting it.
