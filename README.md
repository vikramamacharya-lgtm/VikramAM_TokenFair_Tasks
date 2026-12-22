# TokenFair learning project

This repository contains two small, reproducible experiments about multilingual tokenization and on-device inference.

## Tasks

- [Task 1: tokenizer baseline](task1/README.md) measures Qwen2.5-0.5B tokenization on the same 200 FLORES+ devtest sentence positions in English, Kannada, Hindi, Tamil, Telugu, and Malayalam.
- [Task 2: phone benchmark](task2/README.md) explains how to run Qwen2.5-0.5B GGUF models with llama.cpp on an Android phone and summarizes measurements you record.

Task 1 needs an accepted FLORES+ dataset license and Hugging Face access. Task 2 needs an Android device and local benchmark runs. The repository does not include private tokens, model weights, gated source data, or fabricated measurements. Generated result files appear after running the relevant commands.

## Local setup

Use Python 3.10 or newer. Install each task's requirements separately. Keep credentials in environment variables or your local Hugging Face login; never commit them.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r task1/requirements.txt
```

For Task 2 result processing, install `task2/requirements.txt` in the same environment.

## AI assistance

This repository was prepared with AI assistance. Review and understand the code and commands before using them. Add a short note describing any AI help you use in your own run or report.
