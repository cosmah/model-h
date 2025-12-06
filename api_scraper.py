"""
API-based Football Data Scraper using football-data.org
Free tier: 10 requests/minute, limited competitions
"""
import requests
import sqlite3
import time
from datetime import datetime, timedelta

class FootballAPIClient:
    def __init__(self, api_key=None):
        self.base_url = "https://api.football-data.org/v4"
        self.headers = {
            'X-Auth-Token': api_key if api_key else 'YOUR_API_KEY_HERE'
        }
        self.db_name = 'football_data.db'
        self.conn = None
        self.init_database()
    
    def init_database(self):
        """Initialize database"""
        self.conn = sqlite3.connect(self.db_name)
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                league TEXT NOT NULL,
                country TEXT NOT NULL,
                season TEXT NOT NULL,
                match_date TEXT,
                matchday INTEGER,
                home_team TEXT NOT NULL,
                away_team TEXT NOT NULL,
                home_score INTEGER,
                away_score INTEGER,
                result TEXT,
                home_ht_score INTEGER,
                away_ht_score INTEGER,
                home_shots INTEGER,
                away_shots INTEGER,
                home_shots_on_target INTEGER,
                away_shots_on_target INTEGER,
                home_corners INTEGER,
                away_corners INTEGER,
                home_fouls INTEGER,
                away_fouls INTEGER,
                home_possession INTEGER,
                away_possession INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, home_team, away_team, match_date)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team_statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                league TEXT NOT NULL,
                country TEXT NOT NULL,
                season TEXT NOT NULL,
                team TEXT NOT NULL,
                position INTEGER,
                matches_played INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                draws INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                goals_for INTEGER DEFAULT 0,
                goals_against INTEGER DEFAULT 0,
                goal_difference INTEGER DEFAULT 0,
                points INTEGER DEFAULT 0,
                home_wins INTEGER DEFAULT 0,
                home_draws INTEGER DEFAULT 0,
                home_losses INTEGER DEFAULT 0,
                away_wins INTEGER DEFAULT 0,
                away_draws INTEGER DEFAULT 0,
                away_losses INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, team)
            )
        ''')
        
        self.conn.commit()
    
    def get_competitions(self):
        """Get available competitions"""
        url = f"{self.base_url}/competitions"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching competitions: {e}")
            return None
    
    def get_matches(self, competition_code, season):
        """Get matches for a competition and season"""
        url = f"{self.base_url}/competitions/{competition_code}/matches"
        params = {'season': season}
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching matches: {e}")
            return None
    
    def get_standings(self, competition_code, season):
        """Get standings for a competition and season"""
        url = f"{self.base_url}/competitions/{competition_code}/standings"
        params = {'season': season}
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching standings: {e}")
            return None
    
    def save_match(self, match_data, league, country, season):
        """Save match to database"""
        cursor = self.conn.cursor()
        
        home_team = match_data['homeTeam']['name']
        away_team = match_data['awayTeam']['name']
        
        score = match_data.get('score', {})
        fulltime = score.get('fullTime', {})
        halftime = score.get('halfTime', {})
        
        home_score = fulltime.get('home')
        away_score = fulltime.get('away')
        
        if home_score is not None and away_score is not None:
            if home_score > away_score:
                result = 'H'
            elif away_score > home_score:
                result = 'A'
            else:
                result = 'D'
        else:
            result = None
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO matches 
                (league, country, season, match_date, matchday, home_team, away_team, 
                 home_score, away_score, result, home_ht_score, away_ht_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                league,
                country,
                season,
                match_data.get('utcDate'),
                match_data.get('matchday'),
                home_team,
                away_team,
                home_score,
                away_score,
                result,
                halftime.get('home'),
                halftime.get('away')
            ))
            self.conn.commit()
        except Exception as e:
            print(f"Error saving match: {e}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

# Competition codes for major leagues
COMPETITION_CODES = {
    'PL': 'Premier League',
    'PD': 'La Liga',
    'BL1': 'Bundesliga',
    'SA': 'Serie A',
    'FL1': 'Ligue 1',
    'DED': 'Eredivisie',
    'PPL': 'Primeira Liga',
    'ELC': 'Championship'
}

def main():
    print("=" * 70)
    print("Football Data API Scraper")
    print("=" * 70)
    print("\nNOTE: This requires a free API key from football-data.org")
    print("Sign up at: https://www.football-data.org/client/register")
    print("\nFree tier limitations:")
    print("  - 10 requests per minute")
    print("  - Limited to certain competitions")
    print("  - Last 2-3 seasons only")
    print("=" * 70)
    
    api_key = input("\nEnter your API key (or press Enter to skip): ").strip()
    
    if not api_key:
        print("\nNo API key provided. Exiting.")
        print("For Google scraping, use: python advanced_scraper.py")
        return
    
    client = FootballAPIClient(api_key)
    
    try:
        # Get available competitions
        print("\nFetching available competitions...")
        competitions = client.get_competitions()
        
        if competitions:
            print(f"Found {len(competitions.get('competitions', []))} competitions")
        
    finally:
        client.close()

if __name__ == "__main__":
    main()
