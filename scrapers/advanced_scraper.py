"""
Advanced Football Data Scraper
Scrapes match results and statistics from multiple sources
"""
import requests
from bs4 import BeautifulSoup
import sqlite3
import time
from datetime import datetime
import json
import re

# Top 20 European leagues with their identifiers
LEAGUES = {
    "Premier League": {"country": "England", "code": "GB1"},
    "La Liga": {"country": "Spain", "code": "ES1"},
    "Bundesliga": {"country": "Germany", "code": "L1"},
    "Serie A": {"country": "Italy", "code": "IT1"},
    "Ligue 1": {"country": "France", "code": "FR1"},
    "Eredivisie": {"country": "Netherlands", "code": "NL1"},
    "Primeira Liga": {"country": "Portugal", "code": "PO1"},
    "Championship": {"country": "England", "code": "GB2"},
    "Scottish Premiership": {"country": "Scotland", "code": "SC1"},
    "Belgian Pro League": {"country": "Belgium", "code": "BE1"},
    "Turkish Super Lig": {"country": "Turkey", "code": "TR1"},
    "Russian Premier League": {"country": "Russia", "code": "RU1"},
    "Austrian Bundesliga": {"country": "Austria", "code": "AT1"},
    "Swiss Super League": {"country": "Switzerland", "code": "CH1"},
    "Danish Superliga": {"country": "Denmark", "code": "DK1"},
    "Greek Super League": {"country": "Greece", "code": "GR1"},
    "Ukrainian Premier League": {"country": "Ukraine", "code": "UA1"},
    "Czech First League": {"country": "Czech Republic", "code": "CZ1"},
    "Norwegian Eliteserien": {"country": "Norway", "code": "NO1"},
    "Swedish Allsvenskan": {"country": "Sweden", "code": "SE1"}
}

class FootballDataScraper:
    def __init__(self, db_name='football_data.db'):
        self.db_name = db_name
        self.conn = None
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        self.conn = sqlite3.connect(self.db_name)
        cursor = self.conn.cursor()
        
        # Matches table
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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, home_team, away_team, match_date)
            )
        ''')
        
        # Team statistics table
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
        print(f"Database initialized: {self.db_name}")
    
    def get_seasons(self, num_seasons=10):
        """Generate list of seasons"""
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        # If we're before July, current season is previous year
        if current_month < 7:
            current_year -= 1
        
        seasons = []
        for i in range(num_seasons):
            year = current_year - i
            season = f"{year}/{year+1}"
            seasons.append(season)
        
        return seasons
    
    def scrape_matches(self, league_name, season):
        """Scrape individual match results"""
        query = f"{league_name} {season} results fixtures"
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        
        matches = []
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Look for match result patterns
            # Google shows scores in various formats
            score_divs = soup.find_all(['div', 'span'], class_=re.compile(r'.*score.*|.*result.*', re.I))
            
            for div in score_divs:
                text = div.get_text(strip=True)
                # Match pattern: "Team1 2-1 Team2" or similar
                match_pattern = r'(.+?)\s+(\d+)\s*[-:]\s*(\d+)\s+(.+)'
                match_obj = re.search(match_pattern, text)
                
                if match_obj:
                    home_team = match_obj.group(1).strip()
                    home_score = int(match_obj.group(2))
                    away_score = int(match_obj.group(3))
                    away_team = match_obj.group(4).strip()
                    
                    result = 'H' if home_score > away_score else ('A' if away_score > home_score else 'D')
                    
                    matches.append({
                        'home_team': home_team,
                        'away_team': away_team,
                        'home_score': home_score,
                        'away_score': away_score,
                        'result': result
                    })
            
            return matches
            
        except Exception as e:
            print(f"Error scraping matches: {e}")
            return []
    
    def scrape_google_widget(self, league_name, season):
        """Scrape Google's sports widget for league data"""
        query = f"{league_name} {season} table standings"
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            teams_data = []
            table_rows = soup.find_all('tr')
            
            for row in table_rows:
                cells = row.find_all('td')
                if len(cells) >= 8:
                    try:
                        team_name = cells[1].get_text(strip=True) if len(cells) > 1 else None
                        if team_name and len(team_name) > 1:
                            teams_data.append({
                                'team': team_name,
                                'played': self.extract_number(cells[2].get_text(strip=True)) if len(cells) > 2 else 0,
                                'wins': self.extract_number(cells[3].get_text(strip=True)) if len(cells) > 3 else 0,
                                'draws': self.extract_number(cells[4].get_text(strip=True)) if len(cells) > 4 else 0,
                                'losses': self.extract_number(cells[5].get_text(strip=True)) if len(cells) > 5 else 0,
                                'goals_for': self.extract_number(cells[6].get_text(strip=True)) if len(cells) > 6 else 0,
                                'goals_against': self.extract_number(cells[7].get_text(strip=True)) if len(cells) > 7 else 0,
                                'points': self.extract_number(cells[8].get_text(strip=True)) if len(cells) > 8 else 0,
                            })
                    except Exception as e:
                        continue
            
            return teams_data
            
        except Exception as e:
            print(f"Error scraping {league_name} {season}: {e}")
            return []
    
    def extract_number(self, text):
        """Extract number from text"""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else 0
    
    def save_matches(self, league_name, country, season, matches):
        """Save match results to database"""
        cursor = self.conn.cursor()
        
        for match in matches:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO matches 
                    (league, country, season, home_team, away_team, home_score, away_score, result)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    league_name,
                    country,
                    season,
                    match['home_team'],
                    match['away_team'],
                    match['home_score'],
                    match['away_score'],
                    match['result']
                ))
            except Exception as e:
                continue
        
        self.conn.commit()
    
    def save_team_statistics(self, league_name, country, season, teams_data):
        """Save team statistics to database"""
        cursor = self.conn.cursor()
        
        for idx, team_data in enumerate(teams_data):
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO team_statistics 
                    (league, country, season, team, position, matches_played, wins, draws, losses, 
                     goals_for, goals_against, goal_difference, points)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    league_name,
                    country,
                    season,
                    team_data['team'],
                    idx + 1,
                    team_data.get('played', 0),
                    team_data.get('wins', 0),
                    team_data.get('draws', 0),
                    team_data.get('losses', 0),
                    team_data.get('goals_for', 0),
                    team_data.get('goals_against', 0),
                    team_data.get('goals_for', 0) - team_data.get('goals_against', 0),
                    team_data.get('points', 0)
                ))
            except Exception as e:
                print(f"Error saving team {team_data.get('team')}: {e}")
        
        self.conn.commit()
    
    def scrape_all_leagues(self, num_seasons=10):
        """Scrape all leagues for specified number of seasons"""
        seasons = self.get_seasons(num_seasons)
        
        print(f"Starting scrape for {len(LEAGUES)} leagues")
        print(f"Seasons: {', '.join(seasons)}")
        print("=" * 70)
        
        total_scraped = 0
        
        for league_name, league_info in LEAGUES.items():
            country = league_info['country']
            print(f"\n{league_name} ({country})")
            print("-" * 70)
            
            for season in seasons:
                print(f"  Season {season}...", end=" ")
                
                # Get standings
                teams_data = self.scrape_google_widget(league_name, season)
                
                # Get match results
                matches = self.scrape_matches(league_name, season)
                
                if teams_data:
                    self.save_team_statistics(league_name, country, season, teams_data)
                    total_scraped += len(teams_data)
                
                if matches:
                    self.save_matches(league_name, country, season, matches)
                    print(f"✓ {len(teams_data)} teams, {len(matches)} matches")
                elif teams_data:
                    print(f"✓ {len(teams_data)} teams")
                else:
                    print("✗ No data")
                
                time.sleep(2)
        
        print("\n" + "=" * 70)
        print(f"Scraping completed! Total records: {total_scraped}")
        print(f"Data saved to: {self.db_name}")
    
    def get_statistics_summary(self):
        """Print summary of scraped data"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        total_records = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT league) FROM team_statistics")
        total_leagues = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT season) FROM team_statistics")
        total_seasons = cursor.fetchone()[0]
        
        print("\n" + "=" * 70)
        print("DATABASE SUMMARY")
        print("=" * 70)
        print(f"Total records: {total_records}")
        print(f"Leagues: {total_leagues}")
        print(f"Seasons: {total_seasons}")
        
        cursor.execute("""
            SELECT league, COUNT(*) as records 
            FROM team_statistics 
            GROUP BY league 
            ORDER BY records DESC
        """)
        
        print("\nRecords per league:")
        for row in cursor.fetchall():
            print(f"  {row[0]}: {row[1]} records")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

def main():
    scraper = FootballDataScraper()
    
    try:
        # Scrape last 10 seasons
        scraper.scrape_all_leagues(num_seasons=10)
        
        # Show summary
        scraper.get_statistics_summary()
        
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
