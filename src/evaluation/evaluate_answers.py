import json
import time

from src.graph.workflow import rag_graph
from src.evaluation.answer_metrics import answer_coverage
from src.generation.validation import validate_citations


def evaluate_answers(test_file):
    with open(test_file, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    results = []

    for test in test_cases:
        print(f"\nEvaluating {test['question_id']}...")

        graph_result = rag_graph.invoke({
            "question": test["question"],
            "as_of_date": "2025-07-01",
            "retry_count": 0
        })

        answer = graph_result["answer"]
        context = graph_result["context"]

        if test["question_id"] == "Q004":
            for item in context:
                if item["clause_no"] == "6":
                    print("\nCLAUSE 6 CONTEXT:")
                    print(item["text"])

        coverage_result = answer_coverage(
            question=test["question"],
            answer=answer,
            expected_points=test["expected_points"],
            context=context
        )

        citation_result = validate_citations(
            answer=answer,
            context=context
        )

        result = {
            "question_id": test["question_id"],
            "coverage": coverage_result["coverage"],
            "citation_valid": citation_result["is_valid"],
            "validation_errors": citation_result["errors"],
            "coverage_details": coverage_result["details"]
        }

        results.append(result)

        print(
            f"Coverage: {result['coverage']:.2f} | "
            f"Citations valid: {result['citation_valid']}"
        )

        time.sleep(10)

    average_coverage = (
        sum(r["coverage"] for r in results) / len(results)
        if results else 0.0
    )

    citation_validity_rate = (
        sum(r["citation_valid"] for r in results) / len(results)
        if results else 0.0
    )

    summary = {
        "total_questions": len(results),
        "average_coverage": average_coverage,
        "citation_validity_rate": citation_validity_rate,
        "results": results
    }

    with open(
        "data/evaluation/answer_results.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Questions: {len(results)}")
    print(f"Average coverage: {average_coverage:.3f}")
    print(f"Citation validity rate: {citation_validity_rate:.3f}")

    return summary


if __name__ == "__main__":
    evaluate_answers("data/evaluation/answer_test.json")
