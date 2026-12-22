def answer_coverage(answer, expected_points):
    
    answer_text = " ".join([
        answer.answer,
        answer.interpretation,
        *[
            requirement.requirement
            for requirement in answer.requirements
        ]
    ]).lower()

    covered = sum(
        point.lower() in answer_text
        for point in expected_points
    )

    return covered / len(expected_points) if expected_points else 0.0