import requests
from bs4 import BeautifulSoup
import sqlite3
import time
from datetime import datetime
import re

# Top 20 most watched/betted European leagues
LEAGUES = [
    "Premier League",
    "La Liga",
    "Bundesliga",
    "Serie A",
    "Ligue 1",
    "Eredivisie",
    "Primeira Liga",
    "Championship",
    "Scottish Premiership",
    "Belgian Pro League",
    "Turkish Super Lig",
    "Russian Premier League",
    "Austrian Bundesliga",
    "Swiss Super League",
    "Danish Superliga",
    "Greek Super League",
    "Ukrainian Premier League",
    "Czech First League",
    "Norwegian Eliteserien",
    "Swedish Allsvenskan"
]

COUNTRIES = {
    "Premier League": "England",
    "La Liga": "Spain",
    "Bundesliga": "Germany",
    "Serie A": "Italy",
    "Ligue 1": "France",
    "Eredivisie": "Netherlands",
    "Primeira Liga": "Portugal",
    "Championship": "England",
    "Scottish Premiership": "Scotland",
    "Belgian Pro League": "Belgium",
    "Turkish Super Lig": "Turkey",
    "Russian Premier League": "Russia",
    "Austrian Bundesliga": "Austria",
    "Swiss Super League": "Switzerland",
    "Danish Superliga": "Denmark",
    "Greek Super League": "Greece",
    "Ukrainian Premier League": "Ukraine",
    "Czech First League": "Czech Republic",
    "Norwegian Eliteserien": "Norway",
    "Swedish Allsvenskan": "Sweden"
}

def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect('football_data.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            league TEXT NOT NULL,
            country TEXT NOT NULL,
            season TEXT NOT NULL,
            date TEXT,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            home_score INTEGER,
            away_score INTEGER,
            result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
            points INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(league, season, team)
        )
    ''')
    
    conn.commit()
    return conn

def search_google_results(query, num_results=10):
    """Search Google and return results"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error searching Google: {e}")
        return None

def parse_match_result(text):
    """Extract match results from text"""
    # Look for score patterns like "3-1", "2-0", etc.
    score_pattern = r'(\d+)\s*[-:]\s*(\d+)'
    match = re.search(score_pattern, text)
    
    if match:
        home_score = int(match.group(1))
        away_score = int(match.group(2))
        
        if home_score > away_score:
            result = 'H'  # Home win
        elif away_score > home_score:
            result = 'A'  # Away win
        else:
            result = 'D'  # Draw
            
        return home_score, away_score, result
    
    return None, None, None

def scrape_league_season(league, season, conn):
    """Scrape data for a specific league and season"""
    print(f"Scraping {league} - {season} season...")
    
    country = COUNTRIES.get(league, "Unknown")
    
    # Search for league table/standings
    query = f"{league} {season} standings table results"
    html_content = search_google_results(query)
    
    if not html_content:
        print(f"Failed to get results for {league} {season}")
        return
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Try to extract data from Google's sports widget or search results
    # This is a simplified approach - you may need to adjust selectors
    
    time.sleep(2)  # Be respectful to Google's servers

def scrape_all_data():
    """Main function to scrape all leagues and seasons"""
    conn = init_database()
    current_year = datetime.now().year
    
    # Last 10 seasons
    seasons = []
    for i in range(10):
        year = current_year - i
        season = f"{year-1}/{year}"
        seasons.append(season)
    
    print(f"Starting scrape for {len(LEAGUES)} leagues across {len(seasons)} seasons")
    print(f"Seasons: {', '.join(seasons)}")
    print("-" * 60)
    
    for league in LEAGUES:
        for season in seasons:
            try:
                scrape_league_season(league, season, conn)
            except Exception as e:
                print(f"Error scraping {league} {season}: {e}")
                continue
    
    conn.close()
    print("\nScraping completed!")
    print("Data saved to football_data.db")

if __name__ == "__main__":
    scrape_all_data()
) > 4 else 0,
                                    'losses': self.extract_number(cells[5].get_text(strip=True)) if len(cells) > 5 else 0,
                                    'gf': self.extract_number(cells[6].get_text(strip=True)) if len(cells) > 6 else 0,
                                    'ga': self.extract_number(cells[7].get_text(strip=True)) if len(cells) > 7 else 0,
                                    'points': self.extract_number(cells[8].get_text(strip=True)) if len(cells) > 8 else 0
                                })
                        except:
                            continue
            
            return standings_data
            
        except Exception as e:
            print(f"Error scraping {league} {season}: {e}")
            return []
    
    def extract_number(self, text):
        """Extract number from text"""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else 0
    
    def save_season_data(self, league, season, country, standings_data):
        """Save season standings to database"""
        for position, team_data in enumerate(standings_data, 1):
            team_id = self.get_team_id(team_data['team'], league, country)
            
            try:
                self.cursor.execute('''
                    INSERT OR REPLACE INTO seasons 
                    (league, season, team_id, position, played, wins, draws, losses, 
                     goals_for, goals_against, goal_difference, points)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    league, season, team_id, position,
                    team_data.get('played', 0),
                    team_data.get('wins', 0),
                    team_data.get('draws', 0),
                    team_data.get('losses', 0),
                    team_data.get('gf', 0),
                    team_data.get('ga', 0),
                    team_data.get('gf', 0) - team_data.get('ga', 0),
                    team_data.get('points', 0)
                ))
            except Exception as e:
                print(f"Error saving {team_data['team']}: {e}")
        
        self.conn.commit()
    
    def scrape_all_leagues(self, start_year=2014, end_year=2024):
        """Scrape all leagues for specified seasons"""
        total_leagues = len(self.leagues)
        total_seasons = end_year - start_year + 1
        
        print(f"Starting scrape for {total_leagues} leagues, {total_seasons} seasons each")
        print(f"Total operations: {total_leagues * total_seasons}")
        print("-" * 60)
        
        for league, country in self.leagues.items():
            print(f"\nScraping {league} ({country})...")
            
            for year in range(start_year, end_year + 1):
                season = f"{year}-{year+1}"
                print(f"  Season {season}...", end=" ")
                
                standings = self.scrape_google_standings(league, season, country)
                
                if standings:
                    self.save_season_data(league, season, country, standings)
                    print(f"✓ Saved {len(standings)} teams")
                else:
                    print("✗ No data found")
                
                # Be respectful to Google - add delay
                time.sleep(2)
        
        print("\n" + "=" * 60)
        print("Scraping completed!")
        self.print_statistics()
    
    def print_statistics(self):
        """Print database statistics"""
        self.cursor.execute('SELECT COUNT(*) FROM teams')
        teams_count = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM seasons')
        seasons_count = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM matches')
        matches_count = self.cursor.fetchone()[0]
        
        print(f"\nDatabase Statistics:")
        print(f"  Total teams: {teams_count}")
        print(f"  Total season records: {seasons_count}")
        print(f"  Total matches: {matches_count}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print(f"\nDatabase connection closed")

if __name__ == "__main__":
    scraper = FootballDataScraper()
    
    try:
        # Scrape last 10 seasons (2014-2024)
        scraper.scrape_all_leagues(start_year=2014, end_year=2024)
    finally:
        scraper.close()
