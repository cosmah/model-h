#!/usr/bin/env python3
"""
Match Prediction Interface
Load trained model and make predictions
"""
import joblib
import pandas as pd
import numpy as np
import sqlite3

class MatchPredictor:
    def __init__(self, model_path='football_predictor.pkl', db_path='../data/football_data.db'):
        self.model_path = model_path
        self.db_path = db_path
        self.model_data = None
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.load_model()
    
    def load_model(self):
        """Load trained model"""
        try:
            self.model_data = joblib.load(self.model_path)
            self.model = self.model_data['model']
            self.scaler = self.model_data['scaler']
            self.feature_columns = self.model_data['feature_columns']
            print(f"✓ Model loaded from {self.model_path}")
        except FileNotFoundError:
            print(f"Error: Model file '{self.model_path}' not found!")
            print("Please run 'python train_model.py' first to train the model.")
            raise
    
    def get_team_stats(self, team_name, league, season, db_path=None):
        """Get team statistics from database"""
        if db_path is None:
            db_path = self.db_path
        conn = sqlite3.connect(db_path)
        
        query = """
            SELECT 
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
            WHERE team = ? AND league = ? AND season = ?
        """
        
        df = pd.read_sql_query(query, conn, params=(team_name, league, season))
        conn.close()
        
        if len(df) == 0:
            return None
        
        stats = df.iloc[0].to_dict()
        
        # Handle NULL values - replace with 0
        for key in stats:
            if stats[key] is None or pd.isna(stats[key]):
                stats[key] = 0
        
        # Calculate derived metrics
        mp = stats['matches_played']
        if mp > 0:
            stats['win_rate'] = stats['wins'] / mp
            stats['draw_rate'] = stats['draws'] / mp
            stats['avg_gf'] = stats['goals_for'] / mp
            stats['avg_ga'] = stats['goals_against'] / mp
            stats['ppg'] = stats['points'] / mp
            stats['home_wr'] = stats['home_wins'] / (mp / 2) if mp > 0 else 0
            stats['away_wr'] = stats['away_wins'] / (mp / 2) if mp > 0 else 0
        else:
            stats['win_rate'] = 0
            stats['draw_rate'] = 0
            stats['avg_gf'] = 0
            stats['avg_ga'] = 0
            stats['ppg'] = 0
            stats['home_wr'] = 0
            stats['away_wr'] = 0
        
        return stats
    
    def predict_match(self, home_team, away_team, league, season='2024'):
        """Predict match outcome"""
        print(f"\n{'='*70}")
        print(f"MATCH PREDICTION")
        print(f"{'='*70}")
        print(f"League: {league}")
        print(f"Season: {season}")
        print(f"Home: {home_team}")
        print(f"Away: {away_team}")
        print(f"{'='*70}")
        
        # Get team statistics
        home_stats = self.get_team_stats(home_team, league, season)
        away_stats = self.get_team_stats(away_team, league, season)
        
        if home_stats is None:
            print(f"\n❌ Error: No statistics found for {home_team} in {league} {season}")
            return None
        
        if away_stats is None:
            print(f"\n❌ Error: No statistics found for {away_team} in {league} {season}")
            return None
        
        # Build feature vector
        features = []
        
        for col in self.feature_columns:
            if col.startswith('home_'):
                stat_name = col.replace('home_', '')
                features.append(home_stats.get(stat_name, 0))
            elif col.startswith('away_'):
                stat_name = col.replace('away_', '')
                features.append(away_stats.get(stat_name, 0))
            elif col == 'position_diff':
                features.append(home_stats.get('position', 0) - away_stats.get('position', 0))
            elif col == 'points_diff':
                features.append(home_stats.get('points', 0) - away_stats.get('points', 0))
            elif col == 'form_diff':
                features.append(home_stats.get('ppg', 0) - away_stats.get('ppg', 0))
            elif col == 'attack_diff':
                features.append(home_stats.get('avg_gf', 0) - away_stats.get('avg_gf', 0))
            elif col == 'defense_diff':
                features.append(away_stats.get('avg_ga', 0) - home_stats.get('avg_ga', 0))
            else:
                features.append(0)
        
        # Scale features
        features_scaled = self.scaler.transform([features])
        
        # Predict
        prediction = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]
        
        # Get class labels
        classes = self.model.classes_
        
        result_map = {'H': 'Home Win', 'D': 'Draw', 'A': 'Away Win'}
        
        print(f"\n🎯 PREDICTION: {result_map[prediction]}")
        print(f"\n📊 PROBABILITIES:")
        
        # Sort by probability
        prob_dict = {cls: prob for cls, prob in zip(classes, probabilities)}
        sorted_probs = sorted(prob_dict.items(), key=lambda x: x[1], reverse=True)
        
        for cls, prob in sorted_probs:
            bar_length = int(prob * 40)
            bar = '█' * bar_length
            print(f"  {result_map[cls]:12} {prob:6.2%} {bar}")
        
        print(f"\n📈 TEAM FORM:")
        print(f"  {home_team:20} Position: {home_stats['position']:2.0f}  Points: {home_stats['points']:3.0f}  PPG: {home_stats['ppg']:.2f}")
        print(f"  {away_team:20} Position: {away_stats['position']:2.0f}  Points: {away_stats['points']:3.0f}  PPG: {away_stats['ppg']:.2f}")
        
        print(f"\n{'='*70}")
        
        return {
            'prediction': prediction,
            'prediction_label': result_map[prediction],
            'probabilities': prob_dict,
            'home_stats': home_stats,
            'away_stats': away_stats
        }
    
    def predict_multiple(self, matches):
        """Predict multiple matches"""
        results = []
        
        for match in matches:
            result = self.predict_match(
                match['home_team'],
                match['away_team'],
                match['league'],
                match.get('season', '2024')
            )
            
            if result:
                results.append({
                    'home_team': match['home_team'],
                    'away_team': match['away_team'],
                    'prediction': result['prediction_label'],
                    'confidence': max(result['probabilities'].values())
                })
        
        return results

def main():
    """Example usage"""
    predictor = MatchPredictor()
    
    # Example predictions
    print("\n" + "="*70)
    print("EXAMPLE PREDICTIONS")
    print("="*70)
    
    # Premier League example
    predictor.predict_match(
        home_team='Liverpool',
        away_team='Manchester City',
        league='Premier League',
        season='2024'
    )
    
    # La Liga example
    predictor.predict_match(
        home_team='Real Madrid',
        away_team='Barcelona',
        league='La Liga',
        season='2024'
    )

if __name__ == "__main__":
    main()
