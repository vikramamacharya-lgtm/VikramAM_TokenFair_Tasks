# Task 2: phone commands

These commands are based on the task brief. Run them in Termux installed from F-Droid, keep the phone charged and cool, and record the actual llama.cpp version and all output. Model names or build options may change; use the official repository help/docs if a command has changed.

## 1. Install build tools

```sh
pkg update && pkg upgrade
pkg install git cmake clang make wget
```

## 2. Build llama.cpp

```sh
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
git rev-parse --short HEAD
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j 4
ls build/bin
```

If the phone becomes hot or the build is killed, stop, let it cool, and try a smaller `-j` value. Record the value used.

## 3. Download the two GGUF models

```sh
mkdir -p ~/models
cd ~/models
wget https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf
wget https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q8_0.gguf
ls -lh
```

Check the repository Files tab for exact names if a download returns 404. Record each model file size.

## 4. First generation

```sh
cd ~/llama.cpp
./build/bin/llama-cli -m ~/models/qwen2.5-0.5b-instruct-q4_k_m.gguf -t 4 -n 64 -p "Write one polite sentence asking a teacher for more time." --no-cnv
```

Save the output and explain load time, prompt-evaluation speed, and generation speed in your own notes.

## 5. Speed benchmark

```sh
./build/bin/llama-bench -m ~/models/qwen2.5-0.5b-instruct-q4_k_m.gguf -p 128 -n 128 -t 1,2,4,6 -r 1 | tee -a ~/q4_bench.txt
./build/bin/llama-bench -m ~/models/qwen2.5-0.5b-instruct-q8_0.gguf -p 128 -n 128 -t 1,2,4,6 -r 1 | tee -a ~/q8_bench.txt
```

If the phone has fewer than six CPU cores, remove `6` from the thread list. Let it cool between models. Run each command at least three times; each invocation records one repeat for every thread count. Record prefill (`pp`) and decode (`tg`) tokens per second for each repeat.

## 6. Time to first token

Run for each model and save output:

```sh
./build/bin/llama-bench -m ~/models/qwen2.5-0.5b-instruct-q4_k_m.gguf -p 20,100,300 -n 0 -t 4 -r 3 | tee ~/q4_ttft.txt
```

Repeat with the Q8_0 file. Estimate TTFT as prompt tokens divided by prompt-evaluation tokens per second. Also record model load time from `llama-cli` output.

## 7. Peak RAM

In Termux, run a representative benchmark and sample the process high-water mark:

```sh
./build/bin/llama-bench -m ~/models/qwen2.5-0.5b-instruct-q4_k_m.gguf -p 128 -n 128 -t 4 -r 3 >/dev/null &
bench_pid=$!
while kill -0 "$bench_pid" 2>/dev/null; do grep VmHWM "/proc/$bench_pid/status"; sleep 0.5; done | tail -1
wait "$bench_pid"
```

`VmHWM` is in kB; divide by 1024 for MB. Repeat for Q8_0 and the best thread count. Record the test conditions.

## 8. English vs Hindi

Use one English and one Hindi FLORES+ sentence with the same meaning. For each, run the same model and thread count. Record prompt tokens and the prompt-eval duration in milliseconds from the timing output. Convert milliseconds to seconds for TTFT, then divide Hindi TTFT by English TTFT for the ratio. Keep model, thread count, phone conditions, and command settings fixed.

## 9. Heat test and screen recording

Run five decode repetitions back to back without cooling. Record each speed and whether the phone feels hot. Make a 1-2 minute screen recording showing device info, one benchmark command, one generation, and the output.

## 10. Save logs

Copy `q4_bench.txt`, `q8_bench.txt`, TTFT output, and RAM output into `task2/logs/`. Do not commit model weights or personal messages.
