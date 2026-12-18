
# AI381 MLOps — Churn Prediction Project

Dr. Tariq Al-Omari · AI381 Machine Learning Operations · JUST · Fall 2026/27

## Overview

This repository extends the churn prediction service with Kubernetes deployment, GitOps, monitoring, load testing, SLO evaluation, data drift analysis, and cloud cost estimation.

## Lab 5 Features

- Kubernetes Deployment and Service
- Readiness and liveness probes
- Resource requests and limits
- Horizontal Pod Autoscaler (HPA)
- Argo CD GitOps synchronization
- Prometheus metrics and alert rules
- Grafana monitoring dashboard
- k6 load testing
- Availability and latency SLO rules
- PSI-based data drift report
- AKS and Azure Container Apps cost comparison

## Repository Structure

- `deploy/base/` — Lab 5 Kubernetes manifests
- `k8s/base/` — Active manifests monitored by Argo CD
- `monitoring/` — Dashboard JSON, SLO rules, and monitoring values
- `drift/` — Data drift analysis script
- `reports/` — Generated HTML drift report
- `loadtest/` — k6 load test and results
- `COST.md` — Cloud cost estimation
- `REFLECTION.md` — Lab reflections

## Deployment

The active Argo CD Application currently monitors:

- Repository: `Roaa-Alzoubi/AI381-Lab3-Workspace`
- Branch: `lab5-kubernetes`
- Path: `k8s/base`

Build the Lab 5 manifests:

```bash
kubectl kustomize deploy/base
```

## Monitoring

The Grafana dashboard includes prediction probability distribution, average prediction probability, p95 request latency, HTTP error rate, and HTTP request rate.

Prometheus includes availability and latency SLO rules.

## Load Testing

The recorded k6 test completed 760 requests with 100% successful checks and approximately 160.45 ms p95 latency.

## Data Drift

Run:

```bash
python3 drift/drift_report.py
```

The generated report is saved to `reports/drift_report.html`.

## Cloud Cost Estimation

See `COST.md` for the estimated monthly cost comparison between AKS and Azure Container Apps.

## Earlier Lab 3 Documentation

The original Lab 3 README is preserved in `README-lab3-backup.md`.
