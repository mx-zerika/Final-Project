def get_profile_data(game):
    return game.setdefault("student_profile", {
        "display_name": "Student",
        "title": "The Scholar",
        "bio": "",
        "joined": None,
        "avatar": None
    })


def update_profile_data(game, field, value):
    profile = get_profile_data(game)

    allowed_fields = {
        "display_name",
        "title",
        "bio",
        "avatar"
    }

    if field not in allowed_fields:
        return False

    profile[field] = value
    return True

def get_profile_statistics(app):
    return {
        "academic_level": app.level,
        "academic_exp": app.exp,
        "academic_rank": app.get_academic_rank(),
        "completed_lessons": app.mission_index,
        "achievements": len(
            app.game.get("achievements", [])
        ),
        "login_streak": app.game.get("login_streak", 0)
    }

ACHIEVEMENT_DETAILS = {
    "First_Steps": {
        "title": "First Steps",
        "description": "Complete your first lesson."
    },
    "Knowledge_Seeker": {
        "title": "Knowledge Seeker",
        "description": "Continue exploring new knowledge."
    },
    "The Scholar": {
        "title": "The Scholar",
        "description": "Demonstrate dedication to learning."
    },
    "Seven_Day_Streak": {
        "title": "Consistent Scholar",
        "description": "Maintain a seven-day login streak."
    }
}


def get_achievement_details(achievement_id):
    return ACHIEVEMENT_DETAILS.get(
        achievement_id,
        {
            "title": achievement_id.replace("_", " ").title(),
            "description": "An achievement earned through progress."
        }
    )

def get_achievement_collection(game):
    unlocked = game.get("achievements", [])

    return [
        {
            "id": achievement_id,
            **get_achievement_details(achievement_id)
        }
        for achievement_id in unlocked
    ]

def get_all_achievements(game):
    unlocked = set(game.get("achievements", []))

    result = []

    for achievement_id, details in ACHIEVEMENT_DETAILS.items():
        result.append({
            "id": achievement_id,
            "title": details["title"],
            "description": details["description"],
            "unlocked": achievement_id in unlocked
        })

    return result

def record_academic_event(game, event_type, description):
    history = game.setdefault("academic_history", [])

    history.append({
        "type": event_type,
        "description": description,
        "timestamp": __import__("datetime").datetime.now().isoformat()
    })

    return history

def get_recent_activity(game, limit=10):
    history = game.get("academic_history", [])

    return list(reversed(history[-limit:]))

def get_profile_customization_options():
    return {
        "titles": [
            "The Scholar",
            "The Archivist",
            "The Strategist",
            "The Observer",
            "The Researcher"
        ]
    }

def get_profile_overview(app):
    profile = get_profile_data(app.game)

    return {
        "profile": profile,
        "statistics": get_profile_statistics(app),
        "achievements": get_achievement_collection(app.game),
        "recent_activity": get_recent_activity(app.game)
    }
