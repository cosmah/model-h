"""
Multi-Source Football Scraper
Combines multiple free APIs to get comprehensive European league data
"""
import requests
import sqlite3
import time
from datetime import datetime
import json

class MultiSourceScraper:
    def __init__(self):
        self.db_name = 'football_data.db'
        self.conn = None
        self.init_database()
        
        # Multiple free API sources
        self.sources = {
            'openligadb': 'https://api.openligadb.de',  # German leagues
            # Add more sources as needed
        }
        
        # Comprehensive league mapping
        self.leagues = {
            # German leagues (OpenLigaDB - free, no auth)
            'Bundesliga': {'source': 'openligadb', 'code': 'bl1', 'country': 'Germany'},
            'Bundesliga 2': {'source': 'openligadb', 'code': 'bl2', 'country': 'Germany'},
            'Bundesliga 3': {'source': 'openligadb', 'code': 'bl3', 'country': 'Germany'},
        }
    
    def init_database(self):
        """Initialize database with comprehensive schema"""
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
        print(f"✓ Database ready: {self.db_name}\n")
    
    def scrape_openligadb(self, league_code, season):
        """Scrape from OpenLigaDB"""
        url = f"{self.sources['openligadb']}/getmatchdata/{league_code}/{season}"
        
        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            return response.json()
        except:
            return None
    
    def save_match(self, match_data, league_name, country, season, source='openligadb'):
        """Save match from any source"""
        cursor = self.conn.cursor()
        
        try:
            if source == 'openligadb':
                home_team = match_data['team1']['teamName']
                away_team = match_data['team2']['teamName']
                matchday = match_data['group']['groupOrderID']
                match_date = match_data['matchDateTime']
                
                results = match_data.get('matchResults', [])
                home_score = away_score = home_ht = away_ht = None
                
                for result in results:
                    if result['resultTypeID'] == 2:
                        home_score = result['pointsTeam1']
                        away_score = result['pointsTeam2']
                    elif result['resultTypeID'] == 1:
                        home_ht = result['pointsTeam1']
                        away_ht = result['pointsTeam2']
                
                if home_score is not None and away_score is not None:
                    result = 'H' if home_score > away_score else ('A' if away_score > home_score else 'D')
                    
                    cursor.execute('''
                        INSERT OR IGNORE INTO matches 
                        (league, country, season, match_date, matchday, home_team, away_team,
                         home_score, away_score, result, home_ht_score, away_ht_score)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (league_name, country, season, match_date, matchday, home_team, away_team,
                          home_score, away_score, result, home_ht, away_ht))
                    
                    return True
        except:
            pass
        
        return False
    
    def calculate_team_stats(self, league_name, season):
        """Calculate comprehensive team statistics"""
        cursor = self.conn.cursor()
        
        # Get all teams
        cursor.execute('''
            SELECT DISTINCT home_team FROM matches 
            WHERE league = ? AND season = ?
            UNION
            SELECT DISTINCT away_team FROM matches 
            WHERE league = ? AND season = ?
        ''', (league_name, season, league_name, season))
        
        teams = [row[0] for row in cursor.fetchall()]
        
        for team in teams:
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
            hw = hd = hl = aw = ad = al = 0
            
            for match in matches:
                home, away, hs, aws, res = match
                
                if home == team:  # Home match
                    gf += hs
                    ga += aws
                    if res == 'H':
                        w += 1
                        hw += 1
                    elif res == 'D':
                        d += 1
                        hd += 1
                    else:
                        l += 1
                        hl += 1
                else:  # Away match
                    gf += aws
                    ga += hs
                    if res == 'A':
                        w += 1
                        aw += 1
                    elif res == 'D':
                        d += 1
                        ad += 1
                    else:
                        l += 1
                        al += 1
            
            pts = w * 3 + d
            gd = gf - ga
            
            cursor.execute('SELECT country FROM matches WHERE league = ? LIMIT 1', (league_name,))
            country = cursor.fetchone()[0]
            
            cursor.execute('''
                INSERT OR REPLACE INTO team_statistics
                (league, country, season, team, matches_played, wins, draws, losses,
                 goals_for, goals_against, goal_difference, points,
                 home_wins, home_draws, home_losses, away_wins, away_draws, away_losses)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (league_name, country, season, team, mp, w, d, l, gf, ga, gd, pts,
                  hw, hd, hl, aw, ad, al))
        
        # Update positions based on points
        cursor.execute('''
            SELECT team, points, goal_difference FROM team_statistics
            WHERE league = ? AND season = ?
            ORDER BY points DESC, goal_difference DESC, goals_for DESC
        ''', (league_name, season))
        
        teams_ranked = cursor.fetchall()
        for pos, (team, pts, gd) in enumerate(teams_ranked, 1):
            cursor.execute('''
                UPDATE team_statistics SET position = ?
                WHERE league = ? AND season = ? AND team = ?
            ''', (pos, league_name, season, team))
        
        self.conn.commit()
    
    def scrape_league_season(self, league_name, league_info, season):
        """Scrape a league season from appropriate source"""
        print(f"  {season}...", end=" ", flush=True)
        
        source = league_info['source']
        
        if source == 'openligadb':
            matches_data = self.scrape_openligadb(league_info['code'], season)
        else:
            print("✗ Unknown source")
            return
        
        if not matches_data:
            print("✗ No data")
            return
        
        count = 0
        for match in matches_data:
            if self.save_match(match, league_name, league_info['country'], str(season), source):
                count += 1
        
        self.conn.commit()
        
        if count > 0:
            self.calculate_team_stats(league_name, str(season))
            print(f"✓ {count} matches")
        else:
            print("✗ No completed matches")
    
    def scrape_all(self, num_seasons=10, delay=0.5):
        """Scrape all leagues with minimal delay"""
        current_year = datetime.now().year
        
        print("=" * 70)
        print(f"MULTI-SOURCE FOOTBALL SCRAPER")
        print(f"Scraping {len(self.leagues)} leagues × {num_seasons} seasons")
        print("=" * 70)
        
        total_before = self.get_counts()
        
        for league_name, league_info in self.leagues.items():
            print(f"\n{league_name} ({league_info['country']})")
            print("-" * 70)
            
            for i in range(num_seasons):
                season = current_year - i
                self.scrape_league_season(league_name, league_info, season)
                time.sleep(delay)
        
        total_after = self.get_counts()
        self.print_summary(total_before, total_after)
    
    def get_counts(self):
        """Get current database counts"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM matches")
        matches = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        teams = cursor.fetchone()[0]
        return {'matches': matches, 'teams': teams}
    
    def print_summary(self, before, after):
        """Print scraping summary"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(DISTINCT league) FROM matches")
        leagues = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT season) FROM matches")
        seasons = cursor.fetchone()[0]
        
        new_matches = after['matches'] - before['matches']
        new_teams = after['teams'] - before['teams']
        
        print("\n" + "=" * 70)
        print("SCRAPING COMPLETE!")
        print("=" * 70)
        print(f"Total matches: {after['matches']} (+{new_matches} new)")
        print(f"Total team records: {after['teams']} (+{new_teams} new)")
        print(f"Leagues: {leagues}")
        print(f"Seasons: {seasons}")
        print(f"\nDatabase: {self.db_name}")
        print("\n💾 Export data: python query_data.py")
        print("=" * 70)
    
    def close(self):
        if self.conn:
            self.conn.close()

def main():
    print("\n⚽ Multi-Source Football Data Scraper\n")
    
    scraper = MultiSourceScraper()
    
    try:
        scraper.scrape_all(num_seasons=10, delay=0.5)
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
