
def validate_progress_data(data):
    required_fields = {
        "level": int,
        "exp": int,
        "mission_index": int
    }

    if not isinstance(data, dict):
        return False

    for field, expected_type in required_fields.items():
        if field not in data:
            return False

        if not isinstance(data[field], expected_type):
            return False

    if data["level"] < 1 or data["exp"] < 0:
        return False

    return True


def validate_game_data(data):
    if not isinstance(data, dict):
        return False

    list_fields = [
        "completed_lessons",
        "achievements",
        "reward_history"
    ]

    for field in list_fields:
        if field in data and not isinstance(data[field], list):
            return False

    return True
