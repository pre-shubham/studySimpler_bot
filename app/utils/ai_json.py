
import json
import re


def parse_ai_json(response):

    if not isinstance(response, str):
        raise ValueError("Invalid AI response")

    response = response.strip()

    # Remove Markdown code fences if present

    response = re.sub(
        r"^```(?:json)?\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    response = re.sub(
        r"\s*```$",
        "",
        response
    )

    data = json.loads(response)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")

    return data


def validate_quiz(data, expected_count):

    questions = data.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Invalid questions list")

    if len(questions) != expected_count:
        raise ValueError("Incorrect question count")

    seen = set()

    for item in questions:

        if not isinstance(item, dict):
            raise ValueError("Invalid question object")

        question = item.get("question")
        options = item.get("options")
        correct = item.get("correct_index")
        explanation = item.get("explanation")

        if (
            not isinstance(question, str)
            or not question.strip()
            or len(question) > 1000
        ):
            raise ValueError("Invalid question")

        normalized = question.strip().casefold()

        if normalized in seen:
            raise ValueError("Duplicate question")

        seen.add(normalized)

        if (
            not isinstance(options, list)
            or len(options) != 4
        ):
            raise ValueError("Expected four options")

        if not all(
            isinstance(option, str)
            and option.strip()
            and len(option) <= 100
            for option in options
        ):
            raise ValueError("Invalid option")

        if len({
            option.strip().casefold()
            for option in options
        }) != 4:
            raise ValueError("Duplicate options")

        if type(correct) is not int or not 0 <= correct <= 3:
            raise ValueError("Invalid correct index")

        if (
            not isinstance(explanation, str)
            or not explanation.strip()
            or len(explanation) > 1500
        ):
            raise ValueError("Invalid explanation")

    return questions


def validate_interview(data):

    question = data.get("question")
    expected = data.get("expected_answer")
    key_points = data.get("key_points")

    if (
        not isinstance(question, str)
        or not question.strip()
        or len(question) > 1500
    ):
        raise ValueError("Invalid interview question")

    if (
        not isinstance(expected, str)
        or not expected.strip()
        or len(expected) > 3000
    ):
        raise ValueError("Invalid reference answer")

    if (
        not isinstance(key_points, list)
        or not key_points
        or len(key_points) > 10
        or not all(
            isinstance(point, str)
            and point.strip()
            and len(point) <= 500
            for point in key_points
        )
    ):
        raise ValueError("Invalid key points")

    return data


def validate_evaluation(data):

    score = data.get("score")

    if type(score) is not int or not 0 <= score <= 10:
        raise ValueError("Invalid interview score")

    fields = [
        "strengths",
        "improvements",
        "ideal_answer"
    ]

    for field in fields:

        value = data.get(field)

        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > 2000
        ):
            raise ValueError(
                f"Invalid evaluation field: {field}"
            )

    return data
