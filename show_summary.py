#!/usr/bin/env python3
"""Show comprehensive database summary"""
import sqlite3

def show_summary():
    conn = sqlite3.connect('football_data.db')
    cursor = conn.cursor()
    
    print("\n" + "=" * 80)
    print("FOOTBALL DATABASE SUMMARY")
    print("=" * 80)
    
    # Overall stats
    cursor.execute("SELECT COUNT(*) FROM matches")
    total_matches = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM team_statistics")
    total_teams = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT league) FROM matches")
    total_leagues = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT season) FROM matches")
    total_seasons = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT country) FROM matches")
    total_countries = cursor.fetchone()[0]
    
    print(f"\n📊 OVERALL STATISTICS")
    print(f"  Total Matches: {total_matches:,}")
    print(f"  Team Records: {total_teams:,}")
    print(f"  Leagues: {total_leagues}")
    print(f"  Seasons: {total_seasons}")
    print(f"  Countries: {total_countries}")
    
    # Matches by league
    print(f"\n⚽ MATCHES BY LEAGUE")
    cursor.execute("""
        SELECT league, country, COUNT(*) as matches
        FROM matches
        GROUP BY league, country
        ORDER BY country, league
    """)
    
    current_country = None
    for league, country, matches in cursor.fetchall():
        if country != current_country:
            print(f"\n  {country}:")
            current_country = country
        print(f"    {league}: {matches:,} matches")
    
    # Seasons covered
    print(f"\n📅 SEASONS COVERED")
    cursor.execute("""
        SELECT DISTINCT season
        FROM matches
        ORDER BY season DESC
    """)
    seasons = [row[0] for row in cursor.fetchall()]
    print(f"  {', '.join(seasons)}")
    
    # Sample data
    print(f"\n🔍 SAMPLE MATCH DATA")
    cursor.execute("""
        SELECT league, home_team, away_team, home_score, away_score, result
        FROM matches
        WHERE league = 'Premier League' AND season = '2024'
        LIMIT 5
    """)
    
    print(f"  Recent Premier League matches:")
    for league, home, away, hs, aws, res in cursor.fetchall():
        result_text = "Win" if res == 'H' else ("Loss" if res == 'A' else "Draw")
        print(f"    {home} {hs}-{aws} {away} ({result_text})")
    
    # Team statistics sample
    print(f"\n📈 SAMPLE TEAM STATISTICS (Premier League 2024)")
    cursor.execute("""
        SELECT position, team, matches_played, wins, draws, losses, 
               goals_for, goals_against, points
        FROM team_statistics
        WHERE league = 'Premier League' AND season = '2024'
        ORDER BY position
        LIMIT 5
    """)
    
    print(f"  {'Pos':<4} {'Team':<25} {'MP':<4} {'W':<3} {'D':<3} {'L':<3} {'GF':<4} {'GA':<4} {'Pts':<4}")
    print(f"  {'-'*4} {'-'*25} {'-'*4} {'-'*3} {'-'*3} {'-'*3} {'-'*4} {'-'*4} {'-'*4}")
    
    for pos, team, mp, w, d, l, gf, ga, pts in cursor.fetchall():
        print(f"  {pos:<4} {team:<25} {mp:<4} {w:<3} {d:<3} {l:<3} {gf:<4} {ga:<4} {pts:<4}")
    
    # Export info
    print(f"\n💾 EXPORTED FILES")
    print(f"  - football_data.csv (CSV format)")
    print(f"  - football_data.json (JSON format)")
    print(f"  - football_data.db (SQLite database)")
    
    print("\n" + "=" * 80)
    print("✅ Data ready for ML training!")
    print("=" * 80 + "\n")
    
    conn.close()

if __name__ == "__main__":
    show_summary()
