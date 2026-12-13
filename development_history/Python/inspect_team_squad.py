
import requests
import json

TEAM_ID = 8634  # Barcelona

url = "https://www.fotmob.com/api/data/teams"

params = {
    "id": TEAM_ID
}

headers = {
    "User-Agent": "FootballResearchProject/1.0",
    "Accept": "application/json"
}

print("Connecting to FotMob...")

try:
    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=20
    )

    print("HTTP status:", response.status_code)
    response.raise_for_status()

    data = response.json()

    print("\n=== AVAILABLE DATA SECTIONS ===")
    for key in data.keys():
        print(key)

    print("\n=== POSSIBLE SQUAD SECTIONS ===")
    for key, value in data.items():
        if any(word in key.lower() for word in ["squad", "player", "team"]):
            print(f"\nSECTION: {key}")
            print(json.dumps(value, indent=2, ensure_ascii=False)[:3000])

    with open(
        "barcelona_team_data.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print("\nSaved: barcelona_team_data.json")

except requests.RequestException as error:
    print("Request failed:", error)

except ValueError as error:
    print("JSON parsing failed:", error)
