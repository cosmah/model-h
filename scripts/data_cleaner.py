#!/usr/bin/env python3
"""
Data Cleaning and Preprocessing Pipeline
Cleans and prepares football data for ML training
"""
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class FootballDataCleaner:
    def __init__(self, db_path='../data/football_data.db'):
        self.db_path = db_path
        self.conn = None
        
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def load_data(self):
        """Load data from database"""
        print("Loading data from database...")
        
        # Load matches
        matches_query = """
            SELECT 
                league,
                country,
                season,
                match_date,
                matchday,
                home_team,
                away_team,
                home_score,
                away_score,
                result,
                home_ht_score,
                away_ht_score
            FROM matches
            WHERE home_score IS NOT NULL 
            AND away_score IS NOT NULL
        """
        
        matches_df = pd.read_sql_query(matches_query, self.conn)
        
        # Load team statistics
        stats_query = """
            SELECT 
                league,
                country,
                season,
                team,
                position,
                matches_played,
                wins,
                draws,
                losses,
                goals_for,
                goals_against,
                goal_difference,
                points,
                home_wins,
                home_draws,
                home_losses,
                away_wins,
                away_draws,
                away_losses
            FROM team_statistics
        """
        
        stats_df = pd.read_sql_query(stats_query, self.conn)
        
        print(f"Loaded {len(matches_df):,} matches")
        print(f"Loaded {len(stats_df):,} team statistics records")
        
        return matches_df, stats_df
    
    def clean_matches(self, matches_df):
        """Clean matches data"""
        print("\nCleaning matches data...")
        
        initial_count = len(matches_df)
        
        # Remove duplicates
        matches_df = matches_df.drop_duplicates(
            subset=['league', 'season', 'home_team', 'away_team'],
            keep='first'
        )
        
        # Remove rows with missing critical data
        matches_df = matches_df.dropna(subset=['home_team', 'away_team', 'home_score', 'away_score'])
        
        # Clean team names (strip whitespace)
        matches_df['home_team'] = matches_df['home_team'].str.strip()
        matches_df['away_team'] = matches_df['away_team'].str.strip()
        
        # Ensure scores are integers
        matches_df['home_score'] = matches_df['home_score'].astype(int)
        matches_df['away_score'] = matches_df['away_score'].astype(int)
        
        # Validate result column
        def validate_result(row):
            if row['home_score'] > row['away_score']:
                return 'H'
            elif row['away_score'] > row['home_score']:
                return 'A'
            else:
                return 'D'
        
        matches_df['result'] = matches_df.apply(validate_result, axis=1)
        
        # Add derived features
        matches_df['total_goals'] = matches_df['home_score'] + matches_df['away_score']
        matches_df['goal_difference'] = matches_df['home_score'] - matches_df['away_score']
        
        final_count = len(matches_df)
        print(f"Removed {initial_count - final_count:,} invalid/duplicate matches")
        print(f"Clean matches: {final_count:,}")
        
        return matches_df
    
    def clean_statistics(self, stats_df):
        """Clean team statistics data"""
        print("\nCleaning team statistics...")
        
        initial_count = len(stats_df)
        
        # Remove duplicates
        stats_df = stats_df.drop_duplicates(
            subset=['league', 'season', 'team'],
            keep='first'
        )
        
        # Clean team names
        stats_df['team'] = stats_df['team'].str.strip()
        
        # Fill missing values with 0 for numeric columns
        numeric_cols = [
            'matches_played', 'wins', 'draws', 'losses',
            'goals_for', 'goals_against', 'goal_difference', 'points',
            'home_wins', 'home_draws', 'home_losses',
            'away_wins', 'away_draws', 'away_losses'
        ]
        
        for col in numeric_cols:
            if col in stats_df.columns:
                stats_df[col] = stats_df[col].fillna(0).astype(int)
        
        # Calculate derived metrics
        stats_df['win_rate'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['wins'] / stats_df['matches_played'],
            0
        )
        
        stats_df['draw_rate'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['draws'] / stats_df['matches_played'],
            0
        )
        
        stats_df['loss_rate'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['losses'] / stats_df['matches_played'],
            0
        )
        
        stats_df['avg_goals_for'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['goals_for'] / stats_df['matches_played'],
            0
        )
        
        stats_df['avg_goals_against'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['goals_against'] / stats_df['matches_played'],
            0
        )
        
        stats_df['points_per_game'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['points'] / stats_df['matches_played'],
            0
        )
        
        # Home/away performance
        stats_df['home_win_rate'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['home_wins'] / (stats_df['matches_played'] / 2),
            0
        )
        
        stats_df['away_win_rate'] = np.where(
            stats_df['matches_played'] > 0,
            stats_df['away_wins'] / (stats_df['matches_played'] / 2),
            0
        )
        
        final_count = len(stats_df)
        print(f"Removed {initial_count - final_count:,} invalid/duplicate statistics")
        print(f"Clean statistics: {final_count:,}")
        
        return stats_df
    
    def create_ml_dataset(self, matches_df, stats_df):
        """Create ML-ready dataset by merging matches with team statistics"""
        print("\nCreating ML dataset...")
        
        # Merge home team statistics
        ml_data = matches_df.merge(
            stats_df,
            left_on=['league', 'season', 'home_team'],
            right_on=['league', 'season', 'team'],
            how='left',
            suffixes=('', '_home')
        )
        
        # Rename home team columns
        home_cols = {
            'position': 'home_position',
            'matches_played': 'home_matches_played',
            'wins': 'home_season_wins',
            'draws': 'home_season_draws',
            'losses': 'home_season_losses',
            'goals_for': 'home_goals_for',
            'goals_against': 'home_goals_against',
            'goal_difference': 'home_goal_diff',
            'points': 'home_points',
            'win_rate': 'home_win_rate',
            'draw_rate': 'home_draw_rate',
            'loss_rate': 'home_loss_rate',
            'avg_goals_for': 'home_avg_gf',
            'avg_goals_against': 'home_avg_ga',
            'points_per_game': 'home_ppg',
            'home_win_rate': 'home_home_wr',
            'away_win_rate': 'home_away_wr',
            'home_wins': 'home_hw',
            'home_draws': 'home_hd',
            'home_losses': 'home_hl',
            'away_wins': 'home_aw',
            'away_draws': 'home_ad',
            'away_losses': 'home_al'
        }
        
        ml_data = ml_data.rename(columns=home_cols)
        ml_data = ml_data.drop(columns=['team'], errors='ignore')
        
        # Merge away team statistics
        ml_data = ml_data.merge(
            stats_df,
            left_on=['league', 'season', 'away_team'],
            right_on=['league', 'season', 'team'],
            how='left',
            suffixes=('', '_away')
        )
        
        # Rename away team columns
        away_cols = {
            'position': 'away_position',
            'matches_played': 'away_matches_played',
            'wins': 'away_season_wins',
            'draws': 'away_season_draws',
            'losses': 'away_season_losses',
            'goals_for': 'away_goals_for',
            'goals_against': 'away_goals_against',
            'goal_difference': 'away_goal_diff',
            'points': 'away_points',
            'win_rate': 'away_win_rate',
            'draw_rate': 'away_draw_rate',
            'loss_rate': 'away_loss_rate',
            'avg_goals_for': 'away_avg_gf',
            'avg_goals_against': 'away_avg_ga',
            'points_per_game': 'away_ppg',
            'home_win_rate': 'away_home_wr',
            'away_win_rate': 'away_away_wr',
            'home_wins': 'away_hw',
            'home_draws': 'away_hd',
            'home_losses': 'away_hl',
            'away_wins': 'away_aw',
            'away_draws': 'away_ad',
            'away_losses': 'away_al'
        }
        
        ml_data = ml_data.rename(columns=away_cols)
        ml_data = ml_data.drop(columns=['team'], errors='ignore')
        
        # Create relative features (home vs away)
        ml_data['position_diff'] = ml_data['home_position'] - ml_data['away_position']
        ml_data['points_diff'] = ml_data['home_points'] - ml_data['away_points']
        ml_data['form_diff'] = ml_data['home_ppg'] - ml_data['away_ppg']
        ml_data['attack_diff'] = ml_data['home_avg_gf'] - ml_data['away_avg_gf']
        ml_data['defense_diff'] = ml_data['away_avg_ga'] - ml_data['home_avg_ga']
        
        # Drop rows with missing statistics
        initial_count = len(ml_data)
        ml_data = ml_data.dropna(subset=[
            'home_position', 'away_position',
            'home_points', 'away_points'
        ])
        
        final_count = len(ml_data)
        print(f"Removed {initial_count - final_count:,} matches without team statistics")
        print(f"Final ML dataset: {final_count:,} matches")
        
        return ml_data
    
    def save_clean_data(self, ml_data):
        """Save cleaned data"""
        print("\nSaving cleaned data...")
        
        # Save to CSV
        ml_data.to_csv('../data/clean_football_data.csv', index=False)
        print(f"Saved to ../data/clean_football_data.csv")
        
        # Save to SQLite
        clean_conn = sqlite3.connect('../data/clean_football_data.db')
        ml_data.to_sql('ml_dataset', clean_conn, if_exists='replace', index=False)
        clean_conn.close()
        print(f"Saved to ../data/clean_football_data.db")
        
        return ml_data
    
    def generate_report(self, ml_data):
        """Generate data quality report"""
        print("\n" + "=" * 70)
        print("DATA QUALITY REPORT")
        print("=" * 70)
        
        print(f"\nTotal matches: {len(ml_data):,}")
        print(f"Total features: {len(ml_data.columns)}")
        
        print(f"\nLeagues: {ml_data['league'].nunique()}")
        print(f"Countries: {ml_data['country'].nunique()}")
        print(f"Seasons: {ml_data['season'].nunique()}")
        print(f"Unique teams: {ml_data['home_team'].nunique() + ml_data['away_team'].nunique()}")
        
        print("\nResult distribution:")
        result_counts = ml_data['result'].value_counts()
        for result, count in result_counts.items():
            pct = (count / len(ml_data)) * 100
            result_name = {'H': 'Home Win', 'D': 'Draw', 'A': 'Away Win'}[result]
            print(f"  {result_name}: {count:,} ({pct:.1f}%)")
        
        print("\nMissing values:")
        missing = ml_data.isnull().sum()
        missing = missing[missing > 0].sort_values(ascending=False)
        if len(missing) > 0:
            for col, count in missing.head(10).items():
                pct = (count / len(ml_data)) * 100
                print(f"  {col}: {count:,} ({pct:.1f}%)")
        else:
            print("  No missing values!")
        
        print("\nData types:")
        dtype_counts = ml_data.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            print(f"  {dtype}: {count} columns")
        
        print("\n" + "=" * 70)
    
    def run(self):
        """Run complete cleaning pipeline"""
        print("=" * 70)
        print("FOOTBALL DATA CLEANING PIPELINE")
        print("=" * 70)
        
        try:
            self.connect()
            
            # Load data
            matches_df, stats_df = self.load_data()
            
            # Clean data
            matches_df = self.clean_matches(matches_df)
            stats_df = self.clean_statistics(stats_df)
            
            # Create ML dataset
            ml_data = self.create_ml_dataset(matches_df, stats_df)
            
            # Save clean data
            ml_data = self.save_clean_data(ml_data)
            
            # Generate report
            self.generate_report(ml_data)
            
            print("\n✅ Data cleaning completed successfully!")
            
            return ml_data
            
        finally:
            self.close()

def main():
    cleaner = FootballDataCleaner()
    ml_data = cleaner.run()
    
    print("\nCleaned data is ready for ML training!")
    print("Files created:")
    print("  - clean_football_data.csv")
    print("  - clean_football_data.db")

if __name__ == "__main__":
    main()
