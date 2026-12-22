# Task 1: tokenizer baseline

Measure how Qwen2.5-0.5B tokenizes parallel English and Indian-language text. This script uses the first 200 rows of the FLORES+ `devtest` split for each language, preserving row positions across languages.

## Languages

| Language | FLORES+ code |
| --- | --- |
| English | `eng_Latn` |
| Kannada | `kan_Knda` |
| Hindi | `hin_Deva` |
| Tamil | `tam_Taml` |
| Telugu | `tel_Telu` |
| Malayalam | `mal_Mlym` |

## Setup and run

1. Accept the FLORES+ dataset terms on its Hugging Face page and make sure your account can access it.
2. Install dependencies from the repository root:

   ```powershell
   python -m pip install -r task1/requirements.txt
   ```

3. Sign in with `hf auth login`, or set `HF_TOKEN` in your local shell. Do not put a token in this repo.
4. Run:

   ```powershell
   python task1/run_task1.py
   ```

Optional arguments:

```text
--sentences 200
--inspect-language Hindi
--output-dir task1/results
--dataset openlanguagedata/flores_plus
--model Qwen/Qwen2.5-0.5B
```

The script checks that each language supplies enough non-empty sentences. If the dataset schema does not expose a `text` or `sentence` field, pass `--text-column` with the column name shown by the dataset card.

## Outputs

The run creates:

- `results/metrics.csv`: one row per language with tokens per sentence, fertility, bytes per token, fragment share, and ratio versus English.
- `results/tokens_per_sentence.png`: labeled comparison chart.
- `results/fragments_examples.md`: five aligned sentence examples from Hindi with token strings and individual-token decodes. Use the examples to write your own observations.

The `fragment_share` follows the task definition: the fraction of token IDs whose individual decode contains U+FFFD (the replacement character). Byte-level tokenizers can display partial UTF-8 byte pieces as replacement characters when decoded one token at a time.

## Metric definitions

- Tokens per sentence = total encoded IDs / sentence count, with `add_special_tokens=False`.
- Fertility = total encoded IDs / whitespace-separated word count.
- Bytes per token = UTF-8 bytes / encoded IDs.
- Ratio versus English = that language's tokens per sentence / English tokens per sentence.

The word split is intentionally the simple whitespace split used in the task brief; it is not a language-aware word segmenter.
