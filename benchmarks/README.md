# Local LLM Benchmark Report

## Environment

- Serving engine: Ollama
- Model: qwen2.5:0.5b
- Model size: approximately 494M parameters
- Quantization: Q4_K_M
- API: Ollama local generate endpoint
- Execution mode: Local (professor-approved alternative to Azure deployment)

## Methodology

The benchmark sends requests to the local Ollama server and measures:

- **Time to First Token (TTFT):** elapsed time until the first generated text chunk.
- **Generation throughput:** generated tokens per second, using Ollama's `eval_count` and `eval_duration`.
- **Concurrency:** one request and four simultaneous requests.
- Three batches were executed for each concurrency level.

The benchmark results are stored in `results.json`.

## Results

| Metric | Concurrency 1 | Concurrency 4 |
|---|---:|---:|
| Requests | 3 | 12 |
| Average TTFT | 1.3554 s | 3.3716 s |
| Average generation throughput | 27.79 tokens/s | 27.49 tokens/s |
| Average total request time | 3.4029 s | 5.5047 s |

## Observations

- Generation throughput remained close to 27.5 tokens/s at both concurrency levels.
- Average TTFT increased under concurrency, indicating additional waiting before generation starts.
- The first request showed a cold-start effect, with a noticeably higher TTFT than subsequent requests.
- Results are specific to the local machine and should not be interpreted as cloud deployment performance.

## Limitations

- This benchmark measures local Ollama inference, not vLLM or Azure Container Apps.
- The first request may include model loading and initialization overhead.
- Only three batches were measured per concurrency level.
- The concurrency-four result contains twelve individual requests across three batches.

## Reproduction

From the project root, run:

```bash
.venv/bin/python benchmarks/benchmark.py
```
