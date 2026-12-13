
import json

with open("player_test.json", "r", encoding="utf-8") as file:
    raw = json.load(file)

data = raw["props"]["pageProps"]["data"]

print("=== PLAYER IDENTIFICATION ===")
print("Name:", data.get("name"))
print("ID:", data.get("id"))
print("Current team:", data.get("primaryTeam", {}).get("teamName"))

print("\n=== PLAYER INFORMATION ===")
print(json.dumps(data.get("playerInformation"), indent=2)[:3000])

print("\n=== 2025/2026 COMPETITIONS ===")

for season in data.get("statSeasons", []):
    if season.get("seasonName") == "2025/2026":
        for competition in season.get("tournaments", []):
            print(
                "Competition:", competition.get("name"),
                "| ID:", competition.get("tournamentId"),
                "| Entry:", competition.get("entryId"),
                "| Deep stats:", competition.get("hasDeepStats")
            )

print("\n=== FIRST SEASON STATS KEYS ===")
print(list((data.get("firstSeasonStats") or {}).keys()))
