import json
from pathlib import Path
from datetime import date, timedelta

SAVE_PATH = Path("data/game_data.json")

def create_game_default():
    return {
        "coins": 0,
        "current_streak": 0,
        "best_streak": 0,
        "last_active": None,
        "total_lessons_completed": 0,
        "completed_ids": [],
        "daily_date": str(date.today()),
        "daily_lessons": 0,
        "daily_practicals": 0,
        "claimed_quests": [],
        "unlocked_badges": [],
        "reward_history": []        
    }

def load_game():
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not SAVE_PATH.exists():
        data = create_game_default()
        save_game(data)
        return data

    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as file:
            saved = json.load(file)

        default = create_game_default()
        default.update(saved)
        default.setdefault("reward_history", [])

        return default

    except (json.JSONDecodeError, OSError, TypeError):
        return create_game_default()

def save_game(data):
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(SAVE_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def refresh_daily_data(data):
    today = str(date.today())

    if data.get("daily_date") != today:
        data["daily_date"] = today
        data["daily_lessons"] = 0
        data["daily_practicals"] = 0
        data["claimed_quests"] = []

    return data  

def update_streak(data):
    today = date.today()
    last_active = data.get("last_active")

    if last_active == str(today):
        return

    yesterday = str(today - timedelta(days=1))

    if last_active == yesterday:
        data["current_streak"] += 1
    else:
        data["current_streak"] = 1

    data["best_streak"] = max(data["best_streak"], data["current_streak"])
    data["last_active"] = str(today)
    
DAILY_QUESTS = [
    {
        "id": "FIRST_LESSON",
        "title": "First Steps",
        "description": "Complete one lesson today.",
        "target": 1,
        "reward": 10,
        "type": "lessons"
    },
    {
        "id": "STUDY_SESSION",
        "title": "Dedicated Scholar",
        "description": "Complete three lessons today.",
        "target": 3,
        "reward": 25,
        "type": "lessons"
    },
    {
        "id": "PRACTICAL_TASK",
        "title": "Applied Knowledge",
        "description": "Complete one practical lesson.",
        "target": 1,
        "reward": 15,
        "type": "practicals"
    }
]

BADGES = [
    {
        "id": "FIRST_LESSON",
        "title": "The Beginning",
        "description": "Complete your first lesson.",
        "requirement": 1
    },
    {
        "id": "TEN_LESSONS",
        "title": "Knowledge Seeker",
        "description": "Complete ten lessons.",
        "requirement": 10
    },
    {
        "id": "FIFTY_LESSONS",
        "title": "The Scholar",
        "description": "Complete fifty lessons.",
        "requirement": 50
    },
    {
        "id": "SEVEN_DAY_STREAK",
        "title": "Consistent Mind",
        "description": "Reach a seven-day learning streak.",
        "requirement": 7
    }
]

def check_badges(data):
    total = data["total_lessons_completed"]
    streak = data["best_streak"]

    for badge in BADGES:
        badge_id = badge["id"]

        if badge_id in data["unlocked_badges"]:
            continue

        requirement = badge["requirement"]

        if badge_id == "Seven_Day_Streak": 
            unlocked = streak >= requirement
        else:
            unlocked = total >= requirement

        if unlocked:
            data["unlocked_badges"].append(badge_id)

def record_lesson_completion(data, lesson_id, lesson_type="lecture"):
    if not lesson_id:
        return False

    if lesson_id in data["completed_ids"]:
        return False

    refresh_daily_data(data)
    update_streak(data)

    data["completed_ids"].append(lesson_id)
    data["total_lessons_completed"] += 1
    data["coins"] += 5
    data["daily_lessons"] += 1

    if lesson_type == "practical":
        data["daily_practicals"] += 1

    data.setdefault("reward_history", []).append({
        "type": "lesson",
        "lesson_id": lesson_id,
        "coins": 5,
        "date": str(date.today())
    })    

    check_badges(data)
    claim_completed_quests(data)
    save_game(data)

    return True

def get_quest_progress(data, quest):
    if quest["type"] == "lessons":
        return data["daily_lessons"]

    if quest["type"] == "practicals":
        return data["daily_practicals"]

    return 0

def is_quest_completed(data, quest):
    return (get_quest_progress(data, quest) >= quest["target"])

def claim_completed_quests(data):
    for quest in DAILY_QUESTS:
        quest_id = quest["id"]

        if quest_id in data["claimed_quests"]:
            continue

        if is_quest_completed(data, quest):
            data["coins"] += quest["reward"]
            data["claimed_quests"].append(quest_id)

            data.setdefault("reward_history", []).append({
                "type": "quest",
                "quest_id": quest_id,
                "coins": quest["reward"],
                "date": str(date.today())
            })

def get_coin_balance(data):
    return data.get("coins", 0)

def get_streak_data(data):
    return {"current": data["current_streak"], 
            "best": data["best_streak"]}

def get_unlocked_badges(data):
    return [badge for badge in BADGES
            if badge["id"] in data["unlocked_badges"]]

def get_daily_quests(data):
    refresh_daily_data(data)
    results = []

    for quest in DAILY_QUESTS:
        progress = get_quest_progress(data, quest)

        results.append({
            **quest, "progress": min(progress, quest["target"]),
            "completed": is_quest_completed(data, quest),
            "claimed": quest["id"] in data["claimed_quests"]
        })

    return results

def get_all_badges(data):
    result = []

    for badge in BADGES:
        result.append({**badge, 
                       "unlocked": badge["id"] in data["unlocked_badges"]})
    return result

from datetime import date, datetime, timedelta

def generate_daily_quests(game, quest_count=3):
    today = date.today().isoformat()

    if game.get("quest_date") == today:
        return game.get("daily_quests", [])

    quest_templates = [
        {
            "id": "Daily_Lesson",
            "title": "Dedicated Scholar",
            "description": "Complete one lesson.",
            "target": 1,
            "progress": 0,
            "reward": 10
        },
        {
            "id": "Daily_Review",
            "title": "Return to Knowledge",
            "description": "Review one previous lesson.",
            "target": 1,
            "progress": 0,
            "reward": 10
        },
        {
            "id": "Daily_Study",
            "title": "A Moment of Study",
            "description": "Complete three lessons.",
            "target": 3,
            "progress": 0,
            "reward": 20
        }
    ]

    game["quest_date"] = today
    game["daily_quests"] = quest_templates[:quest_count]

    return game["daily_quests"]

def update_daily_quest(game,quest_id, amount=1):
    quests = game.get("daily_quests", [])

    for quest in quests:
        if quest["id"] == quest_id:
            quest["progress"] = min(
                quest["progress"] + amount,
                quest["target"]
            )
            return quest
    return None

def get_completed_quests(game):
    return [is_quest_completed for quest in game.get("daily_quests", [])
            if quest["progress"] >= quest["target"]
            ]

def is_quest_completed(game, quest_id):
    return any(quest["id"] == quest_id and quest["progress"] >= quest["target"]
               for quest in game.get("daily_quests", []))

def claim_daily_quest(game, quest_id):
    if "claimed_quests" not in game:
        game["claimed_quests"] = []

    if quest_id in game["claimed_quests"]:
        return False

    if not is_quest_completed(game, quest_id):
        return False

    game["claimed_quests"].append(quest_id)
    quest = next(quest for quest in game ["daily_quests"]
                 if quest["id"] == quest_id)

    game.setdefault("reward_history", []).append({
        "quest_id": quest_id,
        "reward": quest["reward"],
        "date": date.today().isoformat()
        })

    return quest["reward"]

def update_login_streak(game):
    today = date.today()
    last_login = game.get("last_login")

    if last_login == today.isoformat():
        return game.get("login_streak", 0)

    if last_login:
        previous_date = date.fromisoformat(last_login)

        if previous_date == today - timedelta(days=1):
            game["login_streak"] = (game.get("login_streak", 0) + 1)
        else:
            game["login_streak"] = 1
    else:
        game["login_streak"] = 1

    game["last_login"] = today.isoformat()

    return game["login_streak"]

def get_streak_milestone(game):
    streak = game.get("login_streak", 0)
    milestones = [3, 7, 14, 30, 60, 100]

    achieved = [milestone for milestone in milestones
                if streak >= milestone]

    return max(achieved, default=0)

def unlock_game_achievement(game, achievement_id):
    achievements = game.setdefault("achievements", [])

    if achievement_id in achievements:
        return False

    achievements.append(achievement_id)
    return True

def get_game_statistics(game):
    completed = game.get("completed_lessons", [])
    quests = game.get("daily_quests", [])
    achievements = game.get("achievements", [])

    claimed = game.get("claimed_quests", [])

    return {
        "completed_lessons": len(completed),
        "total_daily_quests": len(quests),
        "completed_daily_quests": sum(
            1 for quest in quests
            if quest["progress"] >= quest["target"]
        ),
        "claimed_daily_quests": len(claimed),
        "achievements": len(achievements),
        "login_streak": game.get("login_streak", 0)
    }
