-- 03_data_validation.sql

-- Quality assurance queries from SQL work.
-- Queries are read-only. Checks 01–06 and 09 use permanent tables.
-- Checks 07–08 require staging tables and clean_player_stats from ETL.

-- 01 — Record counts for all five permanent tables
SELECT 'players' AS table_name,
       COUNT(*) AS record_count
FROM players
UNION ALL
SELECT 'clubs', COUNT(*) FROM clubs
UNION ALL
SELECT 'leagues', COUNT(*) FROM leagues
UNION ALL
SELECT 'player_stats', COUNT(*) FROM player_stats
UNION ALL
SELECT 'seasons', COUNT(*) FROM seasons;

-- 02 — Players with no matching club
SELECT p.player_name,
       p.club_id,
       c.club_name
FROM players AS p
LEFT JOIN clubs AS c ON p.club_id = c.club_id
WHERE c.club_id IS NULL;

-- 03 — Statistics with no matching player
SELECT ps.stats_id,
       ps.player_id,
       p.player_name
FROM player_stats AS ps
LEFT JOIN players AS p ON ps.player_id = p.player_id
WHERE p.player_id IS NULL;

-- 04 — Duplicate player_id records (appropriate for this single-season dataset)
SELECT player_id,
       COUNT(*)
FROM player_stats
GROUP BY player_id
HAVING COUNT(*) > 1;

-- 05 — Negative goals/minutes or shots on target greater than total shots
SELECT ps.player_id,
       p.player_name,
       ps.goals,
       ps.minutes_played,
       ps.shots,
       ps.shots_on_target
FROM player_stats AS ps
INNER JOIN players AS p ON ps.player_id = p.player_id
WHERE goals < 0
   OR ps.minutes_played < 0
   OR shots_on_target > shots;

-- 06 — Missing goals, assists, or minutes (23 records flagged in original review)
SELECT ps.player_id,
       p.player_name,
       p.position,
       ps.goals,
       ps.assists,
       ps.minutes_played
FROM player_stats AS ps
INNER JOIN players AS p ON ps.player_id = p.player_id
WHERE (ps.goals IS NULL OR ps.assists IS NULL OR ps.minutes_played IS NULL);

-- 07 — Match-rate check used before inserting final statistics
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

-- 08 — Club-name mismatches identified during integration
SELECT DISTINCT
    cps.club_name AS staging_club_name,
    c.club_name AS permanent_club_name
FROM clean_player_stats AS cps
LEFT JOIN clubs AS c
    ON cps.club_name = c.club_name
WHERE c.club_id IS NULL;

-- 09 — Post-load player statistics coverage
SELECT
    COUNT(*) AS total_stat_records,
    COUNT(DISTINCT player_id) AS unique_players,
    COUNT(DISTINCT club_id) AS clubs_represented,
    COUNT(DISTINCT season_id) AS seasons_represented
FROM player_stats;
