"""Enrich the 25 FotMob clubs without rerunning player extraction.

Run in the folder containing verified_clubs.csv (preferred) or
extraction_output/all_players.csv. Requires: pip install requests

FotMob response structure may change. Missing or ambiguous fields remain blank.
Raw team responses are saved for inspection; do not publish raw responses
without checking FotMob's terms and applicable permissions.
"""
import argparse
import csv
import json
import re
import time
from pathlib import Path

import requests

BASE = 'https://www.fotmob.com/api/data/teams'
FIELDS = ['league', 'club_name', 'fotmob_team_id', 'city', 'country',
          'founded_year', 'club_value', 'city_source_path',
          'country_source_path', 'founded_source_path', 'status']
COUNTRIES = {'Premier League': 'England', 'La Liga': 'Spain',
             'Bundesliga': 'Germany', 'Serie A': 'Italy', 'Ligue 1': 'France'}


def clubs_from_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        records = list(csv.DictReader(f))
    if not records:
        raise ValueError(f'No records in {path}')
    unique = {}
    for row in records:
        name = (row.get('club') or row.get('club_name') or '').strip()
        team_id = (row.get('fotmob_team_id') or '').strip()
        league = (row.get('league') or '').strip()
        if not name or not team_id:
            raise ValueError(f'Missing club or team ID: {row}')
        if team_id in unique and unique[team_id]['club_name'] != name:
            raise ValueError(f'Conflicting names for team ID {team_id}')
        unique[team_id] = {'club_name': name, 'fotmob_team_id': team_id,
                           'league': league}
    return list(unique.values())


def find_candidates(obj, allowed_keys, path='root', depth=0):
    """Locate explicit keys, recording the exact JSON path for audit."""
    found = []
    if depth > 7:
        return found
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f'{path}.{key}'
            if key.lower().replace('_', '') in allowed_keys and isinstance(value, (str, int)):
                found.append((str(value).strip(), here))
            if isinstance(value, (dict, list)):
                found.extend(find_candidates(value, allowed_keys, here, depth + 1))
    elif isinstance(obj, list):
        for i, value in enumerate(obj[:30]):
            if isinstance(value, (dict, list)):
                found.extend(find_candidates(value, allowed_keys, f'{path}[{i}]', depth + 1))
    return found


def unique_value(candidates, validator=lambda x: bool(x)):
    candidates = [(v, p) for v, p in candidates if validator(v)]
    values = {v.casefold() for v, _ in candidates}
    if len(values) == 1:
        return candidates[0]
    return ('', '')


def extract(data, club):
    # Only inspect team-level metadata, not player/fixture records, to avoid
    # mistaking a player's birthplace or an opponent's city for the club city.
    details = data.get('details') or {}
    if not isinstance(details, dict):
        details = {}
    venue = data.get('venue') or {}
    if not isinstance(venue, dict):
        venue = {}

    city, city_path = unique_value(find_candidates(details, {'city', 'hometown'}))
    if not city:
        city, city_path = unique_value(find_candidates(venue, {'city'}))

    country, country_path = unique_value(find_candidates(details, {'country', 'countryname'}))
    if not country:
        country, country_path = unique_value(find_candidates(venue, {'country', 'countryname'}))
    if not country:
        country = COUNTRIES.get(club['league'], '')
        country_path = 'league_mapping' if country else ''

    year, year_path = unique_value(
        find_candidates(details, {'founded', 'foundedyear', 'yearfounded', 'established'}),
        lambda v: bool(re.fullmatch(r'(1[0-9]{3}|20[0-9]{2})', v))
    )
    # Club value is intentionally blank: its meaning, currency, date and
    # provider have not been established, so populating it would be misleading.
    return {**club, 'city': city, 'country': country,
            'founded_year': year, 'club_value': '',
            'city_source_path': city_path, 'country_source_path': country_path,
            'founded_source_path': year_path, 'status': 'OK'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, default=None)
    parser.add_argument('--output-dir', type=Path, default=Path('extraction_output'))
    parser.add_argument('--test', action='store_true', help='Only process first two clubs')
    args = parser.parse_args()
    source = args.input or (Path('verified_clubs.csv') if Path('verified_clubs.csv').exists()
                            else Path('extraction_output/all_players.csv'))
    if not source.exists():
        parser.error(f'Input not found: {source}. Supply --input PATH')
    clubs = clubs_from_csv(source)
    if args.test:
        clubs = clubs[:2]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = args.output_dir / 'club_details_raw'
    raw_dir.mkdir(exist_ok=True)
    client = requests.Session()
    client.headers.update({'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    output = []
    for i, club in enumerate(clubs, 1):
        print(f'[{i}/{len(clubs)}] {club["club_name"]}', flush=True)
        row = {**club, **{key: '' for key in FIELDS if key not in club}}
        try:
            response = None
            for attempt in range(3):
                response = client.get(BASE, params={'id': club['fotmob_team_id']}, timeout=30)
                if response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(3 * (attempt + 1))
                    continue
                response.raise_for_status()
                break
            data = response.json()
            returned_id = (data.get('details') or {}).get('id')
            if str(returned_id) != club['fotmob_team_id']:
                raise ValueError(f'Team ID mismatch: {returned_id}')
            (raw_dir / f'{club["fotmob_team_id"]}.json').write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            row = extract(data, club)
        except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
            row['status'] = f'ERROR: {exc}'
        output.append(row)
        time.sleep(1.5)
    path = args.output_dir / ('test_club_details.csv' if args.test else 'club_details.csv')
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)
    print(f'Wrote {len(output)} clubs to {path}')
    for field in ('city', 'country', 'founded_year'):
        print(f'{field}: {sum(bool(r[field]) for r in output)}/{len(output)} populated')
    print('Club value intentionally left blank pending a defined, verified source.')


if __name__ == '__main__':
    main()
