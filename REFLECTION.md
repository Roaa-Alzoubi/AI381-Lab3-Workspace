# Lab 3 Reflection

## 1. What I learned

This lab helped me understand that an ML model is not ready for production just because it achieves a good evaluation score. A reliable ML workflow should track the training data, parameters, metrics, model artifacts, and the relationship between the model and the code used to build it.

I also learned how MLflow can make experiments easier to compare and how a promotion gate can prevent a model from being promoted when it does not meet predefined requirements.

## 2. Why I selected Logistic Regression Balanced

I compared Logistic Regression Balanced, Random Forest, and Gradient Boosting using the same dataset and train/test split.

I selected Logistic Regression Balanced because it achieved the highest overall F1 score (0.5890) and AUC (0.7975), while keeping inference latency low (7.66 ms) and model size small (3.55 KB).

However, this choice has a trade-off. Random Forest achieved a better worst-case contract-slice F1 score (0.4000 compared with 0.3333). The selected model therefore performs better overall, but its performance on two-year contracts needs further investigation.

## 3. What happened when the promotion gate blocked a model

I tested the promotion gate with a deliberately weak model on a separate branch.

The training and candidate evaluation steps completed, but the promotion gate failed with exit code 1. This demonstrated that the workflow can stop a model from being promoted when it does not satisfy the promotion requirements.

I kept the pull request open and did not merge the weak-model experiment into the main branch.

This taught me that automated gates are useful because they make model-quality requirements enforceable rather than relying only on manual review.

## 4. Deployment and lineage

I deployed the API locally using Docker Compose and verified it with the smoke test. The container reported a healthy status, and the API returned a valid prediction.

I also learned that lineage requires more than displaying a commit SHA in an API response. The Docker image, deployed application, Git commit, and MLflow training run should all be connected and consistent.

During verification, I found that the deployed application reported commit 806e325, while the existing MLflow run recorded an earlier source commit and a local Git SHA. This showed me why lineage metadata must be checked against the original training run rather than assumed to be correct.

## 5. What I would improve next

I would investigate the low F1 score for two-year contracts and evaluate the model on newer data to detect possible data drift.

I would also make the training workflow record the exact Git commit consistently in MLflow and the deployed image, so that every production model can be traced back to its training code, dataset, and experiment.

Overall, this lab taught me to treat model deployment as a controlled and traceable process, not simply as running an API.

# Lab 5 Reflection

## 1. Kubernetes Deployment

I extended the churn prediction service deployment using Kubernetes manifests. I configured the Deployment, Service, health probes, resource settings, and Horizontal Pod Autoscaler (HPA). I verified that the API Pod was running and ready.

## 2. GitOps with Argo CD

I configured Argo CD to monitor the lab branch and synchronize the Kubernetes manifests from the GitHub repository. This helped me understand how GitOps keeps the deployed configuration aligned with the repository.

## 3. Monitoring and Observability

I integrated Prometheus metrics and Grafana dashboards to monitor request rate, p95 latency, HTTP error rate, and prediction probability distribution. I also configured alert rules and SLO rules for availability and latency.

## 4. Load Testing and Scaling

I used k6 to generate API traffic and evaluate service behavior under load. The recorded test completed 760 requests with 100% successful checks and a p95 latency of approximately 160.45 ms. I also observed HPA scaling during the load test.

## 5. Data Drift and Cost Estimation

I compared two churn datasets using Population Stability Index (PSI). The report showed low drift across the analyzed features. I also prepared a cost comparison between AKS and Azure Container Apps, including the possibility of scaling to zero.

## 6. What I Would Improve Next

I would improve the monitoring dashboard with additional historical analysis, test alert behavior under controlled failure conditions, and validate the deployment recovery process more extensively. I would also refine the cloud cost estimates using the actual deployment region and workload requirements.

Overall, this lab helped me understand that production ML services require more than a working prediction API. They need reliable deployment, continuous monitoring, automated scaling, data quality checks, and operational cost awareness.
