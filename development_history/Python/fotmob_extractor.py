
import requests
import json
from bs4 import BeautifulSoup

url = "https://www.fotmob.com/players/696365"

response = requests.get(
    url,
    headers={"User-Agent": "FootballResearchProject/1.0"},
    timeout=30
)

print("HTTP status:", response.status_code)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
script = soup.find("script", id="__NEXT_DATA__")

if script is None:
    print("No embedded JSON found.")
else:
    data = json.loads(script.string)

    with open("player_test.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print("Success! Saved player_test.json")
    print("Top-level keys:", list(data.keys()))
