
import csv
import time
import requests
from pathlib import Path
from datetime import datetime, date

INPUT = Path("input/player_ids.csv")
OUTPUT = Path("extraction_output/player_bio.csv")

OUTPUT.parent.mkdir(exist_ok=True)

with INPUT.open(encoding="utf-8-sig", newline="") as file:
    players = list(csv.DictReader(file))

results = []

for player in players:
    player_id = player["fotmob_player_id"]
    player_name = player["player_name"]

    try:
        response = requests.get(
            "https://www.fotmob.com/api/data/playerData",
            params={"id": player_id},
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        # Extract date of birth
        birth = data.get("birthDate")

        if isinstance(birth, dict):
            birth = birth.get("utcTime")

        dob = None

        if birth:
            dob = datetime.fromisoformat(
                str(birth).replace("Z", "+00:00")
            ).date()

        # Extract nationality
        nationality = None

        for item in data.get("playerInformation", []):
            key = str(
                item.get("translationKey")
                or item.get("title")
                or ""
            ).lower()

            if "country" in key or "nationality" in key:
                value = item.get("value")

                if isinstance(value, dict):
                    value = value.get("fallback")

                nationality = value
                break

        # Calculate current age from DOB
        age = None

        if dob:
            today = date.today()
            age = (
                today.year - dob.year
                - ((today.month, today.day)
                   < (dob.month, dob.day))
            )

        results.append({
            "fotmob_player_id": player_id,
            "player_name": player_name,
            "nationality": nationality,
            "date_of_birth": dob,
            "age": age,
            "status": "OK"
        })

        print(f"✓ {player_name}")

    except Exception as error:
        print(f"✗ {player_name}: {error}")

        results.append({
            "fotmob_player_id": player_id,
            "player_name": player_name,
            "nationality": None,
            "date_of_birth": None,
            "age": None,
            "status": "FAILED"
        })

    time.sleep(1)

with OUTPUT.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "fotmob_player_id",
            "player_name",
            "nationality",
            "date_of_birth",
            "age",
            "status"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print(f"\nCompleted: {len(results)} players")
print(f"Saved to: {OUTPUT}")
