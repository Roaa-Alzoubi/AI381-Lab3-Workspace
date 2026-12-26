import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
data = json.loads((BASE / "results.json").read_text(encoding="utf-8"))

benchmarks = data["benchmarks"]
labels = [f"Concurrency {b['concurrency']}" for b in benchmarks]

ttft = [b["avg_ttft_seconds"] for b in benchmarks]
latency = [b["avg_total_seconds"] for b in benchmarks]
throughput = [b["avg_tokens_per_second"] for b in benchmarks]
tokens = [
    sum(r["generated_tokens"] for r in b["results"]) / len(b["results"])
    for b in benchmarks
]

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle(
    f"LLMOps Benchmark Dashboard - {data['model']}",
    fontsize=15,
    fontweight="bold",
)

charts = [
    (axes[0, 0], ttft, "Time to First Token (seconds)"),
    (axes[0, 1], latency, "Average Total Latency (seconds)"),
    (axes[1, 0], throughput, "Generation Throughput (tokens/sec)"),
    (axes[1, 1], tokens, "Average Generated Tokens"),
]

for ax, values, title in charts:
    bars = ax.bar(labels, values)
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.25)
    ax.bar_label(bars, fmt="%.2f", padding=3)

fig.tight_layout(rect=[0, 0, 1, 0.94])
output = BASE / "dashboard.png"
fig.savefig(output, dpi=160, bbox_inches="tight")
print(f"Dashboard saved to: {output}")
