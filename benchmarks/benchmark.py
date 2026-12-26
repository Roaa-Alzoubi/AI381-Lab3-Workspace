"""Benchmark local Ollama serving: TTFT and generation throughput."""

import asyncio
import json
import os
import statistics
import time
from pathlib import Path

import httpx

BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
PROMPT = "Explain customer churn in three short sentences."
RUNS = 3


async def run_once(client: httpx.AsyncClient) -> dict:
    start = time.perf_counter()
    first_token = None
    generated_tokens = 0

    async with client.stream(
        "POST",
        f"{BASE_URL}/api/generate",
        json={
            "model": MODEL,
            "prompt": PROMPT,
            "stream": True,
            "options": {"num_predict": 80},
        },
        timeout=180.0,
    ) as response:
        response.raise_for_status()

        async for line in response.aiter_lines():
            if not line:
                continue

            event = json.loads(line)

            if event.get("response"):
                if first_token is None:
                    first_token = time.perf_counter()
                generated_tokens += 1

            if event.get("done"):
                end = time.perf_counter()
                total_duration = event.get("total_duration", 0) / 1e9
                eval_count = event.get("eval_count", generated_tokens)
                eval_duration = event.get("eval_duration", 0) / 1e9
                break
        else:
            raise RuntimeError("Ollama stream ended without a final event.")

    ttft = (first_token or end) - start
    tokens_per_second = (
        eval_count / eval_duration if eval_duration > 0 else 0
    )

    return {
        "ttft_seconds": round(ttft, 4),
        "total_seconds": round(total_duration, 4),
        "tokens_per_second": round(tokens_per_second, 2),
        "generated_tokens": eval_count,
    }


async def benchmark_concurrency(concurrency: int) -> dict:
    print(f"\nRunning concurrency={concurrency}, runs={RUNS}")

    async with httpx.AsyncClient() as client:
        results = []
        for run_number in range(1, RUNS + 1):
            print(f"  Run {run_number}/{RUNS}...")
            batch_start = time.perf_counter()
            batch = await asyncio.gather(
                *(run_once(client) for _ in range(concurrency))
            )
            batch_seconds = time.perf_counter() - batch_start
            results.extend(batch)
            print(f"  Batch completed in {batch_seconds:.2f}s")

    return {
        "concurrency": concurrency,
        "runs": len(results),
        "avg_ttft_seconds": round(
            statistics.mean(r["ttft_seconds"] for r in results), 4
        ),
        "avg_total_seconds": round(
            statistics.mean(r["total_seconds"] for r in results), 4
        ),
        "avg_tokens_per_second": round(
            statistics.mean(r["tokens_per_second"] for r in results), 2
        ),
        "results": results,
    }


async def main():
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{BASE_URL}/api/tags")
        response.raise_for_status()
        models = [item["name"] for item in response.json().get("models", [])]

    if not any(name == MODEL or name.startswith(MODEL + ":") for name in models):
        raise RuntimeError(
            f"Model {MODEL} not found. Available models: {models}"
        )

    report = {
        "model": MODEL,
        "server": BASE_URL,
        "runs_per_concurrency": RUNS,
        "benchmarks": [],
    }

    for concurrency in (1, 4):
        report["benchmarks"].append(
            await benchmark_concurrency(concurrency)
        )

    output_path = Path(__file__).parent / "results.json"
    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(f"\nBenchmark report saved to {output_path}")
    for item in report["benchmarks"]:
        print(
            f"Concurrency {item['concurrency']}: "
            f"TTFT={item['avg_ttft_seconds']}s, "
            f"tokens/sec={item['avg_tokens_per_second']}"
        )


if __name__ == "__main__":
    asyncio.run(main())
