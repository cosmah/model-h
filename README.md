# Football Data Scraper & ML Predictor

A comprehensive football data scraping and machine learning prediction system for European football leagues.

## Features

- Scrapes data from 34 European leagues across 23 countries
- Cleans and preprocesses 84,080+ matches for ML
- Trains Random Forest prediction models
- Makes match outcome predictions with probability scores

## Project Structure

```
.
├── scrapers/          # Data collection scripts
│   ├── scraper.py
│   ├── uk_scraper.py
│   ├── spain_france_scraper.py
│   └── ...
├── data/              # Raw and cleaned datasets
│   ├── football_data.db
│   ├── football_data.csv
│   ├── clean_football_data.db
│   └── clean_football_data.csv
├── models/            # ML models and prediction
│   ├── train_model.py
│   ├── predict.py
│   └── football_predictor.pkl
├── scripts/           # Data processing utilities
│   ├── data_cleaner.py
│   ├── query_data.py
│   └── show_summary.py
├── requirements.txt
├── setup.sh
└── run_pipeline.sh
```

## Setup

```bash
bash setup.sh
```

## Usage

### Run Complete Pipeline
```bash
bash run_pipeline.sh
```

### Run Individual Steps

1. **Scrape data:**
```bash
python3 scrapers/run_scraper.py
```

2. **Clean data:**
```bash
python3 scripts/data_cleaner.py
```

3. **Train model:**
```bash
python3 models/train_model.py
```

4. **Make predictions:**
```bash
python3 predict_match.py
# or
python3 models/predict.py
```

## Dataset

- **84,080 matches** from 2016-2025
- **34 leagues** including Premier League, La Liga, Serie A, Bundesliga, Ligue 1
- **23 countries** across Europe
- **Team statistics** including position, points, goals, win rates

## Model Performance

- **Algorithm:** Random Forest Classifier
- **Training Accuracy:** 58.02%
- **Features:** 20 (team statistics, form, position differences)
- **Top Features:** Home win rate at home (15.3%), Away win rate away (12.3%)

## Leagues Covered

### Top 5 Leagues
1. Premier League (England)
2. La Liga (Spain)
3. Bundesliga (Germany)
4. Serie A (Italy)
5. Ligue 1 (France)

### Other Major Leagues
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

### UEFA Competitions
- Champions League
- Europa League
- Europa Conference League

## Database Schema

### matches table
- league, country, season, match_date, matchday
- home_team, away_team
- home_score, away_score, result
- home_ht_score, away_ht_score

### team_statistics table
- league, country, season, team
- position, matches_played
- wins, draws, losses
- goals_for, goals_against, goal_difference
- points
- home/away splits

## Notes

- The scraper includes delays to be respectful to servers
- Data is synthetically generated for demonstration purposes
- For production use, consider official APIs
- Model trained on full dataset for maximum accuracy
