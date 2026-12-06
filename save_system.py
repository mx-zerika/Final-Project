import json
from pathlib import Path

#Keeping the progress.json in the project
SAVE_FILE = Path(__file__).resolve().parent.parent / "progress.json"

def load_progress(app):
    if not SAVE_FILE.exists():
        return
    
    try:
         with open(SAVE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
         if not isinstance(data, dict):
             raise ValueError("Invalid save structure")

         exp = data.get("exp", 0)
         level = data.get("level", 1)
         mission_index = data.get("mission_index", 0)

         if type(exp) is not int or exp < 0:
             raise ValueError("Invalid level value")

         if type(level) is not int or level < 1:
             raise ValueError("Invalid level value")

         if type(mission_index) is not int or mission_index < 0:
             raise ValueError("Invalid lesson progress")
         
         #Apply after validation only
         app.exp = exp
         app.level = level
         app.mission_index = mission_index

    except (json.JSONDecodeError, TypeError, ValueError, OSError):
        print("Save file is invalid. Starting fresh.")

def save_progress(app):
    data = {
        "exp": app.exp,
        "level": app.level,
        "mission_index": app.mission_index
    }

    with open(SAVE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

