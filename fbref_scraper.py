"""
FBref.com Football Data Scraper
Scrapes comprehensive match and statistics data from FBref
"""
import requests
from bs4 import BeautifulSoup
import sqlite3
import time
from datetime import datetime
import re

class FBrefScraper:
    def __init__(self, db_name='football_data.db'):
        self.db_name = db_name
        self.conn = None
        self.base_url = "https://fbref.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        }
        self.init_database()
    
    # League URLs on FBref
    LEAGUES = {
        'Premier League': {'url': '/en/comps/9', 'country': 'England'},
        'La Liga': {'url': '/en/comps/12', 'country': 'Spain'},
        'Bundesliga': {'url': '/en/comps/20', 'country': 'Germany'},
        'Serie A': {'url': '/en/comps/11', 'country': 'Italy'},
        'Ligue 1': {'url': '/en/comps/13', 'country': 'France'},
    }
    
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
                home_xg REAL,
                away_xg REAL,
                attendance INTEGER,
                venue TEXT,
                referee TEXT,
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
                xg REAL DEFAULT 0,
                xga REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, team)
            )
        ''')
        
        self.conn.commit()
        print(f"Database initialized: {self.db_name}")
    
    def get_page(self, url):
        """Fetch page with retries"""
        for attempt in range(3):
            try:
                response = requests.get(url, headers=self.headers, timeout=30)
                response.raise_for_status()
                return response.text
            except Exception as e:
                if attempt == 2:
                    print(f"Failed to fetch {url}: {e}")
                    return None
                time.sleep(2)
        return None
    
    def scrape_league_season(self, league_name, league_info, season_year):
        """Scrape a specific league season"""
        season = f"{season_year}-{season_year+1}"
        country = league_info['country']
        
        # Build season URL
        url = f"{self.base_url}{league_info['url']}/{season_year}-{season_year+1}"
        
        print(f"  {season}...", end=" ", flush=True)
        
        html = self.get_page(url)
        if not html:
            print("✗ Failed")
            return
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # Find standings table
        standings_table = soup.find('table', {'id': re.compile(r'.*standings.*', re.I)})
        
        teams_saved = 0
        if standings_table:
            teams_saved = self.parse_standings(standings_table, league_name, country, season)
        
        # Find matches/scores table
        matches_table = soup.find('table', {'id': re.compile(r'.*scores.*|.*fixtures.*', re.I)})
        
        matches_saved = 0
        if matches_table:
            matches_saved = self.parse_matches(matches_table, league_name, country, season)
        
        if teams_saved or matches_saved:
            print(f"✓ {teams_saved} teams, {matches_saved} matches")
        else:
            print("✗ No data")
    
    def parse_standings(self, table, league, country, season):
        """Parse standings table"""
        cursor = self.conn.cursor()
        count = 0
        
        rows = table.find('tbody').find_all('tr') if table.find('tbody') else []
        
        for idx, row in enumerate(rows):
            cells = row.find_all(['td', 'th'])
            if len(cells) < 10:
                continue
            
            try:
                team = cells[0].get_text(strip=True)
                if not team or len(team) < 2:
                    continue
                
                mp = self.extract_int(cells[2].get_text(strip=True))
                w = self.extract_int(cells[3].get_text(strip=True))
                d = self.extract_int(cells[4].get_text(strip=True))
                l = self.extract_int(cells[5].get_text(strip=True))
                gf = self.extract_int(cells[6].get_text(strip=True))
                ga = self.extract_int(cells[7].get_text(strip=True))
                gd = self.extract_int(cells[8].get_text(strip=True))
                pts = self.extract_int(cells[9].get_text(strip=True))
                
                cursor.execute('''
                    INSERT OR REPLACE INTO team_statistics 
                    (league, country, season, team, position, matches_played, wins, draws, losses,
                     goals_for, goals_against, goal_difference, points)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (league, country, season, team, idx+1, mp, w, d, l, gf, ga, gd, pts))
                
                count += 1
            except Exception as e:
                continue
        
        self.conn.commit()
        return count
    
    def parse_matches(self, table, league, country, season):
        """Parse matches table"""
        cursor = self.conn.cursor()
        count = 0
        
        rows = table.find('tbody').find_all('tr') if table.find('tbody') else []
        
        for row in rows:
            cells = row.find_all(['td', 'th'])
            if len(cells) < 7:
                continue
            
            try:
                date = cells[1].get_text(strip=True) if len(cells) > 1 else None
                home_team = cells[3].get_text(strip=True) if len(cells) > 3 else None
                away_team = cells[5].get_text(strip=True) if len(cells) > 5 else None
                score = cells[4].get_text(strip=True) if len(cells) > 4 else None
                
                if not home_team or not away_team or not score:
                    continue
                
                # Parse score "2–1" or "2-1"
                score_match = re.search(r'(\d+)[–-](\d+)', score)
                if not score_match:
                    continue
                
                home_score = int(score_match.group(1))
                away_score = int(score_match.group(2))
                
                if home_score > away_score:
                    result = 'H'
                elif away_score > home_score:
                    result = 'A'
                else:
                    result = 'D'
                
                cursor.execute('''
                    INSERT OR IGNORE INTO matches 
                    (league, country, season, match_date, home_team, away_team, 
                     home_score, away_score, result)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (league, country, season, date, home_team, away_team, 
                      home_score, away_score, result))
                
                count += 1
            except Exception as e:
                continue
        
        self.conn.commit()
        return count
    
    def extract_int(self, text):
        """Extract integer from text"""
        match = re.search(r'-?\d+', text)
        return int(match.group()) if match else 0
    
    def scrape_all(self, num_seasons=10):
        """Scrape all leagues"""
        current_year = datetime.now().year
        if datetime.now().month < 7:
            current_year -= 1
        
        print("=" * 70)
        print(f"Scraping {len(self.LEAGUES)} leagues for {num_seasons} seasons")
        print("=" * 70)
        
        for league_name, league_info in self.LEAGUES.items():
            print(f"\n{league_name} ({league_info['country']})")
            print("-" * 70)
            
            for i in range(num_seasons):
                season_year = current_year - i
                self.scrape_league_season(league_name, league_info, season_year)
                time.sleep(3)  # Be respectful
        
        self.print_summary()
    
    def print_summary(self):
        """Print database summary"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        teams = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM matches")
        matches = cursor.fetchone()[0]
        
        print("\n" + "=" * 70)
        print("SCRAPING COMPLETE")
        print("=" * 70)
        print(f"Team statistics: {teams} records")
        print(f"Match results: {matches} matches")
        print(f"Database: {self.db_name}")
        print("=" * 70)
    
    def close(self):
        """Close connection"""
        if self.conn:
            self.conn.close()

def main():
    scraper = FBrefScraper()
    
    try:
        scraper.scrape_all(num_seasons=10)
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
