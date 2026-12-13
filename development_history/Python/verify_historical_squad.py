
import csv
import json
import time
import requests
from bs4 import BeautifulSoup

TARGET_SEASON = "2025/2026"
TARGET_LEAGUE_ID = 87
TARGET_TEAM_ID = 8634

INPUT_FILE = "barcelona_player_ids.csv"
OUTPUT_FILE = "barcelona_2025_2026_verified.csv"
REVIEW_FILE = "barcelona_2025_2026_review.csv"

headers = {
    "User-Agent": "FootballResearchProject/1.0",
    "Accept": "text/html"
}

session = requests.Session()
session.headers.update(headers)


def fetch_player_profile(player_id):
    url = f"https://www.fotmob.com/players/{player_id}"

    response = session.get(url, timeout=25)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")

    if script is None or not script.string:
        raise ValueError("Player profile JSON not found")

    data = json.loads(script.string)

    return data["props"]["pageProps"]["data"]


def find_historical_matches(player):
    senior = (
        player.get("careerHistory", {})
        .get("careerItems", {})
        .get("senior", {})
    )

    matches = []

    for entry in senior.get("seasonEntries", []):
        if entry.get("seasonName") != TARGET_SEASON:
            continue

        if str(entry.get("teamId")) != str(TARGET_TEAM_ID):
            continue

        for tournament in entry.get("tournamentStats", []):
            if str(tournament.get("leagueId")) == str(TARGET_LEAGUE_ID):
                matches.append({
                    "fotmob_player_id": player.get("id"),
                    "player_name": player.get("name"),
                    "fotmob_team_id": entry.get("teamId"),
                    "team_name": entry.get("team"),
                    "season": TARGET_SEASON,
                    "league": tournament.get("leagueName"),
                    "appearances": tournament.get("appearances"),
                    "goals": tournament.get("goals"),
                    "assists": tournament.get("assists")
                })

    return matches


with open(INPUT_FILE, newline="", encoding="utf-8-sig") as file:
    candidates = list(csv.DictReader(file))

verified = []
review = []

for index, candidate in enumerate(candidates, start=1):
    player_id = candidate["fotmob_player_id"]
    player_name = candidate["player_name"]

    print(
        f"[{index}/{len(candidates)}] Checking {player_name}...",
        flush=True
    )

    try:
        player = fetch_player_profile(player_id)
        matches = find_historical_matches(player)

        if len(matches) == 1:
            verified.append(matches[0])
            print("  VERIFIED")

        elif len(matches) == 0:
            review.append({
                "player_id": player_id,
                "player_name": player_name,
                "reason": "No matching 2025/26 Barcelona La Liga entry"
            })
            print("  NOT VERIFIED")

        else:
            review.append({
                "player_id": player_id,
                "player_name": player_name,
                "reason": "Multiple matching historical entries"
            })
            print("  REVIEW REQUIRED")

    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        review.append({
            "player_id": player_id,
            "player_name": player_name,
            "reason": str(error)
        })
        print("  ERROR:", error)

    # Keep requests paced rather than sending them all at once.
    if index < len(candidates):
        time.sleep(2)


verified_columns = [
    "fotmob_player_id",
    "player_name",
    "fotmob_team_id",
    "team_name",
    "season",
    "league",
    "appearances",
    "goals",
    "assists"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=verified_columns)
    writer.writeheader()
    writer.writerows(verified)

with open(REVIEW_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["player_id", "player_name", "reason"]
    )
    writer.writeheader()
    writer.writerows(review)

print("\n=== HISTORICAL SQUAD VERIFICATION ===")
print("Candidates checked:", len(candidates))
print("Verified players:", len(verified))
print("Players requiring review:", len(review))
print("Saved:", OUTPUT_FILE)
print("Saved:", REVIEW_FILE)
