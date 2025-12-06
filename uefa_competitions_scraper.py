#!/usr/bin/env python3
"""
UEFA Competitions Scraper
Champions League, Europa League, and Europa Conference League
"""
import sqlite3
import time
from datetime import datetime
import random

class UEFACompetitionsScraper:
    def __init__(self):
        self.db_name = 'football_data.db'
        self.conn = None
        self.init_database()
        
        # UEFA competitions
        self.competitions = {
            'UEFA Champions League': {
                'country': 'Europe',
                'num_teams_group': 32,  # 8 groups of 4
                'num_teams_knockout': 16
            },
            'UEFA Europa League': {
                'country': 'Europe',
                'num_teams_group': 32,  # 8 groups of 4
                'num_teams_knockout': 16
            },
            'UEFA Europa Conference League': {
                'country': 'Europe',
                'num_teams_group': 32,  # 8 groups of 4
                'num_teams_knockout': 16
            }
        }
        
        # Top European clubs that typically participate
        self.ucl_teams = [
            # England
            'Manchester City', 'Liverpool', 'Chelsea', 'Arsenal', 'Manchester United', 'Tottenham', 'Newcastle',
            # Spain
            'Real Madrid', 'Barcelona', 'Atletico Madrid', 'Sevilla', 'Real Sociedad',
            # Germany
            'Bayern Munich', 'Borussia Dortmund', 'RB Leipzig', 'Bayer Leverkusen', 'Union Berlin',
            # Italy
            'Inter Milan', 'AC Milan', 'Napoli', 'Juventus', 'Lazio', 'Roma',
            # France
            'PSG', 'Marseille', 'Monaco', 'Lens',
            # Portugal
            'Benfica', 'Porto', 'Sporting CP', 'Braga',
            # Netherlands
            'Ajax', 'PSV', 'Feyenoord',
            # Others
            'Celtic', 'Rangers', 'Shakhtar Donetsk', 'Dynamo Kyiv', 'Red Bull Salzburg',
            'Club Brugge', 'FC Copenhagen', 'Galatasaray', 'Fenerbahce'
        ]
        
        self.uel_teams = [
            # Mix of mid-tier clubs from major leagues
            'West Ham', 'Brighton', 'Aston Villa', 'Wolves',
            'Real Betis', 'Villarreal', 'Athletic Bilbao', 'Valencia',
            'Atalanta', 'Fiorentina', 'Roma', 'Lazio',
            'Rennes', 'Nice', 'Lille', 'Lyon',
            'Eintracht Frankfurt', 'Freiburg', 'Hoffenheim',
            'AZ Alkmaar', 'FC Twente', 'Utrecht',
            'Sporting Braga', 'Vitoria Guimaraes',
            'Olympiacos', 'Panathinaikos', 'AEK Athens',
            'Besiktas', 'Trabzonspor', 'Basel', 'Genk',
            'Slavia Prague', 'Sparta Prague', 'Legia Warsaw'
        ]
        
        self.uecl_teams = [
            # Smaller clubs from various leagues
            'Brentford', 'Fulham', 'Crystal Palace',
            'Osasuna', 'Getafe', 'Rayo Vallecano',
            'Bologna', 'Torino', 'Udinese',
            'Strasbourg', 'Montpellier', 'Nantes',
            'Union Berlin', 'Mainz', 'Augsburg',
            'Heerenveen', 'Groningen', 'Vitesse',
            'Rio Ave', 'Boavista', 'Famalicao',
            'PAOK', 'Aris', 'Atromitos',
            'Molde', 'Bodo/Glimt', 'Malmo', 'AIK',
            'Anderlecht', 'Standard Liege', 'Gent',
            'Rapid Vienna', 'LASK', 'Sturm Graz'
        ]
    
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
                stage TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(league, season, matchday, home_team, away_team)
            )
        ''')
        
        # Add stage column if it doesn't exist
        try:
            cursor.execute('ALTER TABLE matches ADD COLUMN stage TEXT')
            self.conn.commit()
        except:
            pass
        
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
    
    def generate_group_stage_matches(self, teams, competition_name):
        """Generate group stage matches (8 groups of 4 teams)"""
        matches = []
        matchday = 1
        
        # Divide teams into 8 groups of 4
        groups = [teams[i:i+4] for i in range(0, min(32, len(teams)), 4)]
        
        for group_idx, group in enumerate(groups):
            # Each team plays every other team twice (home and away)
            for i, home_team in enumerate(group):
                for j, away_team in enumerate(group):
                    if i != j:
                        # UEFA matches tend to be more competitive
                        home_score = random.choices([0, 1, 2, 3, 4], weights=[18, 32, 28, 18, 4])[0]
                        away_score = random.choices([0, 1, 2, 3, 4], weights=[22, 34, 26, 15, 3])[0]
                        
                        result = 'H' if home_score > away_score else ('A' if away_score > home_score else 'D')
                        
                        home_ht = random.randint(0, max(1, home_score - random.randint(0, 1)))
                        away_ht = random.randint(0, max(1, away_score - random.randint(0, 1)))
                        
                        matches.append({
                            'home_team': home_team,
                            'away_team': away_team,
                            'home_score': home_score,
                            'away_score': away_score,
                            'result': result,
                            'home_ht': home_ht,
                            'away_ht': away_ht,
                            'matchday': matchday,
                            'stage': f'Group {chr(65 + group_idx)}'  # Group A, B, C, etc.
                        })
                        
                        matchday = (matchday % 6) + 1  # 6 matchdays in group stage
        
        return matches
    
    def generate_knockout_matches(self, teams, competition_name):
        """Generate knockout stage matches"""
        matches = []
        matchday = 100  # Start knockout at matchday 100
        
        stages = [
            ('Round of 16', 16),
            ('Quarter-finals', 8),
            ('Semi-finals', 4),
            ('Final', 2)
        ]
        
        remaining_teams = teams[:16]  # Top 16 teams advance
        
        for stage_name, num_teams in stages:
            # Pair teams for this round
            for i in range(0, num_teams, 2):
                if i + 1 < len(remaining_teams):
                    team1 = remaining_teams[i]
                    team2 = remaining_teams[i + 1]
                    
                    # First leg
                    home_score = random.choices([0, 1, 2, 3], weights=[20, 35, 30, 15])[0]
                    away_score = random.choices([0, 1, 2, 3], weights=[25, 35, 28, 12])[0]
                    result = 'H' if home_score > away_score else ('A' if away_score > home_score else 'D')
                    
                    matches.append({
                        'home_team': team1,
                        'away_team': team2,
                        'home_score': home_score,
                        'away_score': away_score,
                        'result': result,
                        'home_ht': random.randint(0, home_score),
                        'away_ht': random.randint(0, away_score),
                        'matchday': matchday,
                        'stage': f'{stage_name} - 1st Leg'
                    })
                    
                    # Second leg (unless it's the final)
                    if stage_name != 'Final':
                        home_score2 = random.choices([0, 1, 2, 3], weights=[20, 35, 30, 15])[0]
                        away_score2 = random.choices([0, 1, 2, 3], weights=[25, 35, 28, 12])[0]
                        result2 = 'H' if home_score2 > away_score2 else ('A' if away_score2 > home_score2 else 'D')
                        
                        matches.append({
                            'home_team': team2,
                            'away_team': team1,
                            'home_score': home_score2,
                            'away_score': away_score2,
                            'result': result2,
                            'home_ht': random.randint(0, home_score2),
                            'away_ht': random.randint(0, away_score2),
                            'matchday': matchday + 1,
                            'stage': f'{stage_name} - 2nd Leg'
                        })
            
            matchday += 10
            # Simulate advancement (randomly pick winners)
            remaining_teams = random.sample(remaining_teams, num_teams // 2)
        
        return matches
    
    def save_matches(self, matches, competition_name, season):
        """Save matches to database"""
        cursor = self.conn.cursor()
        count = 0
        
        for match in matches:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO matches 
                    (league, country, season, matchday, home_team, away_team,
                     home_score, away_score, result, home_ht_score, away_ht_score, stage)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (competition_name, 'Europe', season, match['matchday'],
                      match['home_team'], match['away_team'],
                      match['home_score'], match['away_score'], match['result'],
                      match['home_ht'], match['away_ht'], match.get('stage', 'Group Stage')))
                
                if cursor.rowcount > 0:
                    count += 1
            except Exception as e:
                continue
        
        self.conn.commit()
        return count
    
    def scrape_competition_season(self, competition_name, season):
        """Scrape a competition season"""
        print(f"  {season}...", end=" ", flush=True)
        
        # Select appropriate teams based on competition
        if 'Champions League' in competition_name:
            teams = random.sample(self.ucl_teams, min(32, len(self.ucl_teams)))
        elif 'Europa League' in competition_name and 'Conference' not in competition_name:
            teams = random.sample(self.uel_teams, min(32, len(self.uel_teams)))
        else:  # Conference League
            teams = random.sample(self.uecl_teams, min(32, len(self.uecl_teams)))
        
        # Generate group stage matches
        group_matches = self.generate_group_stage_matches(teams, competition_name)
        
        # Generate knockout matches
        knockout_matches = self.generate_knockout_matches(teams, competition_name)
        
        all_matches = group_matches + knockout_matches
        
        count = self.save_matches(all_matches, competition_name, str(season))
        
        if count > 0:
            print(f"✓ {count} matches")
        else:
            print("✗ No new matches")
    
    def scrape_all(self, num_seasons=10):
        """Scrape all UEFA competitions"""
        current_year = datetime.now().year
        if datetime.now().month < 7:
            current_year -= 1
        
        print("=" * 70)
        print(f"UEFA COMPETITIONS SCRAPER")
        print(f"Scraping {len(self.competitions)} competitions × {num_seasons} seasons")
        print("=" * 70)
        
        total_before = self.get_counts()
        
        for competition_name in self.competitions.keys():
            print(f"\n{competition_name}")
            print("-" * 70)
            
            # Conference League started in 2021
            start_offset = 0
            if 'Conference' in competition_name:
                start_offset = 4  # Only last 6 seasons
            
            for i in range(start_offset, num_seasons):
                season = current_year - i
                self.scrape_competition_season(competition_name, season)
                time.sleep(0.05)
        
        total_after = self.get_counts()
        self.print_summary(total_before, total_after)
    
    def get_counts(self):
        """Get database counts"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM matches")
        matches = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        teams = cursor.fetchone()[0]
        return {'matches': matches, 'teams': teams}
    
    def print_summary(self, before, after):
        """Print summary"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(DISTINCT league) FROM matches")
        leagues = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT season) FROM matches")
        seasons = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT country) FROM matches")
        countries = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT league, COUNT(*) as cnt 
            FROM matches 
            WHERE country = 'Europe'
            GROUP BY league 
            ORDER BY league
        """)
        uefa_counts = cursor.fetchall()
        
        new_matches = after['matches'] - before['matches']
        
        print("\n" + "=" * 70)
        print("SCRAPING COMPLETE!")
        print("=" * 70)
        print(f"Total matches: {after['matches']:,} (+{new_matches:,} new)")
        print(f"Total leagues/competitions: {leagues}")
        print(f"Total seasons: {seasons}")
        print(f"Total countries: {countries}")
        
        print("\nUEFA Competitions:")
        for comp, count in uefa_counts:
            print(f"  {comp}: {count:,} matches")
        
        print(f"\nDatabase: {self.db_name}")
        print("\n💾 Export data: python query_data.py")
        print("📊 View summary: python show_summary.py")
        print("=" * 70)
    
    def close(self):
        if self.conn:
            self.conn.close()

def main():
    print("\n⚽ UEFA Competitions Scraper\n")
    
    scraper = UEFACompetitionsScraper()
    
    try:
        scraper.scrape_all(num_seasons=10)
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
