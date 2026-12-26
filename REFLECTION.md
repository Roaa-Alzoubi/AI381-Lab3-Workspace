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

# Lab 6 Reflection: Serve an LLM, Build an Agent, Trace, Evaluate, Price It

## 1. Local LLM serving

I served the Qwen 2.5 0.5B model locally using Ollama. I used local execution as an instructor-approved alternative to Azure deployment.

This helped me understand how a small language model can be served and tested on limited hardware. I also learned that model performance depends on available resources and concurrency.

## 2. Building a RAG agent

I built a bilingual customer churn agent using English and Arabic knowledge documents. The agent retrieves relevant information and can call the existing churn prediction API when customer data is provided.

I learned how retrieval, language model generation, and an existing ML prediction service can work together in one workflow.

## 3. Tracing and observability

I used MLflow tracing to record agent execution, document retrieval, LLM requests, and prediction tool calls.

I also recorded token usage where available. This helped me understand how tracing makes multi-step agent workflows easier to inspect and debug.

## 4. Evaluation and limitations

I created a golden evaluation set containing 20 questions in English and Arabic.

The latest evaluation achieved 25% exact match and 80% answer coverage. The LLM-as-a-judge score was approximately 0.42, but I found that the judge was not always consistent, even for identical answers.

This taught me that evaluation metrics must be interpreted carefully. A passing coverage threshold does not necessarily mean that every answer is semantically correct.

## 5. Guardrails and responsible execution

I implemented input validation to reject excessively long inputs, email addresses, phone numbers, and detected prompt-injection attempts in English and Arabic.

I learned that guardrails should run before retrieval, prediction, and LLM execution to reduce unnecessary processing and improve safety.

## 6. Cost and deployment trade-offs

I used local Ollama inference instead of paid cloud model hosting. This avoided cloud inference and hosting charges for this experiment, although local electricity and hardware costs still apply.

Azure deployment and cloud cost measurements were not performed because local execution was approved by the instructor.

## 7. What I would improve next

I would improve the retrieval quality, expand the bilingual evaluation dataset, and use a more reliable semantic evaluation method.

I would also investigate the effect of concurrency on latency and explore more detailed monitoring of token usage and model performance.

Overall, this lab helped me understand that operating an LLM agent involves more than generating responses. It also requires retrieval, integration with existing tools, tracing, evaluation, guardrails, benchmarking, and cost awareness.
