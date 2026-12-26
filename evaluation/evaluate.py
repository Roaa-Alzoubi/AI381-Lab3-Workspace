"""Evaluate the churn RAG agent using a bilingual golden set."""

import json
import re
import sys
from pathlib import Path

from src.agent import ask_llm, run_agent

ROOT = Path(__file__).resolve().parent.parent


GOLDEN_SET = ROOT / "evaluation" / "golden_set.json"
RESULTS_FILE = ROOT / "evaluation" / "results.json"
COVERAGE_THRESHOLD = 0.75


def normalize(text: str) -> str:
    """Normalize text for exact-match comparison."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    return " ".join(text.split())

def answer_coverage(expected: str, actual: str) -> bool:
    """Check whether the expected answer is contained in the actual answer."""
    return normalize(expected) in normalize(actual)


def judge_answer(question: str, expected: str, actual: str) -> float:
    """Use the LLM to judge whether the answer is correct."""
    prompt = f"""Compare these answers.
Question: {question}
Expected: {expected}
Actual: {actual}

Give 1.0 if the actual answer has the same meaning.
Give 0.5 if it is partially correct.
Give 0.0 if it is wrong.
Return only one number: 1.0, 0.5, or 0.0."""

    response = ask_llm(prompt)
    content = response["choices"][0]["message"]["content"].strip()

    match = re.fullmatch(r"(0(?:\.0+)?|0\.5|1(?:\.0+)?)", content)

    if not match:
        return 0.0

    return float(match.group())


def main():
    with GOLDEN_SET.open(encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for index, item in enumerate(questions, start=1):
        question = item["question"]
        expected = item["expected"]

        print(f"[{index}/{len(questions)}] Evaluating: {question}")

        try:
            agent_result = run_agent(question)
            actual = agent_result["answer"]
            exact_match = (
                normalize(actual) == normalize(expected)
            )

            coverage = answer_coverage(expected, actual)

            judge_score = judge_answer(
                question,
                expected,
                actual,
            )

            results.append({
                "question": question,
                "language": item["language"],
                "expected": expected,
                "actual": actual,
                "exact_match": exact_match,
                "answer_coverage": coverage,
                "judge_score": judge_score,
                "sources": agent_result.get("sources", []),
                "usage": agent_result.get("usage", {}),
            })

            print(
                f"  Exact Match: {exact_match} | "
                f"Judge Score: {judge_score:.2f}"
            )

        except Exception as error:
            print(f"  ERROR: {error}")
            results.append({
                "question": question,
                "language": item["language"],
                "expected": expected,
                "actual": None,
                "exact_match": False,
                "answer_coverage": False,
                "judge_score": 0.0,
                "error": str(error),
            })

    total = len(results)
    exact_accuracy = (
        sum(result["exact_match"] for result in results) / total
        if total else 0.0
    )
    coverage_accuracy = (
        sum(result["answer_coverage"] for result in results) / total
        if total else 0.0
    )
    average_judge = (
        sum(result["judge_score"] for result in results) / total
        if total else 0.0
    )

    report = {
        "total_questions": total,
        "exact_match_accuracy": round(exact_accuracy, 4),
        "answer_coverage_accuracy": round(coverage_accuracy, 4),
        "average_llm_judge_score": round(average_judge, 4),
        "results": results,
    }

    RESULTS_FILE.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\n--- Evaluation Summary ---")
    print(f"Total questions: {total}")
    print(f"Exact Match Accuracy: {exact_accuracy:.1%}")
    print(f"Average LLM Judge Score: {average_judge:.2f}")
    print(f"Report saved to: {RESULTS_FILE}")
    print(f"Answer Coverage: {coverage_accuracy:.1%}")
    if coverage_accuracy < COVERAGE_THRESHOLD:
        print(
            f"CI GATE FAILED: Answer coverage "
            f"{coverage_accuracy:.1%} is below "
            f"{COVERAGE_THRESHOLD:.1%}"
        )
        sys.exit(1)

    print(
        f"CI GATE PASSED: Answer coverage "
        f"{coverage_accuracy:.1%} meets "
        f"{COVERAGE_THRESHOLD:.1%}"
    )
if __name__ == "__main__":
    main()
