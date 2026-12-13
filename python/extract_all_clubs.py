
import argparse
import csv
import json
import math
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.fotmob.com"
SEASON = "2025/2026"
SEASON_ID = "2025-2026"
CONFIG = Path("verified_clubs.csv")
OUT = Path("extraction_output")
DELAY = 1.5

STATS = [
    "appearances", "starts", "minutes_played", "goals", "assists",
    "shots", "shots_on_target", "expected_goals", "expected_assists",
    "chances_created", "big_chances_created", "passes_attempted",
    "successful_passes", "dribbles_attempted", "successful_dribbles",
    "tackles", "interceptions", "clearances", "blocks", "recoveries",
    "duels_won", "duels_attempted", "yellow_cards", "red_cards",
    "clean_sheets", "saves"
]

METADATA = [
    "league", "league_id_external", "club_name", "fotmob_team_id",
    "fotmob_player_id", "player_name", "position_group",
    "season_id", "entry_id"
]

FIELDS = METADATA + STATS

POSITIONS = [
    "keepers", "defenders", "midfielders", "attackers"
]

TARGETS = {
    "keepers": 1,
    "defenders": 1,
    "midfielders": 2,
    "attackers": 1
}

CRITICAL = {
    "HISTORY_MISMATCH",
    "NEGATIVE_VALUE",
    "INVALID_COMPARISON",
    "AMBIGUOUS_CLUB_TOTALS"
}

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/html"
})

last_request = 0.0


# =====================================================
# REQUEST HANDLING
# =====================================================

def get_json(url, params=None, html=False):
    global last_request

    wait = DELAY - (time.monotonic() - last_request)

    if wait > 0:
        time.sleep(wait)

    for attempt in range(3):
        try:
            response = session.get(
                url,
                params=params,
                timeout=30
            )

            last_request = time.monotonic()

            if response.status_code in (
                429, 500, 502, 503, 504
            ) and attempt < 2:
                time.sleep(3 * (attempt + 1))
                continue

            response.raise_for_status()

            if html:
                soup = BeautifulSoup(
                    response.text,
                    "html.parser"
                )

                script = soup.find(
                    "script",
                    id="__NEXT_DATA__"
                )

                if not script or not script.string:
                    raise ValueError(
                        "Missing NEXT_DATA in player profile"
                    )

                return json.loads(
                    script.string
                )["props"]["pageProps"]["data"]

            return response.json()

        except requests.RequestException:
            if attempt == 2:
                raise

            time.sleep(3 * (attempt + 1))


# =====================================================
# LOAD VERIFIED CLUBS
# =====================================================

def load_clubs():

    with CONFIG.open(
        newline="",
        encoding="utf-8-sig"
    ) as file:
        rows = list(csv.DictReader(file))

    required = {
        "league",
        "league_id",
        "club",
        "fotmob_team_id"
    }

    if not rows or not required.issubset(rows[0]):
        raise ValueError(
            "verified_clubs.csv missing required columns"
        )

    identifiers = {
        (row["league"], row["club"])
        for row in rows
    }

    if len(identifiers) != len(rows):
        raise ValueError(
            "Duplicate clubs in verified_clubs.csv"
        )

    return rows


# =====================================================
# GET CURRENT CLUB SQUAD
# =====================================================

def get_squad(club):

    team_id = int(club["fotmob_team_id"])

    data = get_json(
        f"{BASE}/api/data/teams",
        {"id": team_id}
    )

    if str(data.get("details", {}).get("id")) != str(team_id):
        raise ValueError(
            f"Team ID mismatch for {club['club']}"
        )

    members = []

    for group in data.get(
        "squad", {}
    ).get("squad", []):

        position = group.get("title")

        if position not in POSITIONS:
            continue

        for member in group.get("members", []):

            if member.get("id") is not None:
                members.append({
                    "id": str(member["id"]),
                    "name": member.get("name", ""),
                    "position": position
                })

    unique = {
        member["id"]: member
        for member in members
    }

    return list(unique.values())


# =====================================================
# VERIFY HISTORICAL CLUB MEMBERSHIP
# =====================================================

def historical_entries(profile, league_id):

    senior = (
        profile.get("careerHistory", {})
        .get("careerItems", {})
        .get("senior", {})
    )

    result = []

    for item in senior.get("seasonEntries", []):

        if item.get("seasonName") != SEASON:
            continue

        for tournament in item.get(
            "tournamentStats", []
        ):

            if str(tournament.get("leagueId")) == str(
                league_id
            ):

                result.append({
                    "team_id": str(item.get("teamId")),
                    "team": item.get("team"),
                    "history": tournament
                })

    return result


# =====================================================
# IDENTIFY HISTORICAL STATISTICS ENTRY
# =====================================================

def get_entry_id(profile, league_id):

    ids = set()

    for season in profile.get("statSeasons", []):

        if season.get("seasonName") == SEASON:

            for tournament in season.get(
                "tournaments", []
            ):

                if (
                    str(tournament.get("tournamentId"))
                    == str(league_id)
                    and tournament.get("entryId") is not None
                ):
                    ids.add(str(tournament["entryId"]))

    if len(ids) != 1:
        raise ValueError(
            f"Expected one entryId, got {sorted(ids)}"
        )

    return ids.pop()


# =====================================================
# FLATTEN STATISTICS
# =====================================================

def flat_stats(data):

    if not isinstance(data, dict):
        raise ValueError(
            "FotMob returned no valid statistics data for this player"
        )

    values = {}

    for section in data.get(
        "statsSection", {}
    ).get("items", []):

        for item in section.get("items", []):

            key = item.get("localizedTitleId")

            if key:
                values[key] = item.get("statValue")

    for item in data.get(
        "topStatCard", {}
    ).get("items", []):

        key = item.get("localizedTitleId")

        if key:
            values[key] = item.get("statValue")

    return values


# =====================================================
# CLEAN NUMERIC VALUES
# =====================================================

def number(values, key):

    value = values.get(key)

    if value is None or isinstance(value, bool):
        return None

    if isinstance(value, str):
        value = value.replace(",", "").strip()

    try:
        result = float(value)

        if not math.isfinite(result):
            return None

        return (
            int(result)
            if result.is_integer()
            else result
        )

    except (TypeError, ValueError):
        return None


def estimate(success, percentage):

    if (
        success is None
        or percentage is None
        or not (0 < percentage <= 100)
    ):
        return None

    return max(
        success,
        round(success * 100 / percentage)
    )


# =====================================================
# TRANSFORM STATISTICS
# =====================================================

def transform(data):

    stats = flat_stats(data)

    successful_passes = number(
        stats, "successful_passes"
    )

    successful_dribbles = number(
        stats, "dribbles_succeeded"
    )

    duels_won = number(
        stats, "duel_won"
    )

    return {
        "appearances": number(
            stats, "matches_uppercase"
        ),
        "starts": number(
            stats, "player_started_matches"
        ),
        "minutes_played": number(
            stats, "minutes_played"
        ),
        "goals": number(stats, "goals"),
        "assists": number(stats, "assists"),
        "shots": number(stats, "shots"),
        "shots_on_target": number(
            stats, "ShotsOnTarget"
        ),
        "expected_goals": number(
            stats, "expected_goals"
        ),
        "expected_assists": number(
            stats, "expected_assists"
        ),
        "chances_created": number(
            stats, "chances_created"
        ),
        "big_chances_created": number(
            stats, "big_chance_created_team_title"
        ),
        "passes_attempted": estimate(
            successful_passes,
            number(stats, "successful_passes_accuracy")
        ),
        "successful_passes": successful_passes,
        "dribbles_attempted": estimate(
            successful_dribbles,
            number(stats, "won_contest_subtitle")
        ),
        "successful_dribbles": successful_dribbles,
        "tackles": number(
            stats, "matchstats.headers.tackles"
        ),
        "interceptions": number(
            stats, "interceptions"
        ),
        "clearances": number(
            stats, "clearances"
        ),
        "blocks": number(
            stats, "blocked_shots"
        ),
        "recoveries": number(
            stats, "recoveries"
        ),
        "duels_won": duels_won,
        "duels_attempted": estimate(
            duels_won,
            number(stats, "duel_won_percent")
        ),
        "yellow_cards": number(
            stats, "yellow_cards"
        ),
        "red_cards": number(
            stats, "red_cards"
        ),
        "clean_sheets": number(
            stats, "clean_sheet_team_title"
        ),
        "saves": number(stats, "saves")
    }


# =====================================================
# DATA VALIDATION
# =====================================================

def validate(stats, history):

    issues = []

    for column in STATS:

        value = stats[column]

        if value is None:
            issues.append((
                column,
                "MISSING",
                "Statistic not supplied by this response"
            ))

        elif value < 0:
            issues.append((
                column,
                "NEGATIVE_VALUE",
                str(value)
            ))

    comparisons = [
        ("starts", "appearances"),
        ("shots_on_target", "shots"),
        ("successful_passes", "passes_attempted"),
        ("successful_dribbles", "dribbles_attempted"),
        ("duels_won", "duels_attempted")
    ]

    for smaller, larger in comparisons:

        a = stats[smaller]
        b = stats[larger]

        if a is not None and b is not None and a > b:
            issues.append((
                smaller,
                "INVALID_COMPARISON",
                f"{a} > {larger} {b}"
            ))

    for column in [
        "appearances", "goals", "assists"
    ]:

        expected = history.get(column)

        if expected in (None, ""):
            continue

        try:
            expected = int(expected)

        except (TypeError, ValueError):
            issues.append((
                column,
                "HISTORY_MISMATCH",
                f"Unparseable historical value: {expected}"
            ))
            continue

        actual = stats[column]

        if actual is None and expected == 0:
            issues.append((
                column,
                "MISSING_CONFIRMED_ZERO",
                "History says 0; stats response omitted field"
            ))

        elif actual != expected:
            issues.append((
                column,
                "HISTORY_MISMATCH",
                f"History {expected}, stats {actual}"
            ))

    estimated_columns = [
        "passes_attempted",
        "dribbles_attempted",
        "duels_attempted"
    ]

    for column in estimated_columns:

        if stats[column] is not None:
            issues.append((
                column,
                "ESTIMATED",
                "Calculated from rounded success percentage"
            ))

    return issues


# =====================================================
# CSV EXPORT
# =====================================================

def write_csv(path, fields, rows):

    with path.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(rows)


# =====================================================
# MAIN EXTRACTION PIPELINE
# =====================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--test",
        action="store_true",
        help="Process only Barcelona and Arsenal"
    )

    parser.add_argument(
        "--retry",
        action="store_true",
        help="Retry clubs with saved output"
    )

    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)

    clubs = load_clubs()

    if args.test:

        clubs = [
            club
            for club in clubs
            if club["club"] in ("Barcelona", "Arsenal")
        ]

        if len(clubs) != 2:
            raise ValueError(
                "Test requires Barcelona and Arsenal"
            )

    all_rows = []
    quality = []
    errors = []
    coverage = []

    for index, club in enumerate(clubs, 1):

        club_id = str(club["fotmob_team_id"])

        prefix = (
            f"{club['league_id']}_{club_id}"
        )

        cache = OUT / f"{prefix}_records.json"

        print(
            f"[{index}/{len(clubs)}] "
            f"{club['league']}: {club['club']}",
            flush=True
        )

        # Reuse successful previous work
        if cache.exists() and not args.retry:

            saved = json.loads(
                cache.read_text(encoding="utf-8")
            )

            print(
                "  Reusing saved club results:",
                len(saved["records"]),
                "players"
            )

        else:

            saved = {
                "records": [],
                "quality": [],
                "errors": [],
                "candidate_count": 0
            }

            try:

                candidates = get_squad(club)

                saved["candidate_count"] = len(
                    candidates
                )

                print(
                    "  Current squad candidates:",
                    len(candidates),
                    flush=True
                )

                pools = {
                    position: []
                    for position in POSITIONS
                }

                # Verify historical membership
                for candidate in candidates:

                    try:

                        profile = get_json(
                            f"{BASE}/players/{candidate['id']}",
                            html=True
                        )

                        entries = historical_entries(
                            profile,
                            club["league_id"]
                        )

                        own = [
                            entry
                            for entry in entries
                            if entry["team_id"] == club_id
                        ]

                        other = [
                            entry
                            for entry in entries
                            if entry["team_id"] != club_id
                        ]

                        if not own:
                            continue

                        if other:

                            saved["quality"].append({
                                "club": club["club"],
                                "player_name": candidate["name"],
                                "player_id": candidate["id"],
                                "column": "club_id",
                                "issue_type": "AMBIGUOUS_CLUB_TOTALS",
                                "details": (
                                    "Played for multiple clubs "
                                    "in this league-season; skipped"
                                )
                            })

                            continue

                        entry_id = get_entry_id(
                            profile,
                            club["league_id"]
                        )

                        pools[
                            candidate["position"]
                        ].append((
                            candidate,
                            entry_id,
                            own[0]["history"]
                        ))

                    except (
                        requests.RequestException,
                        ValueError,
                        KeyError,
                        TypeError,
                        json.JSONDecodeError
                    ) as error:

                        saved["errors"].append({
                            "club": club["club"],
                            "player_id": candidate["id"],
                            "player_name": candidate["name"],
                            "stage": "profile",
                            "error": str(error)
                        })

                # Select a balanced five-player sample
                selected = []

                for position in POSITIONS:

                    selected.extend(
                        pools[position][
                            :TARGETS[position]
                        ]
                    )

                # Fill shortages using other positions
                used = {
                    item[0]["id"]
                    for item in selected
                }

                for position in POSITIONS:

                    for candidate_info in pools[position]:

                        if len(selected) >= 5:
                            break

                        player_id = candidate_info[0]["id"]

                        if player_id not in used:

                            selected.append(candidate_info)
                            used.add(player_id)

                # Extract selected players
                for candidate, entry_id, history in selected:

                    try:

                        raw = get_json(
                            f"{BASE}/api/data/playerStats",
                            {
                                "playerId": candidate["id"],
                                "seasonId": entry_id,
                                "isFirstSeason": "false"
                            }
                        )

                        stats = transform(raw)

                        notes = validate(
                            stats,
                            history
                        )

                        for column, issue_type, details in notes:

                            saved["quality"].append({
                                "club": club["club"],
                                "player_name": candidate["name"],
                                "player_id": candidate["id"],
                                "column": column,
                                "issue_type": issue_type,
                                "details": details
                            })

                        critical = [
                            issue
                            for issue in notes
                            if issue[1] in CRITICAL
                        ]

                        if critical:
                            raise ValueError(
                                "Critical validation: "
                                + repr(critical)
                            )

                        row = {
                            "league": club["league"],
                            "league_id_external": club["league_id"],
                            "club_name": club["club"],
                            "fotmob_team_id": club_id,
                            "fotmob_player_id": candidate["id"],
                            "player_name": candidate["name"],
                            "position_group": candidate["position"],
                            "season_id": SEASON_ID,
                            "entry_id": entry_id,
                            **stats
                        }

                        saved["records"].append(row)

                        print(
                            f"    OK {candidate['name']} "
                            f"({candidate['position']})",
                            flush=True
                        )

                    except (
                        requests.RequestException,
                        ValueError,
                        KeyError,
                        TypeError,
                        json.JSONDecodeError
                    ) as error:

                        saved["errors"].append({
                            "club": club["club"],
                            "player_id": candidate["id"],
                            "player_name": candidate["name"],
                            "stage": "stats",
                            "error": str(error)
                        })

                # Save completed club results
                cache.write_text(
                    json.dumps(
                        saved,
                        indent=2,
                        ensure_ascii=False
                    ),
                    encoding="utf-8"
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError,
                TypeError,
                json.JSONDecodeError
            ) as error:

                saved["errors"].append({
                    "club": club["club"],
                    "player_id": "",
                    "player_name": "",
                    "stage": "team",
                    "error": str(error)
                })

                print(
                    "  TEAM ERROR:",
                    error,
                    flush=True
                )

        all_rows.extend(saved["records"])
        quality.extend(saved["quality"])
        errors.extend(saved["errors"])

        count = len(saved["records"])

        coverage.append({
            "league": club["league"],
            "club": club["club"],
            "team_id": club_id,
            "players": count,
            "target": 5,
            "status": (
                "PASS"
                if count == 5
                else "REVIEW"
            )
        })

        print(
            f"  Result: {count}/5",
            flush=True
        )

        # Save combined results after every club
        write_csv(
            OUT / (
                "test_players.csv"
                if args.test
                else "all_players.csv"
            ),
            FIELDS,
            all_rows
        )

        write_csv(
            OUT / (
                "test_quality.csv"
                if args.test
                else "data_quality.csv"
            ),
            [
                "club",
                "player_name",
                "player_id",
                "column",
                "issue_type",
                "details"
            ],
            quality
        )

        write_csv(
            OUT / (
                "test_errors.csv"
                if args.test
                else "errors.csv"
            ),
            [
                "club",
                "player_id",
                "player_name",
                "stage",
                "error"
            ],
            errors
        )

        write_csv(
            OUT / (
                "test_coverage.csv"
                if args.test
                else "coverage.csv"
            ),
            [
                "league",
                "club",
                "team_id",
                "players",
                "target",
                "status"
            ],
            coverage
        )

    print(
        f"\nFINISHED: {len(all_rows)} records "
        f"across {len(coverage)} clubs; "
        f"{sum(row['status'] == 'PASS' for row in coverage)} "
        f"clubs reached 5/5; "
        f"{len(errors)} errors."
    )

    print(
        "Files saved in:",
        OUT.resolve()
    )

    print(
        "NOTE: Historical club membership was checked, "
        "but player discovery is limited to current squads."
    )


if __name__ == "__main__":
    main()
