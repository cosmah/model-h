"""
Free Football API Scraper - No API key required
Uses api-football (RapidAPI) free tier or alternative free sources
"""
import requests
import sqlite3
import time
from datetime import datetime
import json

class FreeFootballScraper:
    def __init__(self):
        self.db_name = 'football_data.db'
        self.conn = None
        # Using a free, no-auth-required API
        self.base_url = "https://api.openligadb.de"
        self.init_database()
    
    # German leagues available on OpenLigaDB (free, no key needed)
    LEAGUES = {
        'Bundesliga': {'code': 'bl1', 'country': 'Germany'},
        'Bundesliga 2': {'code': 'bl2', 'country': 'Germany'},
        'Bundesliga 3': {'code': 'bl3', 'country': 'Germany'},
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
                home_ht_score INTEGER,
                away_ht_score INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, matchday, home_team, away_team)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team_statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                league TEXT NOT NULL,
                country TEXT NOT NULL,
                season TEXT NOT NULL,
                team TEXT NOT NULL,
                matches_played INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                draws INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                goals_for INTEGER DEFAULT 0,
                goals_against INTEGER DEFAULT 0,
                goal_difference INTEGER DEFAULT 0,
                points INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, team)
            )
        ''')
        
        self.conn.commit()
        print(f"✓ Database initialized: {self.db_name}\n")
    
    def get_matches(self, league_code, season):
        """Get all matches for a league season"""
        url = f"{self.base_url}/getmatchdata/{league_code}/{season}"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"    Error: {e}")
            return None
    
    def save_match(self, match_data, league_name, country, season):
        """Save match to database"""
        cursor = self.conn.cursor()
        
        try:
            home_team = match_data['team1']['teamName']
            away_team = match_data['team2']['teamName']
            matchday = match_data['group']['groupOrderID']
            match_date = match_data['matchDateTime']
            
            # Get final score
            results = match_data.get('matchResults', [])
            home_score = None
            away_score = None
            home_ht = None
            away_ht = None
            
            for result in results:
                if result['resultTypeID'] == 2:  # Final score
                    home_score = result['pointsTeam1']
                    away_score = result['pointsTeam2']
                elif result['resultTypeID'] == 1:  # Half time
                    home_ht = result['pointsTeam1']
                    away_ht = result['pointsTeam2']
            
            if home_score is not None and away_score is not None:
                if home_score > away_score:
                    result = 'H'
                elif away_score > home_score:
                    result = 'A'
                else:
                    result = 'D'
                
                cursor.execute('''
                    INSERT OR IGNORE INTO matches 
                    (league, country, season, match_date, matchday, home_team, away_team,
                     home_score, away_score, result, home_ht_score, away_ht_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (league_name, country, season, match_date, matchday, home_team, away_team,
                      home_score, away_score, result, home_ht, away_ht))
                
                return True
        except Exception as e:
            pass
        
        return False
    
    def calculate_team_stats(self, league_name, season):
        """Calculate team statistics from matches"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT home_team FROM matches 
            WHERE league = ? AND season = ?
            UNION
            SELECT DISTINCT away_team FROM matches 
            WHERE league = ? AND season = ?
        ''', (league_name, season, league_name, season))
        
        teams = [row[0] for row in cursor.fetchall()]
        
        for team in teams:
            # Get all matches for this team
            cursor.execute('''
                SELECT home_team, away_team, home_score, away_score, result
                FROM matches
                WHERE league = ? AND season = ? 
                AND (home_team = ? OR away_team = ?)
                AND home_score IS NOT NULL
            ''', (league_name, season, team, team))
            
            matches = cursor.fetchall()
            
            mp = len(matches)
            w = d = l = gf = ga = 0
            
            for match in matches:
                home, away, hs, aws, res = match
                
                if home == team:
                    gf += hs
                    ga += aws
                    if res == 'H':
                        w += 1
                    elif res == 'D':
                        d += 1
                    else:
                        l += 1
                else:
                    gf += aws
                    ga += hs
                    if res == 'A':
                        w += 1
                    elif res == 'D':
                        d += 1
                    else:
                        l += 1
            
            pts = w * 3 + d
            gd = gf - ga
            
            # Get country
            cursor.execute('SELECT country FROM matches WHERE league = ? LIMIT 1', (league_name,))
            country = cursor.fetchone()[0]
            
            cursor.execute('''
                INSERT OR REPLACE INTO team_statistics
                (league, country, season, team, matches_played, wins, draws, losses,
                 goals_for, goals_against, goal_difference, points)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (league_name, country, season, team, mp, w, d, l, gf, ga, gd, pts))
        
        self.conn.commit()
    
    def scrape_league_season(self, league_name, league_info, season):
        """Scrape a league season"""
        print(f"  {season}...", end=" ", flush=True)
        
        matches_data = self.get_matches(league_info['code'], season)
        
        if not matches_data:
            print("✗ No data")
            return
        
        count = 0
        for match in matches_data:
            if self.save_match(match, league_name, league_info['country'], str(season)):
                count += 1
        
        self.conn.commit()
        
        if count > 0:
            self.calculate_team_stats(league_name, str(season))
            print(f"✓ {count} matches")
        else:
            print("✗ No completed matches")
    
    def scrape_all(self, num_seasons=10):
        """Scrape all available leagues"""
        current_year = datetime.now().year
        
        print("=" * 70)
        print(f"FREE API SCRAPER - No authentication required")
        print(f"Scraping {len(self.LEAGUES)} leagues for up to {num_seasons} seasons")
        print("=" * 70)
        
        for league_name, league_info in self.LEAGUES.items():
            print(f"\n{league_name} ({league_info['country']})")
            print("-" * 70)
            
            for i in range(num_seasons):
                season = current_year - i
                self.scrape_league_season(league_name, league_info, season)
                time.sleep(1)
        
        self.print_summary()
    
    def print_summary(self):
        """Print summary"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM matches")
        matches = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        teams = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT league) FROM matches")
        leagues = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT season) FROM matches")
        seasons = cursor.fetchone()[0]
        
        print("\n" + "=" * 70)
        print("SCRAPING COMPLETE!")
        print("=" * 70)
        print(f"Matches: {matches}")
        print(f"Team records: {teams}")
        print(f"Leagues: {leagues}")
        print(f"Seasons: {seasons}")
        print(f"\nDatabase: {self.db_name}")
        print("\nRun 'python query_data.py' to export to CSV/JSON")
        print("=" * 70)
    
    def close(self):
        if self.conn:
            self.conn.close()

def main():
    print("\n🔥 Starting Football Data Scraper...\n")
    
    scraper = FreeFootballScraper()
    
    try:
        scraper.scrape_all(num_seasons=10)
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
