# European Football Data Integration & Analysis — Development Journal

## Project Background

This project was developed as part of my independent SQL and data analytics career development roadmap.

The initial objective was to strengthen my understanding of relational databases, SQL joins, data integration, and analytical queries. Rather than relying exclusively on an existing prepared dataset, I expanded the project to include data extraction, cleaning, transformation, database design, validation, and analysis.

## Stage 1 — Project Planning

- Defined the project scope around Europe's five major football leagues.
- Selected five clubs from each league.
- Established a target of five players per club.
- Identified the required player, club, league, season, and performance attributes.
- Planned a relational database structure to support analytical queries.

## Stage 2 — Data Source Exploration

- Investigated FotMob as a potential data source.
- Explored API responses and nested data structures.
- Tested individual player and club identifiers.
- Investigated historical season information.
- Examined available performance statistics across different playing positions.

Multiple exploratory Python scripts were developed during this stage and are preserved in the `development_history/python/` directory.

## Stage 3 — Python Data Extraction

- Developed scripts to identify and verify club IDs.
- Progressed from individual-player extraction to club-level batch extraction.
- Expanded the extraction process across 25 selected clubs.
- Implemented historical player-to-club membership checks.
- Incorporated error logging and data-quality reporting.
- Extracted player biographical information and club metadata.
- Standardized player position information.

This stage demonstrated the importance of incremental testing when developing a larger data extraction workflow.

## Stage 4 — Data Cleaning and Preparation

- Reviewed extracted datasets using Microsoft Excel.
- Investigated missing and inconsistent values.
- Prepared datasets for relational database integration.
- Standardized relevant attributes and identifiers.
- Preserved unavailable information rather than introducing unsupported values.

## Stage 5 — PostgreSQL Database Development

- Developed a relational database consisting of five permanent tables.
- Established relationships between leagues, clubs, players, seasons, and player statistics.
- Used staging tables to support data integration.
- Developed SQL scripts for database creation, data loading, and validation.
- Created an Entity Relationship Diagram to document the database structure.

## Stage 6 — SQL Analysis

Developed analytical queries to investigate:

- Club-level goal contributions among sampled players.
- Positional contributions within Bayern Munich.
- Individual forward performance.
- Total goals and assists.
- Goal contributions normalized per 90 minutes.

The analysis progressed from broad club comparisons to more detailed individual player evaluations.

## Stage 7 — Analytical Findings

The analysis identified several notable results:

- Bayern Munich led the sampled clubs with 82 goal contributions.
- Bayern Munich's sampled forwards accounted for approximately 85.4% of its recorded goal contributions.
- Harry Kane recorded 41 goal contributions compared with Luis Díaz's 29.
- Harry Kane recorded 1.55 goal contributions per 90 minutes compared with Luis Díaz's 1.07.
- Luis Díaz recorded more assists despite having fewer total goal contributions.

These findings demonstrated the value of combining aggregation, segmentation, and normalized performance metrics.

## Stage 8 — Documentation and Portfolio Preparation

- Organized the primary Python extraction scripts.
- Preserved exploratory scripts as development history.
- Organized SQL scripts according to their execution purpose.
- Prepared supporting datasets and analytical screenshots.
- Documented the database structure using an ERD.
- Created a Python dependency file.
- Documented analytical findings, methodology, and limitations.
- Reorganized the project for GitHub publication.

## Skills Developed

### SQL and Database Development

- Relational database design
- Primary and foreign key relationships
- Staging tables
- Multi-table joins
- Data aggregation
- Conditional filtering
- Calculated metrics
- Data validation
- ETL workflows

### Python and Data Preparation

- API data extraction
- JSON data exploration
- CSV processing
- Batch data extraction
- Error handling
- Data transformation
- Historical data verification

### Data Analytics

- Exploratory data analysis
- Comparative performance analysis
- Data-quality assessment
- Performance normalization
- Analytical storytelling
- Communicating findings and limitations

## Personal Reflection

This project expanded my understanding of the complete data lifecycle beyond writing SQL queries.

I gained practical experience working with externally sourced data, investigating inconsistencies, integrating multiple datasets, designing relational structures, and translating analytical results into meaningful insights.

One of the most important lessons was that reliable analysis depends on the quality, structure, and context of the underlying data.

The project establishes a foundation for future work involving business intelligence, advanced analytics, automated data pipelines, and data engineering.