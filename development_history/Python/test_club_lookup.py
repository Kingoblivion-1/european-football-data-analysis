
import requests

url = "https://www.fotmob.com/api/data/tltable"

response = requests.get(
    url,
    params={
        "leagueId": 47,
        "teams": "[null,null]"
    },
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    },
    timeout=30
)

print("HTTP status:", response.status_code)

response.raise_for_status()

data = response.json()

print("\n=== TOP-LEVEL JSON KEYS ===")

if isinstance(data, dict):
    print(list(data.keys()))
else:
    print("Response type:", type(data).__name__)

print("\n=== RESPONSE PREVIEW ===")
print(str(data)[:3000])
