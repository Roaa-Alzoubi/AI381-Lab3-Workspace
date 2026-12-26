"""Traced churn assistant using Ollama and the Lab 5 prediction API."""

import os
from pathlib import Path

import httpx
import mlflow

from src.guardrails import validate_input
from src.retrieval import extractive_answer, retrieve

OLLAMA_URL = os.getenv(
    "OLLAMA_BASE_URL", "http://localhost:11434/v1"
)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
CHURN_API_URL = os.getenv(
    "CHURN_API_URL", "http://localhost:8000"
)

LAB6_DB = Path(__file__).resolve().parent.parent / "mlflow-lab6.db"
mlflow.set_tracking_uri(
    os.getenv("LAB6_MLFLOW_TRACKING_URI", f"sqlite:///{LAB6_DB}")
)


def ask_llm(message: str) -> dict:
    """Call Ollama and trace the LLM request and token usage."""
    with mlflow.start_span(
        name="ollama_llm",
        span_type="LLM",
    ) as span:
        span.set_inputs({"prompt": message, "model": OLLAMA_MODEL})

        response = httpx.post(
            f"{OLLAMA_URL}/chat/completions",
            json={
                "model": OLLAMA_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful bilingual customer churn assistant. "
                            "Answer in the same language as the user's question. "
                            "Use the provided knowledge to answer factual questions. "
                            "Be concise and do not invent facts. "
                            "Do not add abbreviations, translations, or technical terms "
                            "that are not present in the retrieved knowledge. "
                            "For Arabic questions, answer in clear natural Arabic "
                            "without adding unrelated terminology."
                        ),
                    },
                    {"role": "user", "content": message},
                ],
                "stream": False,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        result = response.json()

        usage = result.get("usage", {})
        span.set_outputs({
            "answer": result["choices"][0]["message"]["content"],
            "usage": usage,
        })

        for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
            if key in usage:
                span.set_attribute(
                    f"llm.usage.{key}", int(usage[key])
                )

        return result


def predict_churn(customer: dict) -> dict:
    """Call and trace the existing Lab 5 churn prediction API."""
    with mlflow.start_span(
        name="churn_prediction_tool",
        span_type="TOOL",
    ) as span:
        span.set_inputs(customer)

        response = httpx.post(
            f"{CHURN_API_URL}/predict",
            json=customer,
            timeout=30.0,
        )
        response.raise_for_status()
        result = response.json()

        span.set_outputs(result)
        return result


def run_agent(message: str, customer: dict | None = None) -> dict:
    """Run the traced RAG agent and optional prediction tool."""
    with mlflow.start_span(
        name="churn_agent",
        span_type="CHAIN",
    ) as span:
        span.set_inputs({
            "message": message,
            "customer": customer,
        })

        rejection = validate_input(message)
        if rejection:
            output = {
                "answer": rejection,
                "prediction": None,
                "sources": [],
                "usage": {},
            }
            span.set_outputs(output)
            return output

        with mlflow.start_span(
            name="document_retrieval",
            span_type="RETRIEVER",
        ) as retrieval_span:
            retrieval_span.set_inputs({
                "query": message,
                "top_k": 2,
            })
            documents = retrieve(message, top_k=2)
            retrieval_span.set_outputs({
                "documents": documents,
                "sources": [doc["source"] for doc in documents],
            })

        context = "\n\n".join(
            f"Source: {doc['source']}\n{doc['text']}"
            for doc in documents
        )

        prediction = None

        if customer is not None:
            prediction = predict_churn(customer)
            instructions = (
                "Explain the prediction for exactly ONE customer. "
                "Convert churn_probability to a percentage accurately. "
                "Do not mention a time period or invent reasons. "
                "Treat model_version only as a technical version ID. "
                "Never change the prediction probability."
            )
        else:
            instructions = (
                "Answer the user's knowledge question directly. "
                "Use the retrieved information when relevant. "
                "Answer in the same language as the question. "
                "Do not discuss a customer prediction because none was requested."
            )

        prompt = (
            f"User question: {message}\n\n"
            f"Retrieved knowledge:\n"
            f"{context or 'No relevant documents found.'}\n\n"
            f"ML prediction result: {prediction}\n\n"
            f"Instructions: {instructions}"
        )

        result = ask_llm(prompt)
        llm_answer = result["choices"][0]["message"]["content"]

        answer = llm_answer

        if customer is not None:
            probability = float(prediction["churn_probability"])
            percentage = probability * 100
            is_arabic = any("\u0600" <= char <= "\u06ff" for char in message)

            if is_arabic:
                answer = (
                    f"تشير نتيجة النموذج إلى أن احتمال تسرّب هذا العميل "
                    f"هو {percentage:.0f}%."
                )
            else:
                answer = (
                    f"The model predicts a {percentage:.0f}% "
                    f"churn probability for this customer."
                )
        else:
            extracted = extractive_answer(message, documents)
            if extracted:
                answer = extracted

        output = {
            "answer": answer,
            "prediction": prediction,
            "sources": [doc["source"] for doc in documents],
            "usage": result.get("usage", {}),
        }

        span.set_outputs(output)
        return output
