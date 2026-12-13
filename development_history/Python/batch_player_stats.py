
import csv
import json
import time
import requests
from bs4 import BeautifulSoup

# =====================================================
# CONFIGURATION
# =====================================================

INPUT_FILE = "barcelona_2025_2026_verified.csv"
SQUAD_FILE = "barcelona_player_ids.csv"

OUTPUT_FILE = "barcelona_2025_2026_stats_test.csv"
ERROR_FILE = "barcelona_stats_errors.csv"

TARGET_SEASON = "2025/2026"
TARGET_LEAGUE_ID = 87
TARGET_TEAM_ID = 8634

POSITION_TARGETS = {
    "keepers": 1,
    "defenders": 1,
    "midfielders": 1,
    "attackers": 2
}

REQUEST_DELAY = 2

session = requests.Session()
session.headers.update({
    "User-Agent": "FootballResearchProject/1.0",
    "Accept": "application/json, text/html"
})

# =====================================================
# STATISTICS COLUMNS
# =====================================================

STAT_COLUMNS = [
    "appearances",
    "starts",
    "minutes_played",
    "goals",
    "assists",
    "shots",
    "shots_on_target",
    "expected_goals",
    "expected_assists",
    "chances_created",
    "big_chances_created",
    "passes_attempted",
    "successful_passes",
    "dribbles_attempted",
    "successful_dribbles",
    "tackles",
    "interceptions",
    "clearances",
    "blocks",
    "recoveries",
    "duels_won",
    "duels_attempted",
    "yellow_cards",
    "red_cards",
    "clean_sheets",
    "saves"
]

# =====================================================
# STEP 1: SELECT BALANCED PLAYERS
# =====================================================

def select_players():

    with open(INPUT_FILE, newline="", encoding="utf-8-sig") as file:
        verified_players = list(csv.DictReader(file))

    with open(SQUAD_FILE, newline="", encoding="utf-8-sig") as file:
        squad_players = list(csv.DictReader(file))

    positions = {
        player["fotmob_player_id"]: player["position_group"]
        for player in squad_players
    }

    for player in verified_players:
        player["position_group"] = positions.get(
            player["fotmob_player_id"]
        )

    candidates = []

    for position, count in POSITION_TARGETS.items():

        eligible = [
            player
            for player in verified_players
            if player["position_group"] == position
        ]

        selected = eligible[:count]
        candidates.extend(selected)

        if len(selected) < count:
            print(
                f"WARNING: Only {len(selected)} verified "
                f"{position} available; requested {count}."
            )

    print("\n=== SELECTED PLAYERS ===")

    for player in candidates:
        print(
            player["player_name"],
            "-",
            player["position_group"]
        )

    print("\nTotal selected:", len(candidates))

    return candidates


# =====================================================
# STEP 2: FETCH PLAYER PROFILE
# =====================================================

def fetch_profile(player_id):

    url = f"https://www.fotmob.com/players/{player_id}"

    response = session.get(url, timeout=25)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")

    if script is None or not script.string:
        raise ValueError("Player profile JSON unavailable")

    data = json.loads(script.string)

    return data["props"]["pageProps"]["data"]


# =====================================================
# STEP 3: FIND HISTORICAL SEASON ENTRY
# =====================================================

def find_entry_id(player):

    matching_entries = []

    for season in player.get("statSeasons", []):

        if season.get("seasonName") != TARGET_SEASON:
            continue

        for tournament in season.get("tournaments", []):

            if str(tournament.get("tournamentId")) == str(
                TARGET_LEAGUE_ID
            ):
                entry_id = tournament.get("entryId")

                if entry_id is not None:
                    matching_entries.append(entry_id)

    unique_entries = list(dict.fromkeys(matching_entries))

    if len(unique_entries) != 1:
        raise ValueError(
            f"Expected one season entryId, "
            f"found {len(unique_entries)}"
        )

    return unique_entries[0]


# =====================================================
# STEP 4: VERIFY HISTORICAL CLUB
# =====================================================

def historical_club_matches(player):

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

            if str(tournament.get("leagueId")) == str(
                TARGET_LEAGUE_ID
            ):
                matches.append(tournament)

    return matches


# =====================================================
# STEP 5: FETCH HISTORICAL STATISTICS
# =====================================================

def fetch_stats(player_id, entry_id):

    url = "https://www.fotmob.com/api/data/playerStats"

    response = session.get(
        url,
        params={
            "playerId": player_id,
            "seasonId": entry_id,
            "isFirstSeason": "false"
        },
        timeout=25
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# STEP 6: FLATTEN STATISTICS
# =====================================================

def flatten_stats(data):

    result = {}

    sections = data.get("statsSection", {}).get("items", [])

    for section in sections:

        for item in section.get("items", []):

            key = item.get("localizedTitleId")

            if key:
                result[key] = item.get("statValue")

    top_stats = data.get("topStatCard", {}).get("items", [])

    for item in top_stats:

        key = item.get("localizedTitleId")

        if key:
            result[key] = item.get("statValue")

    return result


# =====================================================
# STEP 7: CLEAN NUMERIC VALUES
# =====================================================

def number(stats, key):

    value = stats.get(key)

    if value is None or value == "":
        return None

    try:
        result = float(str(value).replace(",", ""))
        return int(result) if result.is_integer() else result

    except (TypeError, ValueError):
        return None


def estimate_attempts(successful, percentage):

    if successful is None or percentage is None:
        return None

    if percentage <= 0:
        return None

    return round(successful / (percentage / 100))


# =====================================================
# STEP 8: TRANSFORM STATISTICS
# =====================================================

def transform(data):

    stats = flatten_stats(data)

    successful_passes = number(
        stats, "successful_passes"
    )

    pass_percentage = number(
        stats, "successful_passes_accuracy"
    )

    successful_dribbles = number(
        stats, "dribbles_succeeded"
    )

    dribble_percentage = number(
        stats, "won_contest_subtitle"
    )

    duels_won = number(
        stats, "duel_won"
    )

    duel_percentage = number(
        stats, "duel_won_percent"
    )

    return {
        "appearances": number(stats, "matches_uppercase"),
        "starts": number(stats, "player_started_matches"),
        "minutes_played": number(stats, "minutes_played"),
        "goals": number(stats, "goals"),
        "assists": number(stats, "assists"),
        "shots": number(stats, "shots"),
        "shots_on_target": number(stats, "ShotsOnTarget"),
        "expected_goals": number(stats, "expected_goals"),
        "expected_assists": number(stats, "expected_assists"),
        "chances_created": number(stats, "chances_created"),
        "big_chances_created": number(
            stats, "big_chance_created_team_title"
        ),
        "passes_attempted": estimate_attempts(
            successful_passes, pass_percentage
        ),
        "successful_passes": successful_passes,
        "dribbles_attempted": estimate_attempts(
            successful_dribbles, dribble_percentage
        ),
        "successful_dribbles": successful_dribbles,
        "tackles": number(
            stats, "matchstats.headers.tackles"
        ),
        "interceptions": number(stats, "interceptions"),
        "clearances": number(stats, "clearances"),
        "blocks": number(stats, "blocked_shots"),
        "recoveries": number(stats, "recoveries"),
        "duels_won": duels_won,
        "duels_attempted": estimate_attempts(
            duels_won, duel_percentage
        ),
        "yellow_cards": number(stats, "yellow_cards"),
        "red_cards": number(stats, "red_cards"),
        "clean_sheets": number(
            stats, "clean_sheet_team_title"
        ),
        "saves": number(stats, "saves")
    }


# =====================================================
# STEP 9: VALIDATE STATISTICS
# GOALKEEPER FIX INCLUDED
# =====================================================

def validate_stats(transformed, history):

    for column in (
        "appearances",
        "goals",
        "assists"
    ):

        expected = history.get(column)
        actual = transformed[column]

        if expected in (None, ""):
            continue

        expected = int(expected)

        if actual is None:

            # FotMob may omit zero-valued statistics
            # for certain positions, including goalkeepers.
            # Keep the exported value missing rather than
            # assuming that missing always means zero.

            if expected == 0:
                print(
                    f"  INFO: {column} absent from "
                    "stats response; history reports 0."
                )
                continue

            raise ValueError(
                f"{column} missing from statistics response "
                f"(history reports {expected})"
            )

        if expected != actual:
            raise ValueError(
                f"{column} mismatch: "
                f"history={expected}, "
                f"stats={actual}"
            )


# =====================================================
# STEP 10: RUN BATCH EXTRACTION
# =====================================================

def main():

    candidates = select_players()

    results = []
    errors = []

    for index, candidate in enumerate(candidates, start=1):

        player_id = candidate["fotmob_player_id"]
        player_name = candidate["player_name"]
        position = candidate["position_group"]

        print(
            f"\n[{index}/{len(candidates)}] "
            f"Processing {player_name} ({position})...",
            flush=True
        )

        try:

            player = fetch_profile(player_id)

            matches = historical_club_matches(player)

            if len(matches) != 1:
                raise ValueError(
                    "Historical club verification failed: "
                    f"{len(matches)} matches"
                )

            entry_id = find_entry_id(player)

            time.sleep(REQUEST_DELAY)

            raw_stats = fetch_stats(player_id, entry_id)

            transformed = transform(raw_stats)

            validate_stats(
                transformed,
                matches[0]
            )

            row = {
                "fotmob_player_id": player_id,
                "player_name": player_name,
                "position_group": position,
                "fotmob_team_id": TARGET_TEAM_ID,
                "team_name": candidate["team_name"],
                "season_id": "2025-2026",
                "league_id_external": TARGET_LEAGUE_ID,
                "entry_id": entry_id
            }

            row.update(transformed)

            results.append(row)

            print("  SUCCESS")

        except (
            requests.RequestException,
            ValueError,
            KeyError,
            TypeError,
            json.JSONDecodeError
        ) as error:

            errors.append({
                "player_id": player_id,
                "player_name": player_name,
                "position_group": position,
                "error": str(error)
            })

            print("  ERROR:", error)

        if index < len(candidates):
            time.sleep(REQUEST_DELAY)

    # =================================================
    # EXPORT RESULTS
    # =================================================

    columns = [
        "fotmob_player_id",
        "player_name",
        "position_group",
        "fotmob_team_id",
        "team_name",
        "season_id",
        "league_id_external",
        "entry_id"
    ] + STAT_COLUMNS

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(results)

    with open(
        ERROR_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "player_id",
                "player_name",
                "position_group",
                "error"
            ]
        )

        writer.writeheader()
        writer.writerows(errors)

    # =================================================
    # FINAL SUMMARY
    # =================================================

    print("\n=== BATCH EXTRACTION SUMMARY ===")
    print("Players attempted:", len(candidates))
    print("Successfully extracted:", len(results))
    print("Errors:", len(errors))
    print("Saved:", OUTPUT_FILE)
    print("Saved:", ERROR_FILE)


if __name__ == "__main__":
    main()
