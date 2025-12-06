#!/usr/bin/env python3
"""
Quick match prediction script
Run from project root
"""
import sys
sys.path.insert(0, 'models')

from predict import MatchPredictor

def main():
    predictor = MatchPredictor(
        model_path='models/football_predictor.pkl',
        db_path='data/football_data.db'
    )
    
    # Example predictions
    print("\n" + "="*70)
    print("EXAMPLE PREDICTIONS")
    print("="*70)
    
    # Premier League
    predictor.predict_match(
        home_team='Liverpool',
        away_team='Manchester City',
        league='Premier League',
        season='2024'
    )
    
    # La Liga
    predictor.predict_match(
        home_team='Real Madrid',
        away_team='Barcelona',
        league='La Liga',
        season='2024'
    )

if __name__ == "__main__":
    main()
