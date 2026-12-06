import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SUPPORTED_SUBJECTS = (
    "english",
    "python"
)

SUPPORTED_TYPES = (
    "lecture",
    "practical"
)

SUPPORTED_QUESTION_TYPES = (
    "multiple_choice",
    "true_false",
    "short_answer"
)


class LessonValidationError(Exception):
    pass


def validate_lesson(lesson):
    if not isinstance(lesson, dict):
        raise LessonValidationError(
            "Lesson must be a dictionary."
        )

    required = (
        "id",
        "title",
        "question",
        "answers",
        "correct"
    )

    for field in required:
        if field not in lesson:
            raise LessonValidationError(
                f"Missing lesson field: {field}"
            )

    if not isinstance(lesson["answers"], list):
        raise LessonValidationError(
            "Answers must be a list."
        )

    if not lesson["answers"]:
        raise LessonValidationError(
            "Lesson must contain at least one answer."
        )

    if lesson["correct"] not in lesson["answers"]:
        raise LessonValidationError(
            "Correct answer must exist in answers."
        )

    question_type = lesson.get(
        "question_type",
        "multiple_choice"
    )

    if question_type not in SUPPORTED_QUESTION_TYPES:
        raise LessonValidationError(
            f"Unsupported question type: {question_type}"
        )

    lesson.setdefault("question_type", question_type)
    lesson.setdefault("lesson_type", "lecture")
    lesson.setdefault("order", 0)

    if lesson["lesson_type"] not in SUPPORTED_TYPES:
        raise LessonValidationError(
            "Unsupported lesson type."
        )

    return lesson


def load_lessons(subject):
    subject = subject.lower()

    if subject not in SUPPORTED_SUBJECTS:
        raise ValueError(
            f"Unsupported subject: {subject}"
        )

    path = DATA_DIR / f"{subject}_lessons.json"

    if not path.exists():
        raise FileNotFoundError(
            f"Lesson file not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        lessons = json.load(file)

    if not isinstance(lessons, list):
        raise LessonValidationError(
            "Lesson file must contain a list."
        )

    validated = []

    for lesson in lessons:
        validated.append(
            validate_lesson(lesson)
        )

    return sorted(
        validated,
        key=lambda item: item.get("order", 0)
    )


def check_lesson_answer(lesson, answer):
    """
    Validate an answer without awarding rewards.
    Reward handling remains in StudentProtocol.
    """

    validate_lesson(lesson)

    question_type = lesson.get(
        "question_type",
        "multiple_choice"
    )

    correct = lesson["correct"]

    if question_type == "short_answer":
        return (
            str(answer).strip().casefold()
            == str(correct).strip().casefold()
        )

    return answer == correct


def get_lesson_by_id(lessons, lesson_id):
    for lesson in lessons:
        if lesson.get("id") == lesson_id:
            return lesson

    return None


def get_lessons_by_type(lessons, lesson_type):
    return [
        lesson for lesson in lessons
        if lesson.get("lesson_type", "lecture") == lesson_type
    ]
