import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import joblib
import os
from datetime import datetime

class DeploymentRiskPredictor:
    """
    Machine Learning model to predict the likelihood of a production deployment 
    resulting in emergency reversion.
    """
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = [
            'code_changes', 'test_coverage', 'previous_failures',
            'deployment_time_encoded', 'team_experience_encoded', 
            'code_complexity_encoded', 'dependencies_changed'
        ]
        self.is_trained = False
        
    def preprocess_features(self, data):
        """Preprocess input features for training or prediction"""
        df = pd.DataFrame(data)
        
        # Encode categorical variables
        categorical_features = ['deployment_time', 'team_experience', 'code_complexity']
        
        for feature in categorical_features:
            if feature in df.columns:
                if feature not in self.label_encoders:
                    self.label_encoders[feature] = LabelEncoder()
                    encoded_values = self.label_encoders[feature].fit_transform(df[feature])
                else:
                    encoded_values = self.label_encoders[feature].transform(df[feature])
                
                df[f'{feature}_encoded'] = encoded_values
        
        # Select and reorder features
        feature_df = df[self.feature_names] if all(col in df.columns for col in self.feature_names) else df
        
        return feature_df
    
    def train(self, training_data, labels):
        """Train the deployment risk prediction model"""
        print("Training deployment risk prediction model...")
        
        # Preprocess features
        X = self.preprocess_features(training_data)
        y = np.array(labels)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train ensemble model
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred),
            'auc_roc': roc_auc_score(y_test, y_pred_proba)
        }
        
        print("Training completed!")
        print(f"Model performance metrics: {metrics}")
        
        self.is_trained = True
        return metrics
    
    def predict_risk(self, deployment_features):
        """Predict deployment risk for new deployment"""
        if not self.is_trained and self.model is None:
            raise ValueError("Model must be trained before making predictions")
        
        # Preprocess features
        X = self.preprocess_features([deployment_features])
        X_scaled = self.scaler.transform(X)
        
        # Make prediction
        risk_probability = self.model.predict_proba(X_scaled)[0, 1]
        risk_class = self.model.predict(X_scaled)[0]
        
        return {
            'risk_score': float(risk_probability),
            'risk_class': int(risk_class),
            'risk_level': self._get_risk_level(risk_probability)
        }
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if not self.is_trained:
            return None
        
        importances = self.model.feature_importances_
        feature_importance = [
            {'feature': name, 'importance': float(importance)}
            for name, importance in zip(self.feature_names, importances)
        ]
        
        return sorted(feature_importance, key=lambda x: x['importance'], reverse=True)
    
    def _get_risk_level(self, risk_score):
        """Convert risk score to risk level"""
        if risk_score < 0.3:
            return 'low'
        elif risk_score < 0.7:
            return 'medium'
        else:
            return 'high'
    
    def save_model(self, model_path):
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names,
            'trained_date': datetime.now().isoformat()
        }
        
        joblib.dump(model_data, model_path)
        print(f"Model saved to {model_path}")
    
    def load_model(self, model_path):
        """Load a trained model from disk"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        model_data = joblib.load(model_path)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        self.is_trained = True
        
        print(f"Model loaded from {model_path}")
        print(f"Model trained on: {model_data.get('trained_date', 'Unknown')}")

def generate_sample_training_data(n_samples=1000):
    """Generate sample training data for demonstration"""
    np.random.seed(42)
    
    data = []
    labels = []
    
    for _ in range(n_samples):
        # Generate features
        code_changes = np.random.randint(1, 200)
        test_coverage = np.random.uniform(0.3, 1.0)
        previous_failures = np.random.randint(0, 10)
        deployment_time = np.random.choice(['weekday', 'evening', 'weekend'])
        team_experience = np.random.choice(['junior', 'mixed', 'senior'])
        code_complexity = np.random.choice(['low', 'medium', 'high'])
        dependencies_changed = np.random.randint(0, 20)
        
        # Generate label based on risk factors
        risk_score = 0.0
        risk_score += min(code_changes / 100, 0.3)
        risk_score += (1 - test_coverage) * 0.4
        risk_score += min(previous_failures / 10, 0.2)
        
        if deployment_time == 'weekend':
            risk_score += 0.15
        elif deployment_time == 'evening':
            risk_score += 0.1
        
        if team_experience == 'junior':
            risk_score += 0.1
        elif team_experience == 'mixed':
            risk_score += 0.05
        
        complexity_scores = {'low': 0.0, 'medium': 0.1, 'high': 0.2}
        risk_score += complexity_scores[code_complexity]
        
        # Add some noise
        risk_score += np.random.normal(0, 0.1)
        risk_score = max(0, min(risk_score, 1))
        
        # Convert to binary label
        label = 1 if risk_score > 0.5 else 0
        
        data.append({
            'code_changes': code_changes,
            'test_coverage': test_coverage,
            'previous_failures': previous_failures,
            'deployment_time': deployment_time,
            'team_experience': team_experience,
            'code_complexity': code_complexity,
            'dependencies_changed': dependencies_changed
        })
        labels.append(label)
    
    return data, labels

if __name__ == "__main__":
    # Example usage
    predictor = DeploymentRiskPredictor()
    
    # Generate sample data
    training_data, labels = generate_sample_training_data()
    
    # Train model
    metrics = predictor.train(training_data, labels)
    
    # Test prediction
    test_deployment = {
        'code_changes': 75,
        'test_coverage': 0.85,
        'previous_failures': 1,
        'deployment_time': 'weekday',
        'team_experience': 'senior',
        'code_complexity': 'medium',
        'dependencies_changed': 3
    }
    
    prediction = predictor.predict_risk(test_deployment)
    print(f"Prediction for test deployment: {prediction}")
    
    # Show feature importance
    importance = predictor.get_feature_importance()
    print("Feature importance:", importance)
