# European Football Data Integration & Analysis

## Project Overview

This project demonstrates an end-to-end data integration and analysis workflow using football data from Europe's five major leagues during the 2025–2026 season.

The project focuses on collecting, cleaning, organizing, validating, and analyzing football data using Python, Microsoft Excel And PostgreSQL.

The dataset covers:

- **5 European football leagues:** Premier League, La Liga, Bundesliga, Serie A, and Ligue 1.
- **25 football clubs:** Five selected clubs from each league.
- **125 targeted player records:** Five players selected per club, subject to data availability and validation.
- **Player performance statistics:** Including goals, assists, appearances, minutes played, and other performance indicators.

## Project Objectives

1. Extract football data from FotMob using Python.
2. Clean and standardize datasets using Microsoft Excel.
3. Design a relational database in PostgreSQL.
4. Load and integrate data using SQL and relational joins.
5. Validate data accuracy, completeness, and consistency.
6. Analyze player and club performance using SQL queries.
7. Communicate findings through documented analysis and business-oriented insights.

## Technologies Used

| Technology | Purpose |

| Python | Data extraction and preprocessing |
| Microsoft Excel | Data cleaning and standardization |
| PostgreSQL | Relational database management |
| SQL | Data integration, validation, and analysis |
| VS Code | Script development and project organization |
| GitHub | Version control and portfolio presentation |

## Database Structure

The project uses five core relational tables:

- `leagues` — European football league information.
- `clubs` — Club information and league associations.
- `players` — Player profiles and club associations.
- `seasons` — Football season information.
- `player_stats` — Player performance statistics.

### Entity Relationship Diagram

The following diagram illustrates the relational database structure used to integrate league, club, player, season, and performance data.

![Database Entity Relationship Diagram](docs/Database_erd.png)

These tables support relational joins, data validation, and cross-club performance analysis.


## Data Collection & Extraction Method

### Data Source

Football data was collected from FotMob, focusing on the 2025–2026 season across five major European leagues.

Python scripts were developed to retrieve club information, player profiles, and player performance statistics.

### Python Extraction Workflow

The data collection process consisted of five primary components:

**1. Club Identification — `discover_club_ids.py`**

- Identified and verified FotMob club IDs for the 25 selected football clubs.
- Matched club names against FotMob records.
- Generated `verified_clubs.csv` for subsequent extraction.

**2. Player Statistics Extraction — `extract_all_clubs.py`**

- Retrieved player information from the selected clubs.
- Checked historical club membership for the target season.
- Targeted five players per club across different playing positions.
- Extracted available player performance statistics.
- Recorded extraction errors, coverage information, and data-quality issues.
- Exported player statistics into a consolidated dataset.

**3. Club Metadata Extraction — `extract_club_details(2).py`**

- Retrieved available club metadata.
- Prepared club-level information for integration into the database.
- Preserved missing values where reliable information could not be verified.

**4. Player Biographical Data — `extract_player_bio.py`**

- Retrieved player biographical information, including nationality and date of birth.
- Prepared player-level attributes for database integration.

**5. Position Standardization — `merge_player_positions.py`**

- Combined player biographical information with position data.
- Standardized position labels for consistency.
- Identified unmatched player records for review.

### Data Quality Considerations

Several validation measures were incorporated into the extraction process:

- Historical club membership checks to reduce incorrect player-to-club associations.
- Position-based player selection to improve representation across playing roles.
- Missing-value handling rather than inventing unavailable statistics.
- Error logging and extraction coverage reporting.
- Identification of estimated statistics derived from available source values.

### Reproducibility Note

The Python scripts are preserved from their original development process. The repository was reorganized for GitHub publication, and some original file paths may differ from the published directory structure.

As a result, users may need to adjust local input and output paths before executing the scripts.

The repository preserves the original extraction logic and supporting files to document the project's development methodology.



## Data Cleaning & Transformation

### Microsoft Excel

Microsoft Excel was used during the data preparation stage to inspect, clean, and standardize extracted football datasets before loading them into PostgreSQL.

The cleaning workflow focused on:

- Reviewing missing and incomplete values.
- Checking player and club identifiers for consistency.
- Standardizing data formats and column structures.
- Identifying potential duplicate records.
- Preparing CSV files for database import.

### PostgreSQL ETL Workflow

The project followed an Extract, Transform, Load (ETL) approach to integrate football data into a relational database.

**Extract**

Python scripts collected player statistics, club metadata, and player biographical information from FotMob.

**Transform**

Extracted datasets were reviewed and prepared using Excel and SQL. The transformation process focused on consistent identifiers, appropriate data types, and compatibility with the relational database schema.

**Load**

The prepared datasets were loaded into PostgreSQL, using staging tables and SQL transformations to populate the five core relational tables:

- `leagues`
- `clubs`
- `players`
- `seasons`
- `player_stats`

### Data Validation

SQL validation queries were developed to assess the integrity and completeness of the imported data.

Validation areas included:

- Checking for duplicate records.
- Identifying missing or null values.
- Verifying relationships between tables.
- Checking referential integrity.
- Reviewing player and club record counts.
- Identifying potential inconsistencies in performance statistics.

The validation process helped identify data-quality concerns before analytical queries were performed.

### SQL Project Files

| File | Purpose |
|---|---|
| `01_create_tables.sql` | Defines the database tables and relational structure |
| `02_load_data.sql` | Loads and transforms data into the database |
| `03_data_validation.sql` | Performs data-quality and integrity checks |
| `04_data_analysis.sql` | Contains analytical queries exploring football performance |




## SQL Analysis

SQL queries were developed to explore player performance, compare sampled club performance, and evaluate attacking contributions during the 2025–2026 season.

### Analytical Questions

| No. | Analytical Question | Analytical Approach |
|---|---|---|
| 1 | Which 10 clubs recorded the highest goal contributions among sampled players? | Multi-table joins, aggregation, filtering, and ranking |
| 2 | Which playing positions contributed the most goals and assists among Bayern Munich's sampled players? | Positional grouping and aggregation |
| 3 | Which sampled Bayern Munich forwards recorded the highest total goal contributions? | Player-level aggregation and ranking |
| 4 | How do individual Bayern Munich forwards compare in goals and assists? | Row-level calculations and filtering |
| 5 | Which sampled Bayern Munich forwards were most productive relative to their playing time? | Performance normalization per 90 minutes |

### Performance Metrics

**Goal Contributions**

Goal Contributions = Goals + Assists

This metric measures a player's direct contribution to attacking output.

**Goal Contributions per 90 Minutes**

Goal Contributions per 90 = ((Goals + Assists) × 90) / Minutes Played

This metric normalizes attacking output relative to playing time, allowing for more meaningful comparisons between players with different minutes played.

### SQL Skills Demonstrated

- Multi-table `INNER JOIN` operations.
- Aggregate functions, including `SUM()` and `COUNT()`.
- Data grouping using `GROUP BY`.
- Aggregate filtering using `HAVING`.
- Conditional filtering using `WHERE`.
- Ranking and sorting using `ORDER BY` and `LIMIT`.
- Calculated performance metrics.
- Division-by-zero prevention using `NULLIF()`.
- Numerical precision using `ROUND()`.
- Season-specific performance analysis.

### Analytical Limitations

The analysis represents selected players from each club rather than complete club rosters. Therefore, club-level aggregates should not be interpreted as official full-team performance statistics.

Player selection, positional representation, playing time, and source data availability may influence the results.

The analysis demonstrates relational data integration and comparative performance evaluation within the sampled dataset.






## Key Findings & Insights

### 1. Club-Level Attacking Performance

Bayern Munich ranked first among the sampled clubs with 82 goal contributions, consisting of 54 goals and 28 assists.

Inter Milan ranked second with 53 goal contributions, followed by Manchester City and Barcelona, both with 48.

Bayern Munich recorded approximately 54.7% more goal contributions than the second-ranked club, demonstrating a substantial difference in attacking output within the selected player sample.

| Club | Goals | Assists | Goal Contributions |
|---|---:|---:|---:|
| Bayern Munich | 54 | 28 | 82 |
| Inter Milan | 38 | 15 | 53 |
| Manchester City | 34 | 14 | 48 |
| Barcelona | 31 | 17 | 48 |
| Chelsea | 30 | 13 | 43 |

These results could provide an initial reference for identifying high-performing attacking players for further scouting and recruitment analysis.

![Club Goal Contributions](screenshots/01_club_goal_contributions.png)



### 2. Positional Contribution Analysis

Further analysis of Bayern Munich revealed that its sampled forwards accounted for 70 of the club's 82 recorded goal contributions, representing approximately 85.4% of the total.

| Position | Sampled Players | Goal Contributions | Percentage |
|---|---:|---:|---:|
| Forward | 2 | 70 | 85.4% |
| Midfielder | 1 | 10 | 12.2% |
| Defender | 1 | 2 | 2.4% |
| Goalkeeper | 1 | NULL | N/A |

This indicates that recorded attacking output was heavily concentrated among the two sampled forwards.

However, positional responsibilities and unequal positional representation must be considered when interpreting these results. Goalkeeper statistics were unavailable for these metrics and were not treated as zero.

![Bayern Munich Positional Analysis](screenshots/02_bayern_positional_analysis.png)

### 3. Individual Player Performance

A deeper analysis compared Harry Kane and Luis Díaz using both total goal contributions and goal contributions per 90 minutes.

| Metric | Harry Kane | Luis Díaz |
|---|---:|---:|
| Goals | 36 | 15 |
| Assists | 5 | 14 |
| Minutes Played | 2,382 | 2,450 |
| Goal Contributions | 41 | 29 |
| Goal Contributions per 90 | 1.55 | 1.07 |

Harry Kane demonstrated greater attacking productivity, recording 41 total goal contributions despite playing 68 fewer minutes than Luis Díaz.

Luis Díaz, however, recorded 14 assists compared with Kane's five, demonstrating a different attacking contribution profile.

Normalizing performance per 90 minutes provided additional context by accounting for differences in playing time rather than relying exclusively on total contributions.

From a recruitment perspective, Kane's recorded performance demonstrates stronger goal-scoring output, while Díaz's assist totals suggest that he may warrant further evaluation for his creative contributions.

![Player Performance Comparison](screenshots/03_player_performance_comparison.png)

### 4. Analytical Recommendations

Based on the findings, a football recruitment or performance analysis department could consider:

- Using normalized performance metrics alongside raw totals when comparing players.
- Evaluating players according to their positional responsibilities.
- Investigating clubs with high-performing sampled players for potential scouting opportunities.
- Expanding the dataset to include complete club rosters and multiple seasons.
- Incorporating additional metrics such as expected goals, expected assists, and chances created before making recruitment decisions.

### Conclusion

The analysis demonstrates how relational databases and SQL can transform raw football statistics into meaningful performance insights.

Through aggregation, relational joins, positional segmentation, and performance normalization, the project progressed from broad club-level comparisons to individual player evaluation.

The findings are exploratory and represent sampled players rather than complete club rosters. They should support further investigation rather than serve as definitive assessments of club or player quality.





## Challenges, Solutions & Lessons Learned

### 1. Historical Player-to-Club Associations

**Challenge:** Current club squad information does not necessarily reflect player membership during the historical season being analyzed. Player transfers can introduce incorrect relationships between players and clubs.

**Solution:** Historical club membership checks were incorporated into the Python extraction process to verify player associations for the 2025–2026 season.

**Lesson Learned:** Data must be validated within the appropriate historical context rather than relying solely on current source information.

### 2. Inconsistent and Missing Statistics

**Challenge:** Available performance statistics varied between players and playing positions. Certain statistics were unavailable, particularly for goalkeepers.

**Solution:** Missing values were preserved where reliable information could not be obtained. Data-quality reporting was incorporated into the extraction process to identify incomplete records.

**Lesson Learned:** Missing data should not automatically be replaced with zero. Understanding the difference between unavailable information and an actual zero value is essential for accurate analysis.

### 3. Derived Performance Statistics

**Challenge:** Some underlying statistics, such as total attempted passes, dribbles, and duels, were not always directly available.

**Solution:** Where appropriate, attempted totals were estimated using available successful-action counts and success percentages.

**Lesson Learned:** Derived statistics can introduce rounding discrepancies and should be distinguished from directly reported source values.

### 4. Integrating Multiple Datasets

**Challenge:** Player statistics, player biographical information, and club metadata were collected separately and required integration into a consistent relational structure.

**Solution:** Unique identifiers, staging tables, SQL transformations, and relational joins were used to connect the datasets within PostgreSQL.

**Lesson Learned:** Consistent identifiers and relational database design are fundamental to reliable data integration.

### 5. Comparing Players with Different Playing Times

**Challenge:** Comparing players exclusively through total goals and assists does not account for differences in minutes played.

**Solution:** Goal contributions per 90 minutes were calculated using SQL to normalize attacking performance relative to playing time.

**Lesson Learned:** Selecting appropriate performance metrics is just as important as writing technically correct queries.

### 6. Sampling and Representativeness

**Challenge:** The project targeted five players per club rather than complete club rosters, limiting the representativeness of club-level comparisons.

**Solution:** Analytical findings were explicitly described as sampled-player results rather than official full-club statistics.

**Lesson Learned:** Analysts must communicate dataset limitations to prevent stakeholders from drawing unsupported conclusions.

### 7. Data Extraction Development and Testing

**Challenge:** Retrieving historical football statistics required understanding FotMob's data structures, identifying relevant fields, and testing extraction methods.

**Solution:** Exploratory Python scripts were developed to inspect API responses, verify club identifiers, investigate historical player records, and test statistical transformations before consolidating the extraction workflow.

These exploratory scripts are preserved in the `development_history` directory.

**Lesson Learned:** Complex data integration workflows benefit from incremental testing, debugging, validation, and documentation.

## Future Improvements

- Expand data collection to include complete club rosters.
- Incorporate multiple football seasons for historical trend analysis.
- Improve historical player discovery beyond current squad listings.
- Automate additional data-cleaning and validation processes.
- Develop a configurable extraction and loading pipeline.
- Create interactive dashboards using business intelligence tools.
- Expand analytical queries to support more comprehensive recruitment and performance evaluations.




## Repository Structure

| Directory / File | Description |
|---|---|
| `data/raw/` | Original extracted datasets |
| `data/cleaned/` | Cleaned and standardized datasets prepared for PostgreSQL |
| `python/` | Primary Python extraction and transformation scripts |
| `python/input/` | Supporting club identifiers, player identifiers, and position datasets |
| `sql/` | Database creation, data loading, validation, and analytical queries |
| `development_history/python/` | Exploratory Python scripts and extraction testing |
| `development_history/sql/` | Original SQL development and experimentation |
| `docs/` | Entity Relationship Diagram and development journal |
| `screenshots/` | SQL query results and supporting analytical evidence |
| `.gitignore` | Git file exclusion configuration |
| `requirements.txt` | External Python dependencies |
| `README.md` | Project methodology, findings, and documentation |
## Project Execution Guide

### Prerequisites

- Python 3
- PostgreSQL
- pgAdmin or another PostgreSQL client
- Microsoft Excel or equivalent spreadsheet software
- Required Python libraries

### Python Dependencies

Install the required external Python libraries using:

```bash
pip install -r requirements.txt
```

### Data Extraction and Preparation

The Python extraction workflow follows these general stages:

1. Identify and verify the selected football clubs.
2. Extract historical player performance statistics.
3. Retrieve club metadata.
4. Extract player biographical information.
5. Merge and standardize player positions.
6. Review and clean the extracted datasets before database integration.

### Database Setup and Analysis

Create a PostgreSQL database and execute the SQL scripts in the following order:

| Execution Order | SQL Script | Purpose |
|---|---|---|
| 1 | `01_create_tables.sql` | Create the relational database structure |
| 2 | `02_load_data.sql` | Load and integrate the prepared datasets |
| 3 | `03_data_validation.sql` | Validate database integrity and data quality |
| 4 | `04_data_analysis.sql` | Perform analytical queries and generate insights |

### Execution and Reproducibility Notice

The repository was reorganized for GitHub publication to improve accessibility, documentation, and navigation.

Original development scripts have been preserved. Local file paths referenced within the Python and SQL scripts may differ from the published repository structure.

Before executing the scripts, users should verify and adjust input paths, output paths, working directories, and database configurations as necessary.

The included datasets and screenshots document the original project's analytical workflow and results. Re-extracting data from the external source may produce different results due to source updates or changes in data availability.
