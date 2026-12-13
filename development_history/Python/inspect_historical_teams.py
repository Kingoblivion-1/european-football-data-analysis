
import json

with open("player_test.json", "r", encoding="utf-8") as file:
    data = json.load(file)

player = data.get("props", {}).get("pageProps", {}).get("data", data)

print("=== TOP-LEVEL PLAYER DATA KEYS ===")

for key in player.keys():
    print(key)

print("\n=== POSSIBLE TEAM HISTORY SECTIONS ===")

keywords = [
    "career",
    "transfer",
    "history",
    "team",
    "club"
]

for key, value in player.items():
    if any(word in key.lower() for word in keywords):
        print(f"\nSECTION: {key}")

        preview = json.dumps(
            value,
            indent=2,
            ensure_ascii=False
        )

        print(preview[:5000])
