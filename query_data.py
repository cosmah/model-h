"""
Query and export football data from SQLite database
"""
import sqlite3
import csv
import json
from datetime import datetime

class FootballDataQuery:
    def __init__(self, db_name='football_data.db'):
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
    
    def get_league_statistics(self, league=None, season=None):
        """Get team statistics with optional filters"""
        cursor = self.conn.cursor()
        
        query = "SELECT * FROM team_statistics WHERE 1=1"
        params = []
        
        if league:
            query += " AND league = ?"
            params.append(league)
        
        if season:
            query += " AND season = ?"
            params.append(season)
        
        query += " ORDER BY league, season, position"
        
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_team_history(self, team_name):
        """Get all historical data for a specific team"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT * FROM team_statistics 
            WHERE team LIKE ? 
            ORDER BY season DESC
        """, (f"%{team_name}%",))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def export_to_csv(self, filename='football_data.csv'):
        """Export all data to CSV"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM team_statistics ORDER BY league, season, position")
        
        rows = cursor.fetchall()
        
        if rows:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows([dict(row) for row in rows])
            
            print(f"Data exported to {filename}")
            return True
        
        print("No data to export")
        return False
    
    def export_to_json(self, filename='football_data.json'):
        """Export all data to JSON"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM team_statistics ORDER BY league, season, position")
        
        rows = [dict(row) for row in cursor.fetchall()]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2)
        
        print(f"Data exported to {filename}")
    
    def get_summary(self):
        """Get database summary"""
        cursor = self.conn.cursor()
        
        stats = {}
        
        cursor.execute("SELECT COUNT(*) FROM team_statistics")
        stats['total_records'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT league) FROM team_statistics")
        stats['total_leagues'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT season) FROM team_statistics")
        stats['total_seasons'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT team) FROM team_statistics")
        stats['total_teams'] = cursor.fetchone()[0]
        
        return stats
    
    def print_summary(self):
        """Print database summary"""
        stats = self.get_summary()
        
        print("\n" + "=" * 60)
        print("DATABASE SUMMARY")
        print("=" * 60)
        print(f"Total records: {stats['total_records']}")
        print(f"Leagues: {stats['total_leagues']}")
        print(f"Seasons: {stats['total_seasons']}")
        print(f"Unique teams: {stats['total_teams']}")
        print("=" * 60)
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

def main():
    query = FootballDataQuery()
    
    try:
        # Print summary
        query.print_summary()
        
        # Export to CSV
        query.export_to_csv()
        
        # Export to JSON
        query.export_to_json()
        
        print("\nData ready for ML training!")
        
    finally:
        query.close()

if __name__ == "__main__":
    main()
