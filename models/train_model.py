#!/usr/bin/env python3
"""
Football Match Prediction Model
Trains ML models to predict match outcomes
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import warnings
warnings.filterwarnings('ignore')

class FootballPredictor:
    def __init__(self, data_path='../data/clean_football_data.csv'):
        self.data_path = data_path
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.label_encoder = None
        
    def load_data(self):
        """Load cleaned data"""
        print("Loading cleaned data...")
        df = pd.read_csv(self.data_path)
        print(f"Loaded {len(df):,} matches")
        return df
    
    def prepare_features(self, df):
        """Prepare features for training"""
        print("\nPreparing features...")
        
        # Select feature columns
        feature_cols = [
            # Home team stats
            'home_position', 'home_points', 'home_win_rate', 'home_draw_rate',
            'home_avg_gf', 'home_avg_ga', 'home_ppg', 'home_home_wr',
            
            # Away team stats
            'away_position', 'away_points', 'away_win_rate', 'away_draw_rate',
            'away_avg_gf', 'away_avg_ga', 'away_ppg', 'away_away_wr',
            
            # Relative features
            'position_diff', 'points_diff', 'form_diff', 'attack_diff', 'defense_diff'
        ]
        
        # Filter to available columns
        available_cols = [col for col in feature_cols if col in df.columns]
        
        # Handle missing values
        X = df[available_cols].fillna(0)
        y = df['result']
        
        self.feature_columns = available_cols
        
        print(f"Features: {len(available_cols)}")
        print(f"Samples: {len(X):,}")
        
        return X, y
    
    def split_data(self, X, y, test_size=0.0):
        """Split data into train and test sets"""
        if test_size == 0.0:
            print(f"\nUsing ALL data for training: {len(X):,} matches")
            print("No test set - training on 100% of data")
            return X, X, y, y
        
        print(f"\nSplitting data (test size: {test_size*100:.0f}%)...")
        print(f"Using full dataset: {len(X):,} matches")
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"Training set: {len(X_train):,} matches")
        print(f"Test set: {len(X_test):,} matches")
        
        return X_train, X_test, y_train, y_test
    
    def scale_features(self, X_train, X_test):
        """Scale features"""
        print("\nScaling features...")
        
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled
    
    def train_models(self, X_train, y_train):
        """Train memory-efficient models on full dataset"""
        print("\nTraining models (memory-optimized for full dataset)...")
        print("-" * 70)
        
        # Memory-efficient models
        models = {
            'Logistic Regression': LogisticRegression(
                max_iter=300,
                random_state=42,
                multi_class='multinomial',
                solver='saga',  # More memory efficient than lbfgs
                n_jobs=1
            ),
            'Random Forest': RandomForestClassifier(
                n_estimators=100,  # Good balance
                max_depth=12,
                min_samples_split=50,  # Higher to reduce tree size
                min_samples_leaf=20,   # Higher to reduce tree size
                max_features='sqrt',   # Reduce memory
                random_state=42,
                n_jobs=2,  # Use 2 cores max
                warm_start=False,
                max_samples=0.8  # Use 80% of data per tree (reduces memory)
            )
        }
        
        best_score = 0
        best_model_name = None
        best_model = None
        
        for name, model in models.items():
            print(f"\n{name}:")
            print(f"  Training on {len(X_train):,} samples...")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Simple validation (no CV to save memory)
            train_score = model.score(X_train, y_train)
            print(f"  Training Accuracy: {train_score:.4f}")
            
            if train_score > best_score:
                best_score = train_score
                best_model_name = name
                best_model = model
        
        print("\n" + "-" * 70)
        print(f"Best model: {best_model_name} (Training Accuracy: {best_score:.4f})")
        
        self.model = best_model
        return best_model_name
    
    def evaluate_model(self, X_test, y_test, is_training_set=False):
        """Evaluate model performance"""
        print("\n" + "=" * 70)
        if is_training_set:
            print("MODEL TRAINING PERFORMANCE")
        else:
            print("MODEL EVALUATION")
        print("=" * 70)
        
        # Predictions
        y_pred = self.model.predict(X_test)
        
        # Accuracy
        accuracy = accuracy_score(y_test, y_pred)
        if is_training_set:
            print(f"\nTraining Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        else:
            print(f"\nTest Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(
            y_test, y_pred,
            target_names=['Away Win', 'Draw', 'Home Win'],
            digits=4
        ))
        
        # Confusion matrix
        print("Confusion Matrix:")
        cm = confusion_matrix(y_test, y_pred, labels=['A', 'D', 'H'])
        print("              Predicted")
        print("              A      D      H")
        print(f"Actual A   {cm[0][0]:5d}  {cm[0][1]:5d}  {cm[0][2]:5d}")
        print(f"       D   {cm[1][0]:5d}  {cm[1][1]:5d}  {cm[1][2]:5d}")
        print(f"       H   {cm[2][0]:5d}  {cm[2][1]:5d}  {cm[2][2]:5d}")
        
        # Feature importance (if available)
        if hasattr(self.model, 'feature_importances_'):
            print("\nTop 10 Most Important Features:")
            importances = self.model.feature_importances_
            indices = np.argsort(importances)[::-1][:10]
            
            for i, idx in enumerate(indices, 1):
                print(f"  {i}. {self.feature_columns[idx]}: {importances[idx]:.4f}")
        
        return accuracy
    
    def save_model(self, model_name='football_predictor'):
        """Save trained model"""
        print(f"\nSaving model as '{model_name}.pkl'...")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns
        }
        
        joblib.dump(model_data, f'{model_name}.pkl')
        print("Model saved successfully!")
    
    def predict_match(self, home_stats, away_stats):
        """Predict a single match outcome"""
        # Create feature vector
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
        
        print(f"\nPrediction: {result_map[prediction]}")
        print("Probabilities:")
        for cls, prob in zip(classes, probabilities):
            print(f"  {result_map[cls]}: {prob:.2%}")
        
        return prediction, probabilities
    
    def train(self, sample_size=None):
        """Complete training pipeline
        
        Args:
            sample_size: Optional max number of samples to use (for low-resource systems)
                        e.g., 30000 for faster training
        """
        print("=" * 70)
        print("FOOTBALL MATCH PREDICTION MODEL TRAINING")
        print("=" * 70)
        
        # Load data
        df = self.load_data()
        
        # Prepare features
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = self.split_data(X, y)
        
        # Scale features
        X_train_scaled, X_test_scaled = self.scale_features(X_train, X_test)
        
        # Train models
        best_model_name = self.train_models(X_train_scaled, y_train)
        
        # Evaluate (check if using same data for train/test)
        is_training_set = (len(X_train) == len(X_test))
        accuracy = self.evaluate_model(X_test_scaled, y_test, is_training_set=is_training_set)
        
        # Save model
        self.save_model('football_predictor')
        
        print("\n" + "=" * 70)
        print("✅ Training completed successfully!")
        print("=" * 70)
        print(f"Final Model: {best_model_name}")
        print(f"Training Accuracy: {accuracy:.4f}")
        print(f"Trained on: {len(X_train):,} matches")
        print("\nModel saved as: football_predictor.pkl")
        print("=" * 70)
        
        return accuracy

def main():
    predictor = FootballPredictor()
    predictor.train()

if __name__ == "__main__":
    main()
