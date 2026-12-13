SELECT *
FROM players

SELECT position,
		COUNT(*) AS "Total players",
		ROUND(AVG(goals+assists),2) AS "Average attacking output",
		ROUND(AVG(salary),2) AS "Average salary"
FROM players 
WHERE age < 30 
GROUP BY position 
HAVING COUNT(*) > 1
AND AVG(goals+assists) > (
SELECT AVG(goals+assists)
FROM players
)
ORDER BY "Average attacking output" DESC


SELECT nationality,
		COUNT(*) AS "Total players",
		SUM(CASE WHEN salary >= 12000000 THEN goals ELSE 0 END) AS "Total Goals scored by players earning atleast 12million",
		ROUND(AVG(CASE WHEN age < 28 THEN salary ELSE NULL END),2) AS "Average salary for players younger than 28"
FROM players 
GROUP BY nationality 
HAVING COUNT(*)> 1
ORDER BY "Total Goals scored by players earning atleast 12million" DESC

SELECT position,
		COUNT(*) AS "Total players",
		SUM(goals + assists) AS "Total attacking output",
		SUM(salary) AS "Total salary",
		ROUND(SUM(goals + assists) / (SUM(salary)/1000000.0),2) AS "Attacking efficiency"
FROM players 
WHERE age < 30
GROUP BY position
HAVING COUNT(*) > 1
ORDER BY "Attacking efficiency" DESC

SELECT COUNT(*) AS total_players
FROM players;

SELECT *
FROM players
ORDER BY player_id;

CREATE TABLE clubs (
    club_id SERIAL PRIMARY KEY,
    club_name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
	country VARCHAR(100) NOT NULL,
	league VARCHAR(100) NOT NULL,
	founded_date DATE, 
	club_value BIGINT CHECK (club_value>= 0)
);

SELECT *
FROM clubs

SELECT *
FROM leagues

SELECT *
FROM players

SELECT * 
FROM seasons

SELECT *
FROM player_stats

CREATE TABLE leagues (
    league_id SERIAL PRIMARY KEY,
    league_name VARCHAR(100) NOT NULL UNIQUE,
    league_country VARCHAR(50) NOT NULL,
    league_capacity INTEGER NOT NULL CHECK (league_capacity > 0)
);

DROP TABLE IF EXISTS clubs;

CREATE TABLE clubs (
    club_id SERIAL PRIMARY KEY,
    club_name VARCHAR(100) NOT NULL UNIQUE,
    club_city VARCHAR(100),
    club_country VARCHAR(100) NOT NULL,
    founded_date DATE,
    club_value BIGINT CHECK (club_value >= 0),
    league_id INTEGER NOT NULL,

    CONSTRAINT fk_clubs_leagues
        FOREIGN KEY (league_id)
        REFERENCES leagues(league_id)
);

ALTER TABLE players
ADD COLUMN club_id INTEGER,
DROP COLUMN goals,
DROP COLUMN assists;

ALTER TABLE players
ADD CONSTRAINT fk_players_clubs
FOREIGN KEY (club_id)
REFERENCES clubs(club_id);

CREATE TABLE seasons (
    season_id VARCHAR(9) PRIMARY KEY,
    start_year INTEGER NOT NULL,
    end_year INTEGER NOT NULL,

    CONSTRAINT chk_season_years
        CHECK (end_year = start_year + 1),

    CONSTRAINT chk_season_id
        CHECK (season_id = start_year || '-' || end_year)
);

CREATE TABLE player_stats (

    -- Primary Key
    stats_id SERIAL PRIMARY KEY,

    -- Foreign Keys
    player_id INTEGER NOT NULL,
    club_id INTEGER NOT NULL,
    season_id VARCHAR(9) NOT NULL,

    -- Playing Time
    appearances INTEGER,
    starts INTEGER,
    minutes_played INTEGER,

    -- Attacking Statistics
    goals INTEGER,
    assists INTEGER,
    shots INTEGER,
    shots_on_target INTEGER,
    expected_goals DOUBLE PRECISION,
    expected_assists DOUBLE PRECISION,

    -- Creativity
    chances_created INTEGER,
    big_chances_created INTEGER,

    -- Passing
    passes_attempted INTEGER,
    successful_passes INTEGER,

    -- Dribbling
    dribbles_attempted INTEGER,
    successful_dribbles INTEGER,

    -- Defensive Statistics
    tackles INTEGER,
    interceptions INTEGER,
    clearances INTEGER,
    blocks INTEGER,
    recoveries INTEGER,
    duels_won INTEGER,
    duels_attempted INTEGER,

    -- Discipline
    yellow_cards INTEGER,
    red_cards INTEGER,

    -- Goalkeeping
    clean_sheets INTEGER,
    saves INTEGER,

    -- Physical Statistics
    top_speed_kmh DOUBLE PRECISION,
    distance_covered_km DOUBLE PRECISION,

    -- Foreign Key Constraints
    CONSTRAINT fk_stats_players
        FOREIGN KEY (player_id)
        REFERENCES players(player_id),

    CONSTRAINT fk_stats_clubs
        FOREIGN KEY (club_id)
        REFERENCES clubs(club_id),

    CONSTRAINT fk_stats_seasons
        FOREIGN KEY (season_id)
        REFERENCES seasons(season_id),

    -- Prevent Duplicate Player-Club-Season Records
    CONSTRAINT unique_player_club_season
        UNIQUE (player_id, club_id, season_id)

);

SELECT
    table_name
FROM information_schema.tables
WHERE table_schema = 'public'
AND table_type = 'BASE TABLE'
ORDER BY table_name;

SELECT * 
FROM player_stats

ALTER TABLE player_stats
DROP COLUMN top_speed_kmh,
DROP COLUMN distance_covered_km

SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'player_stats'
ORDER BY ordinal_position;

SELECT * 
FROM players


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

SELECT COUNT(*) AS "Total records" 
FROM stg_player_stats

SELECT * 
FROM stg_player_stats

SELECT position_group,
		COUNT(*) AS "Player's missing minute count"
FROM stg_player_stats
WHERE minutes_played IS NULL 
OR minutes_played = ''
GROUP BY position_group
ORDER BY "Player's missing minute count" DESC

SELECT COUNT(*) AS "Duplicate count",
		fotmob_player_id,
		fotmob_team_id,
		season_id
FROM stg_player_stats
GROUP BY (fotmob_player_id,fotmob_team_id,season_id)
HAVING COUNT(*) > 1

SELECT player_name, 
		club_name,
		position_group,
		shots,
		goals

FROM stg_player_stats
WHERE (goals IS NULL or shots IS NULL )
OR CAST(goals AS INTEGER) > 
CAST(shots AS INTEGER)

SELECT * 
FROM stg_player_stats
WHERE position_group NOT IN ('keepers')

SELECT club_name, COUNT(*) AS eligible_players
FROM stg_player_stats
WHERE appearances ~ '^[0-9]+$'
  AND appearances::INTEGER <= 15
GROUP BY club_name
ORDER BY eligible_players ASC;



SELECT
    CASE
        WHEN appearances::INTEGER <= 15 THEN '15 or fewer appearances'
        ELSE 'More than 15 appearances'
    END AS appearance_group,

    COUNT(*) AS total_players,

    COUNT(*) FILTER (
        WHERE shots IS NULL OR TRIM(shots) = ''
    ) AS players_missing_shots,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE shots IS NULL OR TRIM(shots) = ''
        ) / COUNT(*),
        2
    ) AS missing_shots_percentage

FROM stg_player_stats

WHERE appearances ~ '^[0-9]+$'
  AND position_group <> 'keepers'



GROUP BY appearance_group
ORDER BY appearance_group;






WITH cleaned_data AS (
    SELECT
        appearances::INTEGER AS appearances,
        shots,
        passes_attempted,
        expected_goals,
        tackles,
        minutes_played
    FROM stg_player_stats
    WHERE TRIM(appearances) ~ '^[0-9]+$'
      AND position_group <> 'keepers'
)

SELECT
    CASE
        WHEN appearances <= 15 THEN '15 or fewer appearances'
        ELSE 'More than 15 appearances'
    END AS appearance_group,

    COUNT(*) AS total_players,

    ROUND(100.0 * COUNT(*) FILTER (
        WHERE shots IS NULL OR TRIM(shots) = ''
    ) / COUNT(*), 2) AS missing_shots_pct,

    ROUND(100.0 * COUNT(*) FILTER (
        WHERE passes_attempted IS NULL
           OR TRIM(passes_attempted) = ''
    ) / COUNT(*), 2) AS missing_passes_pct,

    ROUND(100.0 * COUNT(*) FILTER (
        WHERE expected_goals IS NULL
           OR TRIM(expected_goals) = ''
    ) / COUNT(*), 2) AS missing_xg_pct,

    ROUND(100.0 * COUNT(*) FILTER (
        WHERE tackles IS NULL OR TRIM(tackles) = ''
    ) / COUNT(*), 2) AS missing_tackles_pct,

    ROUND(100.0 * COUNT(*) FILTER (
        WHERE minutes_played IS NULL
           OR TRIM(minutes_played) = ''
    ) / COUNT(*), 2) AS missing_minutes_pct

FROM cleaned_data

GROUP BY appearance_group
ORDER BY appearance_group;


SELECT
    player_name,
    club_name,
    position_group,
    appearances,
    minutes_played,
    goals,
    shots,
    passes_attempted,
    expected_goals,
    tackles
FROM stg_player_stats
WHERE position_group <> 'keepers'
  AND (shots IS NULL OR TRIM(shots) = '')
ORDER BY appearances::INTEGER ASC;


SELECT
    player_name,
    club_name,
    appearances,
    minutes_played,
    shots,
    passes_attempted
FROM stg_player_stats
WHERE position_group <> 'keepers'
  AND TRIM(appearances) ~ '^[0-9]+$'
  AND appearances::INTEGER <= 5
  AND shots IS NOT NULL
  AND TRIM(shots) <> ''
  AND passes_attempted IS NOT NULL
  AND TRIM(passes_attempted) <> ''
ORDER BY appearances::INTEGER;


SELECT
    TRIM(league) AS league,
    TRIM(club_name) AS club_name,
    TRIM(player_name) AS player_name,
    TRIM(position_group) AS position_group,
    TRIM(season_id) AS season_id,

    NULLIF(TRIM(appearances), '')::INTEGER AS appearances,
    NULLIF(TRIM(starts), '')::INTEGER AS starts,
    NULLIF(TRIM(minutes_played), '')::INTEGER AS minutes_played,
    NULLIF(TRIM(goals), '')::INTEGER AS goals,
    NULLIF(TRIM(shots), '')::INTEGER AS shots,
    NULLIF(TRIM(expected_goals), '')::NUMERIC AS expected_goals

FROM stg_player_stats;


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

SELECT
    (SELECT COUNT(*) FROM stg_player_stats) AS raw_records,
    (SELECT COUNT(*) FROM clean_player_stats) AS cleaned_records;

	SELECT
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'clean_player_stats'
ORDER BY ordinal_position;

SELECT * 
FROM leagues

SELECT * 
FROM players

SELECT * 
FROM
clean_player_stats

SELECT * 
FROM
clubs

DELETE FROM players
WHERE player_id > 0

SELECT
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'leagues'
ORDER BY ordinal_position;

ALTER TABLE leagues 
DROP league_capacity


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
FROM clean_player_stats

SELECT * 
FROM leagues

SELECT * 
FROM clean_player_stats

SELECT DISTINCT c.club_name,
	   l.league_id,
	   l.league_name
FROM clean_player_stats AS c
INNER JOIN leagues AS l
ON c.league=l.league_name
ORDER BY c.club_name ASC


SELECT * 
FROM clubs

ALTER TABLE clubs 
add club_value;

ALTER TABLE clubs
DROP COLUMN founded_date;

ALTER TABLE clubs
ADD COLUMN founded_year INTEGER;

CREATE TABLE stg_club_details (
    league TEXT,
    club_name TEXT,
    fotmob_team_id TEXT,
    club_city TEXT,
    club_country TEXT,
    founded_year TEXT
);

SELECT * 
FROM stg_club_details
WHERE fotmob_team_id IN ('9829', '178475')


UPDATE stg_club_details
SET club_name = 'AS Monaco',
	club_country = 'MCO'
WHERE fotmob_team_id = '9829';

UPDATE stg_club_details
SET founded_year = '2009'
WHERE fotmob_team_id = '178475'





ALTER TABLE stg_club_details
MODIFY club_name 'AS Monaco'
WHERE fotmob_team_id = '9829'


SELECT * 
FROM clubs

SELECT * 
FROM leagues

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
		s.founded_year ::INTEGER AS founded_year
FROM stg_club_details AS s
INNER JOIN leagues AS l
ON s.league=l.league_name

SELECT *
FROM clean_player_stats

SELECT * 
FROM players

SELECT
    fotmob_player_id,
    player_name
FROM clean_player_stats
ORDER BY player_name;

SELECT 	fotmob_player_id,
		position_group
FROM clean_player_stats
		


CREATE TABLE stg_player_bio (
    fotmob_player_id TEXT,
    player_name TEXT,
    position TEXT,
    nationality TEXT,
    date_of_birth TEXT,
    age TEXT,
    status TEXT
);

SELECT * 
FROM stg_player_bio

SELECT
    column_name,
    data_type,
    character_maximum_length,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'players'
ORDER BY ordinal_position;

ALTER TABLE players 
ADD COLUMN Date_of_birth DATE; 

ALTER TABLE players
RENAME COLUMN first_name TO player_name

ALTER TABLE players
RENAME COLUMN 

ALTER TABLE players
ALTER COLUMN player_name SET NOT NULL;

SELECT * 
FROM stg_player_bio

SELECT * 
FROM stg_player_stats

SELECT * 
FROM clubs

UPDATE stg_player_stats
SET club_name = 'AS Monaco'
WHERE fotmob_team_id = '9829'

INSERT INTO players (player_name, position, age, nationality,club_id,date_of_birth)
SELECT spb.player_name,
		spb.position,
		spb.age :: INTEGER,
		spb.nationality,
		c.club_id,
		spb.date_of_birth :: Date
FROM stg_player_bio AS spb
INNER JOIN stg_player_stats AS sps ON spb.fotmob_player_id=sps.fotmob_player_id
INNER JOIN clubs AS c ON sps.club_name=c.club_name


SELECT COUNT(*) AS "Total players"
FROM players

SELECT * 
FROM players

SELECT
    COUNT(*) AS total_players,
    COUNT(DISTINCT player_id) AS unique_players,
    COUNT(club_id) AS players_with_clubs,
    COUNT(DISTINCT club_id) AS clubs_represented
FROM players;

INSERT INTO seasons(season_id, start_year, end_year)
VALUES ('2025-2026', 2025, 2026)

SELECT * 
FROM seasons

SELECT
    table_name,
    ordinal_position,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN (
      'player_stats',
      'clean_player_stats',
      'stg_player_stats'
  )
ORDER BY table_name, ordinal_position;

WITH matched_stats AS (
    SELECT
        cps.fotmob_player_id,
        cps.player_name,
        p.player_id,
        c.club_id,
        s.season_id
    FROM clean_player_stats AS cps

    LEFT JOIN stg_player_bio AS spb
        ON cps.fotmob_player_id =
           spb.fotmob_player_id::INTEGER

    LEFT JOIN clubs AS c
        ON cps.club_name = c.club_name

    LEFT JOIN players AS p
        ON spb.player_name = p.player_name
        AND p.club_id = c.club_id

    LEFT JOIN seasons AS s
        ON cps.season_id = s.season_id
)
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT fotmob_player_id) AS unique_players,
    COUNT(player_id) AS matched_players,
    COUNT(club_id) AS matched_clubs,
    COUNT(season_id) AS matched_seasons
FROM matched_stats;

SELECT DISTINCT
    cps.club_name AS staging_club_name,
    c.club_name AS permanent_club_name
FROM clean_player_stats AS cps
LEFT JOIN clubs AS c
    ON cps.club_name = c.club_name
WHERE c.club_id IS NULL;

SELECT * 
FROM clean_player_stats

UPDATE clean_player_stats
SET club_name = 'AS Monaco'
WHERE club_name = 'Monaco';


INSERT INTO player_stats (
    player_id,
    club_id,
    season_id,
    appearances,
    starts,
    minutes_played,
    goals,
    assists,
    shots,
    shots_on_target,
    expected_goals,
    expected_assists,
    chances_created,
    big_chances_created,
    passes_attempted,
    successful_passes,
    dribbles_attempted,
    successful_dribbles,
    tackles,
    interceptions,
    clearances,
    blocks,
    recoveries,
    duels_won,
    duels_attempted,
    yellow_cards,
    red_cards,
    clean_sheets,
    saves
)
SELECT
    p.player_id,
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
    ON cps.fotmob_player_id =
       spb.fotmob_player_id::INTEGER

INNER JOIN clubs AS c
    ON cps.club_name = c.club_name

INNER JOIN players AS p
    ON spb.player_name = p.player_name
    AND p.club_id = c.club_id

INNER JOIN seasons AS s
    ON cps.season_id = s.season_id;

SELECT* 
FROM player_stats

SELECT
    COUNT(*) AS total_stat_records,
    COUNT(DISTINCT player_id) AS unique_players,
    COUNT(DISTINCT club_id) AS clubs_represented,
    COUNT(DISTINCT season_id) AS seasons_represented
FROM player_stats;

SELECT
    p.player_name,
    p.position,
    c.club_name,
    l.league_name,
    ps.season_id,
    ps.appearances,
    ps.goals,
    ps.assists,
    ps.expected_goals
FROM player_stats AS ps

INNER JOIN players AS p
    ON ps.player_id = p.player_id

INNER JOIN clubs AS c
    ON ps.club_id = c.club_id

INNER JOIN leagues AS l
    ON c.league_id = l.league_id

ORDER BY ps.goals DESC NULLS LAST;

-- club, league, stats, season 

SELECT *
FROM leagues

SELECT * 
FROM clubs

SELECT *
FROM players

SELECT* 
FROM player_stats

SELECT * 
FROM seasons

SELECT ps.club_id,
		c.club_name,		
		l.league_name,
		SUM(goals) AS "Total goals",
		SUM(assists) AS "Total Assists",
		SUM(goals) + SUM(assists) AS "Goal Contributions"
FROM player_stats AS ps 
INNER JOIN clubs AS c ON ps.club_id=c.club_id
INNER JOIN leagues AS l ON c.league_id=l.league_id
WHERE season_id IN ('2025-2026')
GROUP BY (ps.club_id,c.club_name,l.league_name)
HAVING SUM(goals) + SUM(assists) > 20
ORDER BY "Goal Contributions" DESC 
LIMIT 10;

SELECT * 
FROM clubs

SELECT *
FROM players

SELECT* 
FROM player_stats

SELECT P.position,
		COUNT(DISTINCT p.player_id) AS "Total players",
		SUM(goals) AS "Total goals",
		SUM(assists) AS "Total Assists",
		SUM(goals) + SUM(assists) AS "Goal Contributions"
FROM players AS p 
INNER JOIN player_stats AS ps ON p.player_id=ps.player_id
INNER JOIN clubs AS c ON ps.club_id=c.club_id
WHERE club_name = 'Bayern Munich'
AND season_id IN ('2025-2026')
GROUP BY p.position
ORDER BY "Goal Contributions" DESC

SELECT  p.player_name,
		SUM(ps.goals) AS "Goals",
		SUM(ps.assists) AS "Assists",
		SUM(goals) + SUM(assists) AS "Goal Contributions"
FROM players AS p 
INNER JOIN player_stats AS ps ON p.player_id=ps.player_id
INNER JOIN clubs AS c ON ps.club_id=c.club_id
WHERE club_name = 'Bayern Munich'
AND position = 'Forward'
AND season_id IN ('2025-2026')
GROUP BY p.player_name
ORDER BY "Goal Contributions" DESC


SELECT  p.player_name,
		p.position,
		ps.goals,
		ps.assists,
		(goals + assists) AS "Goal Contributions"
FROM players AS p 
INNER JOIN player_stats AS ps ON p.player_id=ps.player_id
INNER JOIN clubs AS c ON ps.club_id=c.club_id
WHERE c.club_name = 'Bayern Munich'
AND position = 'Forward'
AND season_id IN ('2025-2026')
ORDER BY "Goal Contributions" DESC

SELECT  p.player_name,
		p.position,
		p.age,
		ps.goals,
		ps.assists,
		ps.minutes_played,
		(ps.goals + ps.assists) AS "Goal Contributions",
		ROUND((ps.goals + ps.assists)*90.0/ NULLIF(ps.minutes_played,0),2) AS "Goal contribution per 90"
FROM players AS p 
INNER JOIN player_stats AS ps ON p.player_id=ps.player_id
INNER JOIN clubs AS c ON ps.club_id=c.club_id
WHERE c.club_name = 'Bayern Munich'
AND position = 'Forward'
AND season_id IN ('2025-2026')
ORDER BY "Goal contribution per 90" DESC





		


		
		



