/*
 02_load_data.sql
 European Football Data Integration | 2025-2026
 
 Run AFTER 01_create_tables.sql, against a NEW/EMPTY project database only.
 Do not rerun the INSERT statements on an already populated database.
 CSV imports are manual pgAdmin steps, not SQL statements.

 VERIFIED INPUTS (uploaded project files):
 data/raw/all_players.csv                 125 rows / 35 columns -> stg_player_stats
 data/raw/player_bio.csv                  use the 7-column file
   (uploaded as player_bio_with_positions.csv)          -> stg_player_bio
 data/cleaned/club_details_cleaned.csv    25 rows / 6 columns -> stg_club_details
 data/cleaned/clean_player_stats.csv      125 rows / 35 columns (reference output)

 The clean_player_stats table is CREATED below from stg_player_stats.
 Do NOT also import clean_player_stats.csv into it when running this full flow.

 CSV IMPORT INSTRUCTIONS (pgAdmin Import/Export Data, Import, CSV, Header=Yes):
 1. After creating stg_player_stats, import all_players.csv into it.
 2. After creating stg_club_details, import club_details_cleaned.csv into it.
    Its CSV header uses city,country; the staging columns use
    club_city,club_country. Import by matching POSITION/column selection,
    not by assuming the header names are identical.
 3. After creating stg_player_bio, import player_bio_with_positions.csv.
    The original six-column player_bio.csv lacked position and cannot
    be imported directly into the seven-column staging definition.
 4. Resume the transformation and INSERT sections in the order below.

 SOURCE CONSISTENCY NOTE:
 The cleaned club CSV lists RB Leipzig founded_year=2004. An exploratory
 historical UPDATE in the original script changed team 178475 to 2009.
 That UPDATE is deliberately NOT executed here: it conflicts with the
 uploaded cleaned CSV. The discrepancy requires source verification;
 the original UPDATE remains in development_history/original_sql_work.sql.
 No missing club metadata has been fabricated.

 */

-- 
-- A. Staging tables (original CREATE TABLE definitions)
-- 

CREATE TABLE stg_player_stats (
    league TEXT,
    league_id_external TEXT,
    club_name TEXT,
    fotmob_team_id TEXT,
    fotmob_player_id TEXT,
    player_name TEXT,
    position_group TEXT,
    season_id TEXT,
    entry_id TEXT,
    appearances TEXT,
    starts TEXT,
    minutes_played TEXT,
    goals TEXT,
    assists TEXT,
    shots TEXT,
    shots_on_target TEXT,
    expected_goals TEXT,
    expected_assists TEXT,
    chances_created TEXT,
    big_chances_created TEXT,
    passes_attempted TEXT,
    successful_passes TEXT,
    dribbles_attempted TEXT,
    successful_dribbles TEXT,
    tackles TEXT,
    interceptions TEXT,
    clearances TEXT,
    blocks TEXT,
    recoveries TEXT,
    duels_won TEXT,
    duels_attempted TEXT,
    yellow_cards TEXT,
    red_cards TEXT,
    clean_sheets TEXT,
    saves TEXT
);

CREATE TABLE stg_club_details (
    league TEXT,
    club_name TEXT,
    fotmob_team_id TEXT,
    club_city TEXT,
    club_country TEXT,
    founded_year TEXT
);

CREATE TABLE stg_player_bio (
    fotmob_player_id TEXT,
    player_name TEXT,
    position TEXT,
    nationality TEXT,
    date_of_birth TEXT,
    age TEXT,
    status TEXT
);

-- STOP HERE: import the three CSV files into the staging tables.
-- After successful imports, continue below.

-- 
-- B. Original data standardization and cleaning
-- 

CREATE TABLE clean_player_stats AS
SELECT
    -- League and club information
    TRIM(league) AS league,
    NULLIF(TRIM(league_id_external), '')::INTEGER AS league_id_external,
    TRIM(club_name) AS club_name,
    NULLIF(TRIM(fotmob_team_id), '')::INTEGER AS fotmob_team_id,

    -- Player information
    NULLIF(TRIM(fotmob_player_id), '')::INTEGER AS fotmob_player_id,
    TRIM(player_name) AS player_name,
    TRIM(position_group) AS position_group,
    TRIM(season_id) AS season_id,
    TRIM(entry_id) AS entry_id,

    -- Playing time
    NULLIF(TRIM(appearances), '')::INTEGER AS appearances,
    NULLIF(TRIM(starts), '')::INTEGER AS starts,
    NULLIF(TRIM(minutes_played), '')::INTEGER AS minutes_played,

    -- Attacking statistics
    NULLIF(TRIM(goals), '')::INTEGER AS goals,
    NULLIF(TRIM(assists), '')::INTEGER AS assists,
    NULLIF(TRIM(shots), '')::INTEGER AS shots,
    NULLIF(TRIM(shots_on_target), '')::INTEGER AS shots_on_target,
    NULLIF(TRIM(expected_goals), '')::NUMERIC AS expected_goals,
    NULLIF(TRIM(expected_assists), '')::NUMERIC AS expected_assists,
    NULLIF(TRIM(chances_created), '')::INTEGER AS chances_created,
    NULLIF(TRIM(big_chances_created), '')::INTEGER AS big_chances_created,

    -- Passing and dribbling
    NULLIF(TRIM(passes_attempted), '')::INTEGER AS passes_attempted,
    NULLIF(TRIM(successful_passes), '')::INTEGER AS successful_passes,
    NULLIF(TRIM(dribbles_attempted), '')::INTEGER AS dribbles_attempted,
    NULLIF(TRIM(successful_dribbles), '')::INTEGER AS successful_dribbles,

    -- Defensive statistics
    NULLIF(TRIM(tackles), '')::INTEGER AS tackles,
    NULLIF(TRIM(interceptions), '')::INTEGER AS interceptions,
    NULLIF(TRIM(clearances), '')::INTEGER AS clearances,
    NULLIF(TRIM(blocks), '')::INTEGER AS blocks,
    NULLIF(TRIM(recoveries), '')::INTEGER AS recoveries,
    NULLIF(TRIM(duels_won), '')::INTEGER AS duels_won,
    NULLIF(TRIM(duels_attempted), '')::INTEGER AS duels_attempted,

    -- Discipline
    NULLIF(TRIM(yellow_cards), '')::INTEGER AS yellow_cards,
    NULLIF(TRIM(red_cards), '')::INTEGER AS red_cards,

    -- Goalkeeper statistics
    NULLIF(TRIM(clean_sheets), '')::INTEGER AS clean_sheets,
    NULLIF(TRIM(saves), '')::INTEGER AS saves
FROM stg_player_stats;

-- Original Monaco club-name correction (applied in staging).
UPDATE stg_club_details
SET club_name = 'AS Monaco',
    club_country = 'MCO'
WHERE fotmob_team_id = '9829';

-- Original Monaco correction for raw player statistics.
UPDATE stg_player_stats
SET club_name = 'AS Monaco'
WHERE fotmob_team_id = '9829';

-- Original Monaco correction for cleaned statistics.
-- On the uploaded clean_player_stats.csv this value is already AS Monaco;
-- on a fresh transformation from raw data it may still be Monaco.

UPDATE clean_player_stats
SET club_name = 'AS Monaco'
WHERE club_name = 'Monaco';

-- 
-- C. Populate permanent relational tables (original JOIN logic)
-- 

-- 1. Leagues
INSERT INTO leagues (league_name, league_country)
SELECT DISTINCT league,
       CASE
           WHEN league = 'Premier League' THEN 'England'
           WHEN league = 'La Liga' THEN 'Spain'
           WHEN league = 'Bundesliga' THEN 'Germany'
           WHEN league = 'Serie A' THEN 'Italy'
           WHEN league = 'Ligue 1' THEN 'France'
           ELSE NULL
       END
FROM clean_player_stats;

-- 2. Clubs
INSERT INTO clubs (club_name, club_city, club_country, league_id, founded_year)
SELECT s.club_name,
       s.club_city,
       CASE
           WHEN s.club_country = 'ENG' THEN 'England'
           WHEN s.club_country = 'ESP' THEN 'Spain'
           WHEN s.club_country = 'GER' THEN 'Germany'
           WHEN s.club_country = 'ITA' THEN 'Italy'
           WHEN s.club_country = 'FRA' THEN 'France'
           WHEN s.club_country = 'MCO' THEN 'Monaco'
           ELSE NULL
       END,
       l.league_id,
       s.founded_year::INTEGER AS founded_year
FROM stg_club_details AS s
INNER JOIN leagues AS l
    ON s.league = l.league_name;

-- 3. Players
INSERT INTO players (player_name, position, age, nationality, club_id, date_of_birth)
SELECT spb.player_name,
       spb.position,
       spb.age::INTEGER,
       spb.nationality,
       c.club_id,
       spb.date_of_birth::DATE
FROM stg_player_bio AS spb
INNER JOIN stg_player_stats AS sps
    ON spb.fotmob_player_id = sps.fotmob_player_id
INNER JOIN clubs AS c
    ON sps.club_name = c.club_name;

-- 4. Season
INSERT INTO seasons (season_id, start_year, end_year)
VALUES ('2025-2026', 2025, 2026);

-- 5. Player statistics
INSERT INTO player_stats (
    player_id, club_id, season_id,
    appearances, starts, minutes_played,
    goals, assists, shots, shots_on_target,
    expected_goals, expected_assists,
    chances_created, big_chances_created,
    passes_attempted, successful_passes,
    dribbles_attempted, successful_dribbles,
    tackles, interceptions, clearances, blocks,
    recoveries, duels_won, duels_attempted,
    yellow_cards, red_cards, clean_sheets, saves
)
SELECT p.player_id,
       c.club_id,
       s.season_id,
       cps.appearances,
       cps.starts,
       cps.minutes_played,
       cps.goals,
       cps.assists,
       cps.shots,
       cps.shots_on_target,
       cps.expected_goals,
       cps.expected_assists,
       cps.chances_created,
       cps.big_chances_created,
       cps.passes_attempted,
       cps.successful_passes,
       cps.dribbles_attempted,
       cps.successful_dribbles,
       cps.tackles,
       cps.interceptions,
       cps.clearances,
       cps.blocks,
       cps.recoveries,
       cps.duels_won,
       cps.duels_attempted,
       cps.yellow_cards,
       cps.red_cards,
       cps.clean_sheets,
       cps.saves
FROM clean_player_stats AS cps
INNER JOIN stg_player_bio AS spb
    ON cps.fotmob_player_id = spb.fotmob_player_id::INTEGER
INNER JOIN clubs AS c
    ON cps.club_name = c.club_name
INNER JOIN players AS p
    ON spb.player_name = p.player_name
    AND p.club_id = c.club_id
INNER JOIN seasons AS s
    ON cps.season_id = s.season_id;

-- END. Run 03_data_validation.sql separately to inspect row counts,
-- unmatched references, duplicates, invalid statistics, and missing values.

