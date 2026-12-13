-- European Football Data Integration & Analysis
-- Final database schema, reconstructed from the project's actual pgAdmin CREATE scripts.


-- 1. Leagues
CREATE TABLE IF NOT EXISTS public.leagues (
    league_id SERIAL NOT NULL,
    league_name VARCHAR(100) NOT NULL,
    league_country VARCHAR(50) NOT NULL,
    CONSTRAINT leagues_pkey PRIMARY KEY (league_id),
    CONSTRAINT leagues_league_name_key UNIQUE (league_name)
);

-- 2. Clubs
CREATE TABLE IF NOT EXISTS public.clubs (
    club_id SERIAL NOT NULL,
    club_name VARCHAR(100) NOT NULL,
    club_city VARCHAR(100),
    club_country VARCHAR(100) NOT NULL,
    league_id INTEGER NOT NULL,
    founded_year INTEGER,
    CONSTRAINT clubs_pkey PRIMARY KEY (club_id),
    CONSTRAINT clubs_club_name_key UNIQUE (club_name),
    CONSTRAINT fk_clubs_leagues FOREIGN KEY (league_id)
        REFERENCES public.leagues (league_id)
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
);

-- 3. Players
CREATE TABLE IF NOT EXISTS public.players (
    player_id SERIAL NOT NULL,
    player_name VARCHAR(150) NOT NULL,
    position VARCHAR(30),
    age INTEGER,
    nationality VARCHAR(50),
    salary INTEGER,
    club_id INTEGER,
    date_of_birth DATE,
    CONSTRAINT players_pkey PRIMARY KEY (player_id),
    CONSTRAINT fk_players_clubs FOREIGN KEY (club_id)
        REFERENCES public.clubs (club_id)
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
);

-- 4. Seasons
CREATE TABLE IF NOT EXISTS public.seasons (
    season_id VARCHAR(9) NOT NULL,
    start_year INTEGER NOT NULL,
    end_year INTEGER NOT NULL,
    CONSTRAINT seasons_pkey PRIMARY KEY (season_id),
    CONSTRAINT chk_season_id CHECK (season_id::TEXT = (start_year || '-' || end_year)),
    CONSTRAINT chk_season_years CHECK (end_year = start_year + 1)
);

-- 5. Player statistics
CREATE TABLE IF NOT EXISTS public.player_stats (
    stats_id SERIAL NOT NULL,
    player_id INTEGER NOT NULL,
    club_id INTEGER NOT NULL,
    season_id VARCHAR(9) NOT NULL,
    appearances INTEGER,
    starts INTEGER,
    minutes_played INTEGER,
    goals INTEGER,
    assists INTEGER,
    shots INTEGER,
    shots_on_target INTEGER,
    expected_goals DOUBLE PRECISION,
    expected_assists DOUBLE PRECISION,
    chances_created INTEGER,
    big_chances_created INTEGER,
    passes_attempted INTEGER,
    successful_passes INTEGER,
    dribbles_attempted INTEGER,
    successful_dribbles INTEGER,
    tackles INTEGER,
    interceptions INTEGER,
    clearances INTEGER,
    blocks INTEGER,
    recoveries INTEGER,
    duels_won INTEGER,
    duels_attempted INTEGER,
    yellow_cards INTEGER,
    red_cards INTEGER,
    clean_sheets INTEGER,
    saves INTEGER,
    CONSTRAINT player_stats_pkey PRIMARY KEY (stats_id),
    CONSTRAINT unique_player_club_season UNIQUE (player_id, club_id, season_id),
    CONSTRAINT fk_stats_clubs FOREIGN KEY (club_id)
        REFERENCES public.clubs (club_id)
        ON UPDATE NO ACTION
        ON DELETE NO ACTION,
    CONSTRAINT fk_stats_players FOREIGN KEY (player_id)
        REFERENCES public.players (player_id)
        ON UPDATE NO ACTION
        ON DELETE NO ACTION,
    CONSTRAINT fk_stats_seasons FOREIGN KEY (season_id)
        REFERENCES public.seasons (season_id)
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
);
