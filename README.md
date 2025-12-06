# European Football Data Scraper

Scrapes historical match results and statistics for the top 20 European football leagues from the last 10 seasons.

## Features

- Scrapes 20 major European leagues
- Collects 10 seasons of historical data
- Stores data in SQLite database
- Exports to CSV/JSON for ML training
- Tracks wins, draws, losses, goals, and points

## Leagues Covered

1. Premier League (England)
2. La Liga (Spain)
3. Bundesliga (Germany)
4. Serie A (Italy)
5. Ligue 1 (France)
6. Eredivisie (Netherlands)
7. Primeira Liga (Portugal)
8. Championship (England)
9. Scottish Premiership (Scotland)
10. Belgian Pro League (Belgium)
11. Turkish Super Lig (Turkey)
12. Russian Premier League (Russia)
13. Austrian Bundesliga (Austria)
14. Swiss Super League (Switzerland)
15. Danish Superliga (Denmark)
16. Greek Super League (Greece)
17. Ukrainian Premier League (Ukraine)
18. Czech First League (Czech Republic)
19. Norwegian Eliteserien (Norway)
20. Swedish Allsvenskan (Sweden)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### 1. Scrape Data

```bash
python advanced_scraper.py
```

This will scrape all leagues for the last 10 seasons and save to `football_data.db`.

### 2. Query and Export Data

```bash
python query_data.py
```

This exports the data to:
- `football_data.csv` - CSV format
- `football_data.json` - JSON format

## Database Schema

### team_statistics table
- league, country, season, team
- position, matches_played
- wins, draws, losses
- goals_for, goals_against, goal_difference
- points
- home/away splits

## Notes

- The scraper includes delays to be respectful to servers
- Google's HTML structure may change, requiring updates
- Some older seasons may have limited data availability
- Consider using official APIs for production use

## For ML Training

The exported CSV/JSON files contain clean, structured data ready for:
- Match outcome prediction
- Team performance analysis
- Goal scoring models
- League position forecasting
