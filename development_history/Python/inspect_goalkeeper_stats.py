
import json
import requests
from bs4 import BeautifulSoup

PLAYER_ID = 1167220
TARGET_SEASON = "2025/2026"
TARGET_LEAGUE_ID = 87

session = requests.Session()
session.headers.update({
    "User-Agent": "FootballResearchProject/1.0",
    "Accept": "application/json, text/html"
})

# STEP 1: Retrieve Joan Garcia's player profile

profile_url = f"https://www.fotmob.com/players/{PLAYER_ID}"

response = session.get(profile_url, timeout=25)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
script = soup.find("script", id="__NEXT_DATA__")

if script is None or not script.string:
    raise ValueError("Player profile JSON unavailable")

profile = json.loads(script.string)["props"]["pageProps"]["data"]

# STEP 2: Find the correct historical season entry

entry_ids = []

for season in profile.get("statSeasons", []):
    if season.get("seasonName") != TARGET_SEASON:
        continue

    for tournament in season.get("tournaments", []):
        if str(tournament.get("tournamentId")) == str(TARGET_LEAGUE_ID):
            entry_id = tournament.get("entryId")
            if entry_id is not None:
                entry_ids.append(entry_id)

entry_ids = list(dict.fromkeys(entry_ids))

if len(entry_ids) != 1:
    raise ValueError(
        f"Expected one season entry, found {len(entry_ids)}"
    )

entry_id = entry_ids[0]

# STEP 3: Retrieve historical statistics

stats_url = "https://www.fotmob.com/api/data/playerStats"

response = session.get(
    stats_url,
    params={
        "playerId": PLAYER_ID,
        "seasonId": entry_id,
        "isFirstSeason": "false"
    },
    timeout=25
)

response.raise_for_status()
data = response.json()

# Save original response for future debugging

with open(
    "joan_garcia_raw_stats.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(data, file, indent=2, ensure_ascii=False)

# STEP 4: Inspect top statistics

print("\n=== TOP STAT CARD ===")

for item in data.get("topStatCard", {}).get("items", []):
    print(
        item.get("localizedTitleId"),
        "=",
        item.get("statValue")
    )

# STEP 5: Inspect position-specific statistics

print("\n=== STATISTICS SECTIONS ===")

for section in data.get("statsSection", {}).get("items", []):

    print("\nSECTION:", section.get("title"))

    for item in section.get("items", []):
        print(
            item.get("localizedTitleId"),
            "=",
            item.get("statValue")
        )

# STEP 6: Search entire response for minutes-related keys

print("\n=== MINUTES-RELATED FIELDS ===")

def search_minutes(value, path="root"):

    if isinstance(value, dict):

        for key, child in value.items():

            current_path = f"{path}.{key}"

            if "minute" in str(key).lower():
                print(current_path, "=", child)

            search_minutes(child, current_path)

    elif isinstance(value, list):

        for index, child in enumerate(value):
            search_minutes(child, f"{path}[{index}]")


search_minutes(data)

print("\nSaved: joan_garcia_raw_stats.json")
