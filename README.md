# AI381 Lab 3 — Churn Prediction MLOps

Dr. Tariq Al-Omari · AI381 Machine Learning Operations · JUST · Fall 2026/27

## Overview

This project implements an end-to-end MLOps workflow for a customer churn prediction service.

It extends the churn API with experiment tracking, candidate model evaluation, automated model promotion, containerization, CI/CD, and deployment verification.

## Current Champion

The selected champion is `logreg_balanced`.

| Metric | Result |
|---|---:|
| ROC-AUC | 0.797 |
| F1-score | 0.589 |
| p95 inference latency | 7.66 ms |
| Model size | 3.55 KB |

The champion improved F1 from 0.495 to 0.589, exceeding the configured minimum improvement threshold.

See [MODEL_SELECTION.md](MODEL_SELECTION.md) for the candidate comparison and selection details.

## Project Features

- FastAPI prediction service with `/health`, `/predict`, and `/metrics`.
- Input validation and data schema checks.
- MLflow experiment tracking using Docker Compose.
- Three candidate models evaluated using performance, latency, model size, and contract-level metrics.
- Automated champion promotion gate.
- MLflow model registration and `@champion` alias.
- Multi-stage Docker image with a non-root runtime.
- GitHub Actions workflows for testing, training, model promotion, image building, scanning, and publishing.
- Docker Compose deployment with a smoke test.

## Setup

Create a virtual environment using `python3 -m venv .venv` and activate it using `source .venv/bin/activate`.

Install development dependencies using `pip install -r requirements-dev.txt`.

## Run Tests and Linting

Run the test suite using `pytest -q`.

Check code quality using `ruff check .`.

## Build the Docker Image

Build the image using:

`docker build --build-arg GIT_SHA=$(git rev-parse HEAD) -t churn-api:local .`

## Local Deployment

The implemented deployment target is local Docker Compose.

Start the API using:

`docker compose -f docker-compose.deploy.yml up -d`

Check the deployment using:

`docker compose -f docker-compose.deploy.yml ps`

Run the smoke test using:

`bash scripts/smoke_test.sh http://localhost:8000`

Stop the deployment using:

`docker compose -f docker-compose.deploy.yml down`

## MLflow and Model Promotion

The MLflow environment is defined in `docker-compose.mlflow.yml`.

The training workflow evaluates three candidate models and records parameters, metrics, a data hash, the model signature, and model artifacts.

The promotion gate checks candidate eligibility and compares the selected candidate against the current champion before promotion.

See `MODEL_SELECTION.md` for the candidate comparison.

## GitHub Actions and Container Registry

GitHub Actions automates testing and model training.

The CI workflow builds the Docker image, runs a smoke test, scans the image with Trivy, and publishes it to GitHub Container Registry (GHCR) when the workflow conditions are met.

Published images are tagged using the Git commit SHA.

## Deployment Scope

The implemented deployment target for this project is local Docker Compose.

The Azure deployment workflow is retained as an example configuration and is not part of the active deployment path.

## Repository Structure

- `.github/workflows/` — CI and training workflows.
- `artifacts/` — Champion model and metadata.
- `data/` — Dataset files.
- `scripts/` — Promotion and smoke-test scripts.
- `src/app/` — FastAPI application.
- `src/train/` — Model training workflows.
- `tests/` — API, model, and data tests.
- `Dockerfile` — Docker image instructions.
- `docker-compose.deploy.yml` — Local API deployment.
- `docker-compose.mlflow.yml` — MLflow services.
- `MODEL_SELECTION.md` — Candidate model comparison.
- `requirements.txt` — Runtime dependencies.
- `requirements-dev.txt` — Development dependencies.

---

# Lab 6 — LLMOps: Serve, Build, Trace, Evaluate and Price

## Local LLM Serving

This extension serves the Qwen 2.5 0.5B model locally using Ollama.

- Model: `qwen2.5:0.5b`
- Quantization: Q4_K_M
- Serving engine: Ollama
- API endpoint: `http://localhost:11434/v1`
- Execution mode: Local execution, approved by the course instructor as an alternative to Azure deployment.

Make sure Ollama is running and the model is available before starting the agent.

## RAG Agent

The Lab 6 agent is implemented in `src/agent.py`.

Its capabilities include:

- Retrieving relevant information from bilingual Arabic and English knowledge documents.
- Generating answers using the local Ollama model.
- Calling the existing Lab 5 churn prediction API through a single prediction tool.
- Returning prediction results and retrieved source information.

Knowledge documents are stored in `docs/`.

## Tracing

MLflow tracing is integrated into the agent.

The traced operations include:

- Agent execution.
- Document retrieval.
- LLM calls and token usage.
- Churn prediction tool calls.

Trace data is stored locally in `mlflow-lab6.db`.

## Evaluation

The evaluation implementation is located in `evaluation/`.

- Golden dataset: 20 questions, including Arabic and English questions.
- Exact Match evaluation.
- LLM-as-a-Judge evaluation.
- Answer Coverage metric.
- CI evaluation threshold: 75% Answer Coverage.

The Answer Coverage gate checks expected-answer text coverage and should not be interpreted as a complete semantic correctness measure. LLM-as-a-Judge scores are experimental.

Run the evaluation using:

```bash
.venv/bin/python -m evaluation.evaluate
```

## Benchmark Dashboard

A visual dashboard summarizes local LLM performance.

It includes:
- Time to First Token (TTFT).
- Average total request latency.
- Generation throughput in tokens per second.
- Average generated tokens.

Dashboard image: `benchmarks/dashboard.png`.

Generate it with:

```bash
.venv/bin/python benchmarks/dashboard.py
```

## Guardrails

The agent validates user input before retrieval, prediction, or LLM execution.

Implemented protections:
- Maximum input length of 2,000 characters.
- Email and phone number detection to reduce PII exposure.
- English and Arabic prompt-injection detection.
- Empty and invalid input rejection.

Guardrail tests are included in `tests/test_guardrails.py`.

Run the tests with:

```bash
.venv/bin/python -m pytest -q tests

```

## Local Benchmark Results

The local model was benchmarked using Ollama at concurrency levels 1 and 4.

| Metric | Concurrency 1 | Concurrency 4 |
|---|---:|---:|
| Average TTFT | 0.0724 s | 3.2289 s |
| Average total latency | 2.6632 s | 5.3461 s |
| Throughput | 25.45 tokens/s | 27.84 tokens/s |

Detailed results are available in `benchmarks/results.json`.

These measurements are from a local experiment and depend on hardware and system load.

## Cost Analysis

This implementation uses a locally hosted Ollama model.

- No paid cloud LLM API is used.
- No Azure hosting charges are incurred.
- Local inference has no per-request model API fee.
- Electricity and hardware costs are not included in the measurements.

See `COST.md` for further details.

## Deployment Scope

The instructor approved local execution as an alternative to Azure deployment.

This submission demonstrates local LLM serving, agent execution, tracing, evaluation, benchmarking, and guardrails.

Azure Container Apps deployment and cloud cost measurements were not performed.
