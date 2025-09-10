#!/usr/bin/env python3
"""
Training script for Infrastructure Alert Analyzer ML models
"""

import os
import sys
import json
from datetime import datetime

# Add the models directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'models'))

from deployment_risk_predictor import DeploymentRiskPredictor, generate_sample_training_data

def train_deployment_risk_model():
    """Train the deployment risk prediction model"""
    print("=" * 60)
    print("Training Deployment Risk Prediction Model")
    print("=" * 60)
    
    # Initialize model
    predictor = DeploymentRiskPredictor()
    
    # Generate training data
    print("Generating training data...")
    training_data, labels = generate_sample_training_data(n_samples=5000)
    
    # Train model
    metrics = predictor.train(training_data, labels)
    
    # Save model
    model_dir = os.path.join(os.path.dirname(__file__), '..', 'models', 'saved_models')
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'deployment_risk_predictor.pkl')
    predictor.save_model(model_path)
    
    # Save training metrics
    metrics_data = {
        'model_name': 'DeploymentRiskPredictor',
        'training_date': datetime.now().isoformat(),
        'training_samples': len(training_data),
        'metrics': metrics,
        'feature_importance': predictor.get_feature_importance()
    }
    
    metrics_path = os.path.join(model_dir, 'deployment_risk_metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics_data, f, indent=2)
    
    print(f"\\nTraining completed successfully!")
    print(f"Model saved to: {model_path}")
    print(f"Metrics saved to: {metrics_path}")
    
    return metrics

def test_trained_model():
    """Test the trained model with sample data"""
    print("\\n" + "=" * 60)
    print("Testing Trained Model")
    print("=" * 60)
    
    # Load model
    predictor = DeploymentRiskPredictor()
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'saved_models', 'deployment_risk_predictor.pkl')
    
    try:
        predictor.load_model(model_path)
        
        # Test cases
        test_cases = [
            {
                'name': 'Low Risk Deployment',
                'features': {
                    'code_changes': 10,
                    'test_coverage': 0.95,
                    'previous_failures': 0,
                    'deployment_time': 'weekday',
                    'team_experience': 'senior',
                    'code_complexity': 'low',
                    'dependencies_changed': 1
                }
            },
            {
                'name': 'High Risk Deployment',
                'features': {
                    'code_changes': 150,
                    'test_coverage': 0.6,
                    'previous_failures': 3,
                    'deployment_time': 'weekend',
                    'team_experience': 'junior',
                    'code_complexity': 'high',
                    'dependencies_changed': 15
                }
            },
            {
                'name': 'Medium Risk Deployment',
                'features': {
                    'code_changes': 50,
                    'test_coverage': 0.8,
                    'previous_failures': 1,
                    'deployment_time': 'weekday',
                    'team_experience': 'senior',
                    'code_complexity': 'medium',
                    'dependencies_changed': 5
                }
            }
        ]
        
        print("\\nTesting model with sample deployments:\\n")
        
        for test_case in test_cases:
            prediction = predictor.predict_risk(test_case['features'])
            print(f"{test_case['name']}:")
            print(f"  Risk Score: {prediction['risk_score']:.3f}")
            print(f"  Risk Level: {prediction['risk_level'].upper()}")
            print()
            
    except FileNotFoundError:
        print("Trained model not found. Please run training first.")

def main():
    """Main training pipeline"""
    print("Infrastructure Alert Analyzer - ML Model Training")
    print("=" * 60)
    
    try:
        # Train deployment risk model
        metrics = train_deployment_risk_model()
        
        # Test the trained model
        test_trained_model()
        
        print("\\n" + "=" * 60)
        print("All training completed successfully!")
        print(f"Model Accuracy: {metrics['accuracy']:.3f}")
        print(f"Model AUC-ROC: {metrics['auc_roc']:.3f}")
        print("=" * 60)
        
    except Exception as e:
        print(f"Training failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
