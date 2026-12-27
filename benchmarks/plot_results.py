"""
Generate publication-ready benchmark figures from recorded summary metrics.

Reads `results/benchmark_summary.csv` and exports two 300 DPI PNG charts:
1. `figures/write_throughput.png` — log-scale write throughput comparison.
2. `figures/query_latency.png` — grouped bar chart of average vs. P95 latency.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Input summary CSV and output directory for generated figures
CSV_PATH = Path("results/benchmark_summary.csv")
OUT_DIR = Path("figures")


def main():
    # Ensure the target figures directory exists before saving charts
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)

    # Extract benchmark labels and numeric metrics for plotting
    labels = df["db"].tolist()
    writes = df["writes_per_sec"].astype(float).tolist()
    avg_ms = df["avg_query_ms"].astype(float).tolist()
    p95_ms = df["p95_query_ms"].astype(float).tolist()

    # Apply consistent visual styling across both figures
    plt.rcParams["figure.dpi"] = 300
    plt.rcParams["axes.grid"] = True
    plt.rcParams["grid.alpha"] = 0.25

    # 1. Write throughput chart (log scale due to large gap between recorded runs)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(labels, writes, color=["#2b6cb0", "#2f855a"], width=0.5)
    ax.set_yscale("log")
    ax.set_ylabel("Writes / sec (log scale)")
    ax.set_title("Write Throughput: SQLite vs. MongoDB Time-Series (100k rows)")

    # Annotate each bar with its exact throughput value
    for bar, val in zip(bars, writes):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val * 1.18,
            f"{val:,.1f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    # Expand vertical headroom so top data labels do not clip
    ax.set_ylim(top=max(writes) * 1.8)
    ax.margins(y=0.15)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "write_throughput.png")
    plt.close()

    # 2. Query latency comparison (grouped Avg vs. P95 bars)
    x = np.arange(len(labels))
    width = 0.34
    fig, ax = plt.subplots(figsize=(7, 4.5))
    b1 = ax.bar(x - width / 2, avg_ms, width, label="Avg Latency (ms)", color="#4a5568")
    b2 = ax.bar(x + width / 2, p95_ms, width, label="P95 Latency (ms)", color="#dd6b20")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Aggregation Query Latency: Avg vs. P95")
    ax.legend()

    # Label both metric series above each bar
    for bars_grp in (b1, b2):
        for bar in bars_grp:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 1.2,
                f"{val:.3f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

    # Reserve headroom above the tallest P95 bar
    ax.set_ylim(top=max(p95_ms) * 1.18)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "query_latency.png")
    plt.close()

    print("Saved:", OUT_DIR / "write_throughput.png", "and", OUT_DIR / "query_latency.png")


if __name__ == "__main__":
    main()