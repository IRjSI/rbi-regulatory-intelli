import json

from src.retrieval.hybrid import hybrid_search
from src.retrieval.context import get_clause_context
from src.generation.llm import generate_answer
from src.generation.validation import validate_citations
from src.evaluation.answer_metrics import answer_coverage


with open("data/evaluation/answer_test.json", encoding="utf-8") as f:
    dataset = json.load(f)


coverage_scores = []
valid_citations = []


for item in dataset:

    query = item["question"]

    results = hybrid_search(query)
    context = get_clause_context(results)

    answer = generate_answer(query, context)

    validation = validate_citations(answer, context)

    coverage_result = answer_coverage(
        query,
        answer,
        item["expected_points"],
        context
    )

    coverage = coverage_result["coverage"]

    print("Coverage details:")
    for point in coverage_result["details"]:
        print(point)

    # ---- checking why low quality for answer coverage ----
    print("\n--- RETRIEVED CONTEXT ---")

    for item in context:
        print(
            f"\nClause: {item['clause_no']}"
            f"\nHeading: {item['heading']}"
            f"\nText: {item['text'][:1000]}"
        )

    # the problem maybe the verbatim check, we should check the essence of the points not the points themselves
    # use LLM in answer_coverage() too?


    print("\n--- GENERATED ANSWER ---")
    print(answer.model_dump_json(indent=2))


    coverage_scores.append(coverage)
    valid_citations.append(int(validation["is_valid"]))

    print(f"\nQuestion: {query}")
    print(f"Coverage: {coverage:.2f}")
    print(f"Citations valid: {validation['is_valid']}")
    print(f"Validation errors: {validation['errors']}")

print("\n========== EVALUATION SUMMARY ==========")
print("Average answer coverage:", round(sum(coverage_scores) / len(coverage_scores), 3))
print("Citation validity rate:", round(sum(valid_citations) / len(valid_citations), 3))