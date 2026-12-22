#!/usr/bin/env python3
"""Measure a Qwen tokenizer on aligned FLORES+ sentences."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
from datasets import load_dataset
from transformers import AutoTokenizer


LANGUAGES = {
    "English": "eng_Latn",
    "Kannada": "kan_Knda",
    "Hindi": "hin_Deva",
    "Tamil": "tam_Taml",
    "Telugu": "tel_Telu",
    "Malayalam": "mal_Mlym",
}
REPLACEMENT_CHARACTER = "\ufffd"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sentences", type=int, default=200, help="paired rows to measure")
    parser.add_argument("--dataset", default="openlanguagedata/flores_plus")
    parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B")
    parser.add_argument("--text-column", default=None, help="override automatic text-column detection")
    parser.add_argument("--inspect-language", default="Hindi", choices=list(LANGUAGES))
    parser.add_argument("--output-dir", type=Path, default=Path("task1/results"))
    parser.add_argument("--token-env", default="HF_TOKEN", help="environment variable containing an HF token")
    return parser.parse_args()


def get_texts(dataset_name: str, language_code: str, count: int, token: str | None, column: str | None) -> list[str]:
    dataset = load_dataset(dataset_name, language_code, split="devtest", token=token)
    if column is None:
        candidates = [name for name in ("sentence", "text") if name in dataset.column_names]
        if not candidates:
            raise ValueError(
                f"No 'sentence' or 'text' field found for {language_code}. "
                f"Available columns: {dataset.column_names}. Pass --text-column."
            )
        column = candidates[0]
    if column not in dataset.column_names:
        raise ValueError(f"Column {column!r} not found for {language_code}; available: {dataset.column_names}")
    if len(dataset) < count:
        raise ValueError(f"{language_code} has only {len(dataset)} rows; {count} requested")
    texts = [str(value).strip() for value in dataset.select(range(count))[column]]
    if len(texts) != count or any(not text for text in texts):
        raise ValueError(f"Expected {count} non-empty rows for {language_code}")
    return texts


def single_token_decode(tokenizer: Any, token_id: int) -> str:
    return tokenizer.decode(
        [token_id],
        skip_special_tokens=False,
        clean_up_tokenization_spaces=False,
    )


def measure_language(tokenizer: Any, sentences: list[str]) -> tuple[dict[str, float], list[dict[str, Any]]]:
    total_tokens = 0
    total_words = 0
    total_bytes = 0
    replacement_tokens = 0
    examples: list[dict[str, Any]] = []

    for index, sentence in enumerate(sentences):
        token_ids = tokenizer.encode(sentence, add_special_tokens=False)
        total_tokens += len(token_ids)
        total_words += len(sentence.split())
        total_bytes += len(sentence.encode("utf-8"))
        token_strings = tokenizer.convert_ids_to_tokens(token_ids)
        decoded_tokens = [single_token_decode(tokenizer, token_id) for token_id in token_ids]
        replacement_tokens += sum(REPLACEMENT_CHARACTER in decoded for decoded in decoded_tokens)
        if index < 5:
            examples.append({
                "sentence": sentence,
                "token_strings": token_strings,
                "decoded_tokens": decoded_tokens,
                "token_count": len(token_ids),
            })

    if total_tokens == 0 or total_words == 0:
        raise ValueError("Tokenizer or word count produced zero; cannot calculate metrics")
    metrics = {
        "tokens_per_sentence": total_tokens / len(sentences),
        "fertility": total_tokens / total_words,
        "bytes_per_token": total_bytes / total_tokens,
        "fragment_share": replacement_tokens / total_tokens,
    }
    return metrics, examples


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def write_examples(path: Path, language: str, english: list[str], examples: list[dict[str, Any]]) -> None:
    lines = [
        f"# Token examples: {language}",
        "",
        "These are the first five aligned devtest rows. `�` indicates an individual token decode containing U+FFFD; inspect the token string and surrounding sentence before interpreting it.",
        "",
    ]
    for index, example in enumerate(examples, start=1):
        lines.extend([
            f"## Example {index}",
            "",
            f"- English: {markdown_cell(english[index - 1])}",
            f"- {language}: {markdown_cell(example['sentence'])}",
            f"- Token count: {example['token_count']}",
            "",
            "| Token string | Decode of this token ID alone | Replacement character? |",
            "| --- | --- | --- |",
        ])
        for token_string, decoded in zip(example["token_strings"], example["decoded_tokens"]):
            lines.append(
                f"| `{markdown_cell(str(token_string))}` | `{markdown_cell(str(decoded))}` | "
                f"{'yes' if REPLACEMENT_CHARACTER in decoded else 'no'} |"
            )
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    if args.sentences <= 0:
        raise SystemExit("--sentences must be positive")
    token = os.environ.get(args.token_env)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading tokenizer {args.model} ...")
    tokenizer = AutoTokenizer.from_pretrained(args.model, token=token)
    texts_by_language = {
        name: get_texts(args.dataset, code, args.sentences, token, args.text_column)
        for name, code in LANGUAGES.items()
    }

    rows: list[dict[str, Any]] = []
    examples_by_language: dict[str, list[dict[str, Any]]] = {}
    for language, sentences in texts_by_language.items():
        metrics, examples = measure_language(tokenizer, sentences)
        rows.append({"language": language, **metrics})
        examples_by_language[language] = examples
        print(f"Measured {language}: {metrics['tokens_per_sentence']:.2f} tokens/sentence")

    frame = pd.DataFrame(rows)
    english_tokens = float(frame.loc[frame["language"] == "English", "tokens_per_sentence"].iloc[0])
    frame["ratio_vs_english"] = frame["tokens_per_sentence"] / english_tokens
    frame.to_csv(args.output_dir / "metrics.csv", index=False, float_format="%.6f")

    chart = frame.set_index("language")["tokens_per_sentence"].plot(kind="bar", color="#176b87")
    chart.set_title(f"{args.model} tokenizer on {args.sentences} FLORES+ sentence pairs")
    chart.set_xlabel("Language")
    chart.set_ylabel("Average tokens per sentence")
    chart.figure.tight_layout()
    chart.figure.savefig(args.output_dir / "tokens_per_sentence.png", dpi=180)
    plt.close(chart.figure)

    write_examples(
        args.output_dir / "fragments_examples.md",
        args.inspect_language,
        texts_by_language["English"],
        examples_by_language[args.inspect_language],
    )
    print(f"Wrote results to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
