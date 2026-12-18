# Cloud Deployment Cost Comparison

## Assumptions

This comparison estimates the monthly cost of running the Churn Prediction API
as a small production-style workload.

- Currency: USD
- Billing period: 730 hours per month
- Region: Azure East US (illustrative)
- Workload: Small API with low to moderate traffic
- Prices are estimates, not a formal Azure quotation.

## Option 1: Azure Kubernetes Service (AKS)

Assumptions:
- One small Linux worker node running continuously.
- AKS Free management tier.
- Managed disk for persistent storage.
- Load Balancer and public networking.

| Resource | Estimated monthly cost |
|---|---:|
| Virtual machine compute | $55–70 |
| Managed disk | $5 |
| Load Balancer and public IP | $15–25 |
| AKS cluster management (Free tier) | $0 |
| **Estimated monthly total** | **$75–100** |

The actual cost depends on VM SKU, region, disk type, networking,
and workload requirements.

## Option 2: Azure Container Apps (Consumption)

Assumptions:
- Consumption plan.
- Minimum replicas: 0.
- Maximum replicas: 3.
- Application scales to zero when idle.
- Low request volume within the monthly free grant.

| Resource | Estimated monthly cost |
|---|---:|
| Active vCPU and memory usage | $0–5 |
| HTTP requests within free grant | $0 |
| Compute while scaled to zero | $0 |
| **Estimated monthly total** | **$0–10** |

Additional charges may apply for Log Analytics, networking,
container registry storage, and usage beyond the free grant.

## Comparison

| Platform | Estimated monthly cost |
|---|---:|
| Azure Kubernetes Service | $75–100 |
| Azure Container Apps | $0–10 |

## Conclusion

Azure Kubernetes Service is preferable when the application needs
Kubernetes orchestration, advanced deployment control, and a platform
for multiple microservices.

Azure Container Apps is preferable for a small API with variable traffic
because it supports automatic scaling and scale-to-zero, reducing costs
when the application is idle.

For this low-traffic Churn API, Azure Container Apps is the more
cost-effective option. AKS is more suitable when Kubernetes capabilities
are an important operational requirement.

## Pricing References

- AKS Pricing:
  https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/

- Azure Container Apps Pricing:
  https://azure.microsoft.com/en-us/pricing/details/container-apps/

- AKS Pricing Tiers:
  https://learn.microsoft.com/en-us/azure/aks/free-standard-pricing-tiers

- Container Apps Billing:
  https://learn.microsoft.com/en-us/azure/container-apps/billing
