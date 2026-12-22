#!/usr/bin/env python3
"""Summarize recorded phone benchmark runs and create comparison charts."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


MEASUREMENT_COLUMNS = [
    "model", "threads", "run", "pp128_tps", "tg128_tps", "load_time_s",
    "peak_ram_mb", "ttft20_s", "ttft100_s", "ttft300_s",
]
NUMERIC_COLUMNS = MEASUREMENT_COLUMNS[3:]


def args_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("task2/measurements.csv"))
    parser.add_argument("--language-input", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("task2/results"))
    return parser.parse_args()


def load_measurements(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"Input file does not exist: {path}. Copy measurements_template.csv first.")
    frame = pd.read_csv(path)
    missing = sorted(set(MEASUREMENT_COLUMNS) - set(frame.columns))
    if missing:
        raise SystemExit(f"Missing columns in {path}: {', '.join(missing)}")
    if frame.empty:
        raise SystemExit(f"No measurement rows found in {path}")
    frame["model"] = frame["model"].astype(str).str.strip()
    frame["threads"] = pd.to_numeric(frame["threads"], errors="coerce")
    for column in NUMERIC_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame[["model", "threads"]].isna().any().any() or (frame["model"] == "").any():
        raise SystemExit("Every measurement row needs a model and numeric thread count")
    if not frame[NUMERIC_COLUMNS].notna().to_numpy().any():
        raise SystemExit("Measurement rows contain no numeric measurements yet")
    return frame


def summarize(frame: pd.DataFrame, output: Path) -> pd.DataFrame:
    summary_rows = []
    for (model, threads), group in frame.groupby(["model", "threads"], sort=True):
        row: dict[str, object] = {"model": model, "threads": int(threads), "runs": len(group)}
        for column in NUMERIC_COLUMNS:
            values = group[column].dropna()
            row[f"{column}_mean"] = values.mean() if not values.empty else float("nan")
            row[f"{column}_min"] = values.min() if not values.empty else float("nan")
            row[f"{column}_max"] = values.max() if not values.empty else float("nan")
        summary_rows.append(row)
    result = pd.DataFrame(summary_rows)
    result.to_csv(output, index=False, float_format="%.4f")
    return result


def plot_metric(summary: pd.DataFrame, value_column: str, ylabel: str, title: str, output: Path) -> None:
    pivot = summary.pivot(index="threads", columns="model", values=value_column).sort_index()
    axis = pivot.plot(kind="bar", figsize=(8, 5), color=["#176b87", "#f28e2b", "#59a14f", "#af7aa1"][:len(pivot.columns)])
    axis.set_xlabel("CPU threads")
    axis.set_ylabel(ylabel)
    axis.set_title(title)
    axis.legend(title="Model")
    axis.figure.tight_layout()
    axis.figure.savefig(output, dpi=180)
    plt.close(axis.figure)


def process_language(path: Path, output_dir: Path) -> None:
    if not path.exists():
        raise SystemExit(f"Language input does not exist: {path}")
    frame = pd.read_csv(path)
    required = {"language", "model", "threads", "run", "prompt_tokens", "prompt_eval_ms"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise SystemExit(f"Missing language input columns: {', '.join(missing)}")
    frame = frame.dropna(subset=["language", "model", "threads", "prompt_tokens", "prompt_eval_ms"]).copy()
    if frame.empty:
        raise SystemExit(f"No completed language measurements found in {path}")
    frame["prompt_tokens"] = pd.to_numeric(frame["prompt_tokens"], errors="raise")
    frame["prompt_eval_ms"] = pd.to_numeric(frame["prompt_eval_ms"], errors="raise")
    frame["threads"] = pd.to_numeric(frame["threads"], errors="raise")
    if (frame["prompt_eval_ms"] <= 0).any() or (frame["prompt_tokens"] <= 0).any():
        raise SystemExit("Prompt token counts and prompt-eval times must be positive")
    # The input records the measured prompt-evaluation duration, so convert ms to s.
    # prompt_tokens is retained for traceability and to compare prompt lengths.
    frame["ttft_s"] = frame["prompt_eval_ms"] / 1000.0
    grouped = frame.groupby(["model", "threads", "language"], as_index=False).agg(
        runs=("ttft_s", "count"),
        prompt_tokens_mean=("prompt_tokens", "mean"),
        prompt_eval_ms_mean=("prompt_eval_ms", "mean"),
        ttft_s_mean=("ttft_s", "mean"),
        ttft_s_min=("ttft_s", "min"),
        ttft_s_max=("ttft_s", "max"),
    )
    english = grouped[grouped["language"].str.casefold() == "english"]
    if english.empty:
        raise SystemExit("Language comparison needs an English row for every model")
    baseline = english.set_index(["model", "threads"])["ttft_s_mean"]
    grouped["ratio_vs_english"] = grouped.apply(
        lambda row: row["ttft_s_mean"] / baseline[(row["model"], row["threads"])]
        if (row["model"], row["threads"]) in baseline.index else float("nan"),
        axis=1,
    )
    grouped.to_csv(output_dir / "language_comparison.csv", index=False, float_format="%.4f")
    grouped["configuration"] = grouped["model"] + " / t=" + grouped["threads"].astype(int).astype(str)
    pivot = grouped.pivot(index="language", columns="configuration", values="ttft_s_mean")
    axis = pivot.plot(kind="bar", figsize=(8, 5))
    axis.set_xlabel("Prompt language")
    axis.set_ylabel("Estimated time to first token (s)")
    axis.set_title("English and regional-language prompt TTFT")
    axis.legend(title="Model")
    axis.figure.tight_layout()
    axis.figure.savefig(output_dir / "ttft_by_language.png", dpi=180)
    plt.close(axis.figure)


def main() -> None:
    args = args_parser()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    measurements = load_measurements(args.input)
    summary = summarize(measurements, args.output_dir / "summary.csv")
    plot_metric(summary, "tg128_tps_mean", "Decode speed (tokens/s)", "Decode speed by thread count", args.output_dir / "decode_by_threads.png")
    plot_metric(summary, "peak_ram_mb_mean", "Peak RAM (MB)", "Peak RAM by thread count", args.output_dir / "peak_ram.png")
    if args.language_input:
        process_language(args.language_input, args.output_dir)
    print(f"Wrote summaries and charts to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
