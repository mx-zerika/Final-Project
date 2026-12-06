from systems.subject_system import get_subject_statistics


def get_dashboard_data(app):
    game = getattr(app, "game", {}) or {}

    missions = getattr(app, "mission", []) or []
    mission_index = getattr(app, "mission_index", 0)

    total_missions = len(missions)
    completed_missions = min(mission_index, total_missions)

    subject_progress = getattr(
        app, "subject_progress", {}
    )

    subjects = {}

    for subject in ("english", "python"):
        try:
            subjects[subject] = get_subject_statistics(
                subject_progress, subject
            )
        except (KeyError, TypeError, ValueError):
            subjects[subject] = {
                "level": 1,
                "exp": 0,
                "exp_required": 100,
                "completed_count": 0
            }

    return {
        "level": getattr(app, "level", 1),
        "exp": getattr(app, "exp", 0),
        "rank": (
            app.get_academic_rank()
            if callable(getattr(app, "get_academic_rank", None))
            else "STUDENT"
        ),
        "completed_missions": completed_missions,
        "total_missions": total_missions,
        "coins": game.get("coins", 0),
        "current_streak": game.get("current_streak", 0),
        "best_streak": game.get("best_streak", 0),
        "total_lessons": game.get("total_lessons_completed", 0),
        "subjects": subjects,
        "recent_activity": list(
            reversed(game.get("reward_history", [])[-5:])
        )
    }

def get_dashboard_progress(data):
    total = data["total_missions"]

    if total <= 0:
        return 0

    return min(
        100,
        round(
            data["completed_missions"] / total * 100
        )
    )
