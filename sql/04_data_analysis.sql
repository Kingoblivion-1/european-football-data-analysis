-- 04_data_analysis.sql
-- Queries from the Week 4 European Football analysis.
-- Results represent sampled players (five per selected club), NOT full club rosters.
-- All analysis refers to the 2025–2026 season.

-- 01 — Top 10 clubs by sampled goal contributions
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

-- 02 — Bayern Munich contributions by position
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
ORDER BY "Goal Contributions" DESC;

-- 03 — Bayern Munich forward contributions, aggregated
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
ORDER BY "Goal Contributions" DESC;

-- 04 — Bayern Munich forwards, row-level contributions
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
ORDER BY "Goal Contributions" DESC;

-- 05 — Bayern Munich forward contributions per 90 minutes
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
ORDER BY "Goal contribution per 90" DESC;

