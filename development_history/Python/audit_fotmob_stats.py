
import json

with open("rashford_2025_2026.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print("=== HISTORICAL STATISTICS AUDIT ===")

for group in data.get("statsSection", {}).get("items", []):
    print(f"\nCATEGORY: {group.get('title')}")

    for stat in group.get("items", []):
        print(
            f"{stat.get('localizedTitleId')} | "
            f"{stat.get('title')} | "
            f"{stat.get('statValue')}"
        )

print("\n=== TOP STAT CARD ===")
print(json.dumps(data.get("topStatCard"), indent=2))
