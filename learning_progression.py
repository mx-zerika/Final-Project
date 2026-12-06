from datetime import datetime

REVIEW_INTERVALS = [1, 3, 7, 14, 30]

def schedule_review(progress, lesson_id, review_stage=0):
    record = get_lesson_record(progress, lesson_id)

    stage = min(review_stage, len(REVIEW_INTERVALS) - 1)

    next_review = (datetime.now() + timedelta(days=REVIEW_INTERVALS[stage]))

    record["next_review"] = next_review.isoformat()
    record["review_stage"] = stage

    return record["next_review"]

def recommend_next_lessons(all_lessons, progress, limit=3):
    completed = set(progress.get("completed_lessons", []))

    recommendations = []

    for lesson in all_lessons:
        lesson_id = lesson.get("id")

        if lesson_id and lesson_id not in completed:
            recommendations.append(lesson)

        if len(recommendations) >= limit:
            break

        return recommendations

def check_learning_milestones(progress):
    completed = len(progress.get("completed_lessons", []))

    milestones = {
        5: "Five_lesson_completed!",
        10: "ten_lesson_completed!",
        25: "Twenty_five_lesson_completed!",
        50: "Fifty_lesson_completed!",
        100: "One_hundred_lesson_completed!"
    }

    unlocked = progress.setdefault("learning_milestones", [])

    for requirement, milestone in milestones.items():
        if completed >= requirement and milestone not in unlocked:
            unlocked.append(milestone)

    return unlocked


def get_learning_insights(progress):
    records = progress.get("lesson_records", {})

    total_attempts = sum(
        record["attempts"]
        for record in records.values()
    )

    total_correct = sum(
        record["correct"]
        for record in records.values()
    )

    accuracy = (
        round(total_correct / total_attempts * 100)
        if total_attempts else 0
    )

    review_count = len(
        progress.get("review_queue", [])
    )

    return {
        "total_attempts": total_attempts,
        "total_correct": total_correct,
        "accuracy": accuracy,
        "review_count": review_count,
        "milestones": progress.get(
            "learning_milestones", []
        )
    }


def get_lesson_record(progress, lesson_id):
    """Get or create a record for one lesosn."""
    if "lesson_records" not in progress:
        progress["lesson_records"] = {}

    if lesson_id not in progress["lesson_records"]:
        progress["lesson_records"][lesson_id] = {
            "attempts": 0,
            "correct": 0,
            "incorrect": 0,
            "last_attempt": None
        }

    return progress["lesson_records"][lesson_id]

def record_attempt(progress, lesson_id, is_correct):
    record = get_lesson_record(progress, lesson_id)

    record["attempts"] += 1
    record["last_attempt"] = datetime.now().isoformat()

    if is_correct:
        record["correct"] += 1
    else:
        record["incorrect"] += 1

    return record

def get_lesson_accuracy(progress, lesson_id):
    record = get_lesson_record(progress, lesson_id)

    if record["attempts"] == 0:
        return 0

    return round(
        record["correct"] / record["attempts"] * 100
    )

def get_topic_progress(progress, topic, lesson_ids):
    completed = progress.get("completed_lessons", [])

    total = len(lesson_ids)
    finished = sum(1 for lesson_id in lesson_ids
                   if lesson_id in completed)

    percentage = (round(finished / total * 100)
                  if total else 0)

    return {
        "topic": topic,
        "completed": finished,
        "total": total,
        "percentage": percentage}

def get_lessons_to_review(progress):
    records = progress.get("lesson_records", {})

    return [
        lesson_id
        for lesson_id, record in records.items()
        if record["incorrect"] > 0
    ]

def get_learning_improvement(progress, lesson_id):
    record = get_lesson_record(progress, lesson_id)

    attempts = record["attempts"]
    correct = record["correct"]

    if attempts == 0:
        return {"accuracy": 0,
                "status": "Not_Started"}

    accuracy = round(correct / attempts * 100)

    if accuracy >= 80:
        status = "Strong"
    elif accuracy >= 50:
        status = "Progressing"
    else: 
        status = "Needs_Review"

    return {"accuracy": accuracy,
            "status": status
            }

def add_to_review_queue(progress, lesson_id):
    queue = progress.setdefault("review_queue", [])

    if lesson_id not in queue:
        queue.append(lesson_id)
    return queue

def remove_from_review_queue(progress, lesson_id):
    queue = progress.setdefault("review_queue", [])

    if lesson_id in queue:
        queue.remove(lesson_id)
        return queue