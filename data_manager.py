
import json
from pathlib import Path


def load_json(path, default=None):
    path = Path(path)

    if not path.exists():
        return default

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(
        path.suffix + ".tmp"
    )

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    temporary_path.replace(path)

    return True

CURRENT_DATA_VERSION = 1


def get_data_version(data):
    return data.get("data_version", 1)


def update_data_version(data):
    data["data_version"] = CURRENT_DATA_VERSION
    return data
