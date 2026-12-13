
import json
import csv

with open("barcelona_team_data.json", "r", encoding="utf-8") as file:
    data = json.load(file)

team_id = data["details"]["id"]
team_name = data["details"]["name"]

squad_groups = data["squad"]["squad"]

players = []

for group in squad_groups:
    position_group = group.get("title")

    if position_group == "coach":
        continue

    for member in group.get("members", []):
        player_id = member.get("id")

        if player_id is None:
            continue

        players.append({
            "fotmob_player_id": player_id,
            "player_name": member.get("name"),
            "position_group": position_group,
            "fotmob_team_id": team_id,
            "team_name": team_name
        })

# Remove duplicate player IDs
unique_players = {
    player["fotmob_player_id"]: player
    for player in players
}

players = list(unique_players.values())

with open(
    "barcelona_player_ids.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    columns = [
        "fotmob_player_id",
        "player_name",
        "position_group",
        "fotmob_team_id",
        "team_name"
    ]

    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(players)

print("=== SQUAD EXTRACTION RESULTS ===")
print("Club:", team_name)
print("FotMob team ID:", team_id)
print("Players discovered:", len(players))

print("\n=== FIRST 10 PLAYERS ===")

for player in players[:10]:
    print(
        player["fotmob_player_id"],
        "-",
        player["player_name"],
        "-",
        player["position_group"]
    )

print("\nSaved: barcelona_player_ids.csv")
