
import csv
import time
import requests
from difflib import SequenceMatcher

LEAGUES = {
    "Premier League": 47,
    "La Liga": 87,
    "Bundesliga": 54,
    "Serie A": 55,
    "Ligue 1": 53
}

CLUBS = {
    "Premier League": [
        "Arsenal", "Liverpool", "Manchester City",
        "Chelsea", "Manchester United"
    ],
    "La Liga": [
        "Barcelona", "Real Madrid", "Atletico Madrid",
        "Athletic Club", "Villarreal"
    ],
    "Bundesliga": [
        "Bayern Munich", "Borussia Dortmund",
        "Bayer Leverkusen", "RB Leipzig",
        "Eintracht Frankfurt"
    ],
    "Serie A": [
        "Inter Milan", "AC Milan", "Juventus",
        "Napoli", "Roma"
    ],
    "Ligue 1": [
        "PSG", "Marseille", "Monaco",
        "Lille", "Lyon"
    ]
}

ALIASES = {
    "Atletico Madrid": ["Atlético Madrid", "Atletico Madrid"],
    "Athletic Club": ["Athletic Club", "Athletic Bilbao"],
    "Bayern Munich": ["Bayern München", "Bayern Munich"],
    "Bayer Leverkusen": ["Bayer Leverkusen"],
    "Inter Milan": ["Inter", "Inter Milan", "Internazionale"],
    "AC Milan": ["AC Milan", "Milan"],
    "PSG": ["Paris Saint-Germain", "Paris SG", "PSG"],
    "Marseille": ["Marseille", "Olympique Marseille"],
    "Monaco": ["Monaco", "AS Monaco"],
    "Lyon": ["Lyon", "Olympique Lyonnais"],
    "Roma": ["Roma", "AS Roma"]
}

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
})


def normalize(value):
    return "".join(
        character.lower()
        for character in value
        if character.isalnum()
    )


def match_score(expected, actual):
    aliases = ALIASES.get(expected, [expected])

    return max(
        SequenceMatcher(
            None,
            normalize(alias),
            normalize(actual)
        ).ratio()
        for alias in aliases
    )


def fetch_league(league_id):
    response = session.get(
        "https://www.fotmob.com/api/data/tltable",
        params={
            "leagueId": league_id,
            "teams": "[null,null]"
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def extract_league_data(response):
    if not isinstance(response, list):
        raise ValueError("Expected a list response")

    for item in response:
        if not isinstance(item, dict):
            continue

        data = item.get("data", {})

        if not isinstance(data, dict):
            continue

        table = data.get("table", {})

        if isinstance(table, dict):
            teams = table.get("all", [])

            if isinstance(teams, list) and teams:
                return data, teams

    raise ValueError("League standings not found")


def verify_team(team_id):
    response = session.get(
        "https://www.fotmob.com/api/data/teams",
        params={"id": team_id},
        timeout=30
    )

    response.raise_for_status()

    return response.json().get("details", {})


def main():
    verified = []
    unresolved = []

    for league_name, league_id in LEAGUES.items():

        print(f"\n=== {league_name} ===", flush=True)

        try:
            response = fetch_league(league_id)
            league_data, teams = extract_league_data(response)

            returned_id = league_data.get("leagueId")
            returned_name = league_data.get("leagueName")

            print("Returned league:", returned_name)
            print("Teams discovered:", len(teams))

            if str(returned_id) != str(league_id):
                raise ValueError("Incorrect league ID returned")

            # Check league identity before trusting its clubs.
            if match_score(league_name, returned_name or "") < 0.80:
                raise ValueError(
                    f"Unexpected league name: {returned_name}"
                )

            used_team_ids = set()

            for expected in CLUBS[league_name]:

                ranked = sorted(
                    (
                        (
                            match_score(expected, team.get("name", "")),
                            team
                        )
                        for team in teams
                        if team.get("id") is not None
                    ),
                    key=lambda item: item[0],
                    reverse=True
                )

                if not ranked:
                    unresolved.append({
                        "league": league_name,
                        "club": expected,
                        "reason": "No teams returned"
                    })
                    continue

                score, candidate = ranked[0]

                team_id = candidate["id"]
                matched_name = candidate["name"]

                if score < 0.80 or team_id in used_team_ids:
                    unresolved.append({
                        "league": league_name,
                        "club": expected,
                        "reason": (
                            f"Uncertain match: {matched_name}, "
                            f"score={score:.3f}"
                        )
                    })

                    print("REVIEW:", expected, "->", matched_name)
                    continue

                try:
                    details = verify_team(team_id)

                    if str(details.get("id")) != str(team_id):
                        raise ValueError("Team ID mismatch")

                    verified.append({
                        "league": league_name,
                        "league_id": league_id,
                        "club": expected,
                        "fotmob_team_id": team_id,
                        "fotmob_name": details.get("name"),
                        "match_score": round(score, 3)
                    })

                    used_team_ids.add(team_id)

                    print(
                        f"VERIFIED: {expected} -> "
                        f"{details.get('name')} ({team_id})"
                    )

                except (requests.RequestException, ValueError) as error:
                    unresolved.append({
                        "league": league_name,
                        "club": expected,
                        "reason": str(error)
                    })
                    print("ERROR:", expected, error)

                time.sleep(1)

        except (requests.RequestException, ValueError) as error:
            print("LEAGUE ERROR:", error)

            for club in CLUBS[league_name]:
                unresolved.append({
                    "league": league_name,
                    "club": club,
                    "reason": str(error)
                })

    with open(
        "verified_clubs.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "league",
                "league_id",
                "club",
                "fotmob_team_id",
                "fotmob_name",
                "match_score"
            ]
        )
        writer.writeheader()
        writer.writerows(verified)

    with open(
        "unresolved_clubs.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["league", "club", "reason"]
        )
        writer.writeheader()
        writer.writerows(unresolved)

    print("\n=== FINAL SUMMARY ===")
    print("Verified clubs:", len(verified), "/ 25")
    print("Unresolved clubs:", len(unresolved))
    print("Saved: verified_clubs.csv")
    print("Saved: unresolved_clubs.csv")


if __name__ == "__main__":
    main()
