
import csv
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "extraction_output"

# File locations
BIO_FILE = OUTPUT_DIR / "player_bio.csv"
POSITION_FILE = INPUT_DIR / "player_positions.csv"
FINAL_FILE = OUTPUT_DIR / "player_bio_with_positions.csv"

# Standardize positions
position_mapping = {
    "keepers": "Goalkeeper",
    "keeper": "Goalkeeper",
    "goalkeepers": "Goalkeeper",
    "goalkeeper": "Goalkeeper",

    "defenders": "Defender",
    "defender": "Defender",

    "midfielders": "Midfielder",
    "midfielder": "Midfielder",

    "attackers": "Forward",
    "attacker": "Forward",
    "forwards": "Forward",
    "forward": "Forward"
}

# Read existing player biography data
with BIO_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    bio = list(csv.DictReader(file))

# Read player positions
with POSITION_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    position_rows = list(csv.DictReader(file))

# Create dictionary using FotMob player IDs
positions = {}

for row in position_rows:
    player_id = row["fotmob_player_id"].strip()
    position = row["position_group"].strip().lower()

    if player_id in positions and positions[player_id] != position:
        raise ValueError(
            f"Conflicting positions for player ID {player_id}"
        )

    positions[player_id] = position

# Add standardized positions to player bio
missing_positions = []
unknown_positions = []

for player in bio:
    player_id = player["fotmob_player_id"].strip()
    original_position = positions.get(player_id, "")

    if not original_position:
        player["position"] = ""
        missing_positions.append(player["player_name"])

    elif original_position in position_mapping:
        player["position"] = position_mapping[original_position]

    else:
        player["position"] = ""
        unknown_positions.append(
            (player["player_name"], original_position)
        )

# Save completed dataset
fieldnames = [
    "fotmob_player_id",
    "player_name",
    "position",
    "nationality",
    "date_of_birth",
    "age",
    "status"
]

with FINAL_FILE.open(
    "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(bio)

# Display results
print("\nPLAYER DATA INTEGRATION COMPLETE")
print("--------------------------------")
print(f"Total players: {len(bio)}")
print(f"Missing positions: {len(missing_positions)}")
print(f"Unknown positions: {len(unknown_positions)}")
print(f"File saved: {FINAL_FILE}")

if missing_positions:
    print("\nPlayers missing positions:")
    for name in missing_positions:
        print(f"- {name}")

if unknown_positions:
    print("\nUnrecognized position values:")
    for name, position in unknown_positions:
        print(f"- {name}: {position}")
