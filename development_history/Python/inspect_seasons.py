
import json

with open("player_test.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Handle either the complete Next.js response
# or the extracted player data.
player = data.get("props", {}).get("pageProps", {}).get("data", data)

print("=== PLAYER INFORMATION ===")
print("Name:", player.get("name"))
print("Current team:", player.get("primaryTeam"))

print("\n=== AVAILABLE SEASONS ===")

for season in player.get("statSeasons", []):
    print(json.dumps(season, indent=2, ensure_ascii=False))
