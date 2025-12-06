"""
Analyze scraped football data
"""
import sqlite3
import pandas as pd

def analyze():
    conn = sqlite3.connect('football_data.db')
    
    print("\n" + "=" * 70)
    print("FOOTBALL DATA ANALYSIS")
    print("=" * 70)
    
    # Matches overview
    matches_df = pd.read_sql_query("SELECT * FROM matches", conn)
    print(f"\n📊 MATCHES: {len(matches_df)} total")
    print(f"   Leagues: {matches_df['league'].nunique()}")
    print(f"   Seasons: {matches_df['season'].nunique()}")
    print(f"   Countries: {matches_df['country'].nunique()}")
    
    if len(matches_df) > 0:
        print(f"\n   Results breakdown:")
        print(f"   - Home wins: {(matches_df['result'] == 'H').sum()}")
        print(f"   - Draws: {(matches_df['result'] == 'D').sum()}")
        print(f"   - Away wins: {(matches_df['result'] == 'A').sum()}")
        
        print(f"\n   Average goals per match: {(matches_df['home_score'].mean() + matches_df['away_score'].mean()):.2f}")
    
    # Team statistics
    teams_df = pd.read_sql_query("SELECT * FROM team_statistics", conn)
    print(f"\n👥 TEAM STATISTICS: {len(teams_df)} records")
    print(f"   Unique teams: {teams_df['team'].nunique()}")
    
    if len(teams_df) > 0:
        print(f"\n   Top 5 teams by points (all seasons):")
        top_teams = teams_df.nlargest(5, 'points')[['team', 'league', 'season', 'points', 'wins', 'draws', 'losses']]
        for idx, row in top_teams.iterrows():
            print(f"   {row['team']:30s} {row['season']} - {row['points']} pts ({row['wins']}W {row['draws']}D {row['losses']}L)")
    
    # By league
    print(f"\n🏆 BY LEAGUE:")
    league_stats = teams_df.groupby('league').agg({
        'team': 'nunique',
        'season': 'nunique',
        'matches_played': 'sum'
    }).reset_index()
    
    for _, row in league_stats.iterrows():
        print(f"   {row['league']:20s} - {row['team']} teams, {row['season']} seasons, {row['matches_played']} matches")
    
    # ML readiness
    print(f"\n🤖 ML TRAINING READINESS:")
    print(f"   ✓ {len(matches_df)} match records with results")
    print(f"   ✓ {len(teams_df)} team season statistics")
    print(f"   ✓ Features: wins, draws, losses, goals for/against, home/away splits")
    print(f"   ✓ Exported to: football_data.csv, football_data.json")
    
    print("\n" + "=" * 70)
    
    conn.close()

if __name__ == "__main__":
    analyze()
