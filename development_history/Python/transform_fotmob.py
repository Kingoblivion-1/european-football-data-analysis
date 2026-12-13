
import json
import csv

# ==========================================
# STEP 1: LOAD HISTORICAL FOTMOB DATA
# ==========================================

with open("rashford_2025_2026.json", "r", encoding="utf-8") as file:
    data = json.load(file)


# ==========================================
# STEP 2: COLLECT ALL PLAYER STATISTICS
# ==========================================

stats = {}

for group in data["statsSection"]["items"]:
    for stat in group["items"]:
        stats[stat["localizedTitleId"]] = stat["statValue"]

for stat in data["topStatCard"]["items"]:
    stats[stat["localizedTitleId"]] = stat["statValue"]


# ==========================================
# STEP 3: CONVERT VALUES TO CORRECT TYPES
# ==========================================

def number(key):
    value = stats.get(key)

    if value is None or value == "":
        return None

    result = float(str(value).replace(",", ""))

    # Convert whole numbers to integers
    if result.is_integer():
        return int(result)

    # Keep decimal numbers as floats
    return result


# ==========================================
# STEP 4: CALCULATE ESTIMATED ATTEMPTS
# ==========================================

def estimate_attempts(successful, percentage):
    if successful is None or percentage is None:
        return None

    if percentage == 0:
        return 0 if successful == 0 else None

    return round(successful / (percentage / 100))


# ==========================================
# STEP 5: MAP DATA TO POSTGRESQL COLUMNS
# ==========================================

row = {
    "appearances": number("matches_uppercase"),
    "starts": number("player_started_matches"),
    "minutes_played": number("minutes_played"),
    "goals": number("goals"),
    "assists": number("assists"),
    "shots": number("shots"),
    "shots_on_target": number("ShotsOnTarget"),
    "expected_goals": number("expected_goals"),
    "expected_assists": number("expected_assists"),
    "chances_created": number("chances_created"),
    "big_chances_created": number("big_chance_created_team_title"),

    "passes_attempted": estimate_attempts(
        number("successful_passes"),
        number("successful_passes_accuracy")
    ),
    "successful_passes": number("successful_passes"),

    "dribbles_attempted": estimate_attempts(
        number("dribbles_succeeded"),
        number("won_contest_subtitle")
    ),
    "successful_dribbles": number("dribbles_succeeded"),

    "tackles": number("matchstats.headers.tackles"),
    "interceptions": number("interceptions"),
    "clearances": number("clearances"),
    "blocks": number("blocked_shots"),
    "recoveries": number("recoveries"),
    "duels_won": number("duel_won"),

    "duels_attempted": estimate_attempts(
        number("duel_won"),
        number("duel_won_percent")
    ),

    "yellow_cards": number("yellow_cards"),
    "red_cards": number("red_cards"),
    "clean_sheets": number("clean_sheet_team_title"),

    # Goalkeeper-specific statistic
    "saves": None
}


# ==========================================
# STEP 6: EXPORT TO CSV
# ==========================================

filename = "rashford_transformed.csv"

with open(filename, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=row.keys())

    writer.writeheader()
    writer.writerow(row)


# ==========================================
# STEP 7: DISPLAY RESULTS
# ==========================================

print("\nCSV created successfully!")
print(f"File: {filename}")

print("\n=== TRANSFORMED PLAYER STATISTICS ===")

for column, value in row.items():
    print(f"{column}: {value}")

print("\n=== DATA TYPE VERIFICATION ===")

print("Appearances:", type(row["appearances"]).__name__)
print("Goals:", type(row["goals"]).__name__)
print("Expected goals:", type(row["expected_goals"]).__name__)
print("Passes attempted:", type(row["passes_attempted"]).__name__)

print("\nTotal statistical columns:", len(row))
