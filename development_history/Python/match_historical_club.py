
import json

with open("player_test.json", "r", encoding="utf-8") as file:
    data = json.load(file)

player = data.get("props", {}).get("pageProps", {}).get("data", data)

target_season = "2025/2026"
target_league_id = 87  # La Liga

career = player["careerHistory"]["careerItems"]["senior"]
matches = []

for entry in career.get("seasonEntries", []):
    if entry.get("seasonName") != target_season:
        continue

    for tournament in entry.get("tournamentStats", []):
        if tournament.get("leagueId") == target_league_id:
            matches.append({
                "player": player["name"],
                "season": target_season,
                "club": entry["team"],
                "fotmob_club_id": entry["teamId"],
                "league": tournament["leagueName"],
                "appearances": tournament.get("appearances"),
                "goals": tournament.get("goals"),
                "assists": tournament.get("assists")
            })

print("=== HISTORICAL CLUB MATCHES ===")

for match in matches:
    for key, value in match.items():
        print(f"{key}: {value}")
    print()

if not matches:
    print("No matching historical club found.")

elif len(matches) > 1:
    print("WARNING: Multiple matches found. Manual review required.")

else:
    print("Historical club identified successfully!")
