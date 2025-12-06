#!/usr/bin/env python3
"""
Test predictions for upcoming matches (Sun 07/12)
"""
import sys
sys.path.insert(0, 'models')

from predict import MatchPredictor

def main():
    predictor = MatchPredictor(
        model_path='models/football_predictor.pkl',
        db_path='data/football_data.db'
    )
    
    print("\n" + "="*70)
    print("MATCH PREDICTIONS FOR SUNDAY 07/12")
    print("="*70)
    
    # Match 1: Brighton vs West Ham (Premier League)
    print("\n" + "="*70)
    print("MATCH 1 - 5:00 PM")
    print("="*70)
    predictor.predict_match(
        home_team='Brighton',
        away_team='West Ham',
        league='Premier League',
        season='2024'
    )
    
    # Match 2: Real Madrid vs Celta de Vigo (La Liga)
    print("\n" + "="*70)
    print("MATCH 2 - 11:00 PM")
    print("="*70)
    predictor.predict_match(
        home_team='Real Madrid',
        away_team='Celta Vigo',
        league='La Liga',
        season='2024'
    )
    
    # Match 3: Fulham vs Crystal Palace (Premier League)
    print("\n" + "="*70)
    print("MATCH 3 - 7:30 PM")
    print("="*70)
    predictor.predict_match(
        home_team='Fulham',
        away_team='Crystal Palace',
        league='Premier League',
        season='2024'
    )
    
    # Match 4: Borussia Dortmund vs TSG Hoffenheim (Bundesliga)
    print("\n" + "="*70)
    print("MATCH 4 - 7:30 PM")
    print("="*70)
    predictor.predict_match(
        home_team='Borussia Dortmund',
        away_team='TSG Hoffenheim',
        league='Bundesliga',
        season='2024'
    )
    
    # Match 5: Cagliari vs AS Roma (Serie A)
    print("\n" + "="*70)
    print("MATCH 5 - 5:00 PM")
    print("="*70)
    predictor.predict_match(
        home_team='Cagliari',
        away_team='Roma',
        league='Serie A',
        season='2024'
    )
    
    print("\n" + "="*70)
    print("ALL PREDICTIONS COMPLETED")
    print("="*70)

if __name__ == "__main__":
    main()
