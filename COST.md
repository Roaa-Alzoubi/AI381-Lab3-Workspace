# Lab 6 - Cost Analysis

## 1. Local Deployment

This project uses Ollama to serve the Qwen 2.5 0.5B model locally.

- Serving engine: Ollama
- Model: qwen2.5:0.5b
- Quantization: Q4_K_M
- Deployment: Local machine
- Inference API: localhost:11434

The local setup does not require a cloud inference endpoint or a paid model API.

## 2. Cost Components

| Component | Cost |
|---|---|
| Ollama software | Free, open-source |
| Qwen 2.5 0.5B model | No per-request API fee |
| Local inference | No cloud hosting fee |
| Electricity | Variable, depends on hardware and usage |
| Azure Container Apps | Not used in this implementation |

The main operating cost of local inference is electricity. An exact amount is not reported because power consumption and the applicable electricity tariff were not measured.

## 3. Cloud Deployment Comparison

A cloud deployment such as Azure Container Apps would introduce infrastructure charges based on allocated CPU, memory, active usage, and scaling configuration.

The original cloud deployment was replaced with local execution with the professor's permission. Therefore, this project does not claim to have measured Azure hosting costs.

## 4. Cost Optimization

The following choices help keep the local setup lightweight:

- Use a small 0.5B parameter model.
- Use Q4_K_M quantization to reduce memory requirements.
- Run inference locally instead of paying per-token API charges.
- Avoid unnecessary cloud resources.

## 5. Conclusion

The implemented local setup has no direct model API or cloud hosting charges. Electricity and the cost of the existing computer are the main indirect costs.

This cost analysis reflects the actual local implementation and does not present estimated cloud savings as measured results.
