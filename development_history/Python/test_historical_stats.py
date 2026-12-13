
import requests
import json

url = "https://www.fotmob.com/api/data/playerStats"

params = {
    "playerId": 696365,
    "seasonId": "1-0",
    "isFirstSeason": "false"
}

response = requests.get(
    url,
    params=params,
    headers={
        "User-Agent": "FootballResearchProject/1.0",
        "Accept": "application/json"
    },
    timeout=30
)

print("HTTP status:", response.status_code)
response.raise_for_status()

data = response.json()

with open("rashford_2025_2026.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=2, ensure_ascii=False)

print("Historical statistics saved successfully!")
print("Available sections:", list(data.keys()))

print("\n=== STATISTICS ===")

stats_section = data.get("statsSection", {})

for group in stats_section.get("items", []):
    print("\nCATEGORY:", group.get("title"))

    for stat in group.get("items", []):
        print(
            stat.get("title"),
            ":",
            stat.get("statValue")
        )
