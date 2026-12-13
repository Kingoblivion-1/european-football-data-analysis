
import json

with open("barcelona_team_data.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print("=== AVAILABLE SEASONS ===")
print(json.dumps(
    data.get("allAvailableSeasons"),
    indent=2,
    ensure_ascii=False
))

print("\n=== SQUAD DATA STRUCTURE ===")

squad = data.get("squad", {})

if isinstance(squad, dict):
    print("Squad keys:", list(squad.keys()))
else:
    print("Squad type:", type(squad).__name__)

print("\n=== TEAM DETAILS ===")

details = data.get("details", {})

if isinstance(details, dict):
    for key, value in details.items():
        if key.lower() in ["id", "name", "teamid", "teamname"]:
            print(f"{key}: {value}")
