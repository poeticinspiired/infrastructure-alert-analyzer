from flask import Blueprint, request, jsonify
import json
import numpy as np
from datetime import datetime, timedelta

predictions_bp = Blueprint('predictions', __name__)

@predictions_bp.route('/deployment-risk', methods=['POST'])
def predict_deployment_risk():
    """Predict the likelihood of a production deployment resulting in emergency reversion"""
    data = request.get_json()
    
    # Extract deployment features
    features = {
        'code_changes': data.get('code_changes', 0),
        'test_coverage': data.get('test_coverage', 0.0),
        'previous_failures': data.get('previous_failures', 0),
        'deployment_time': data.get('deployment_time', 'weekday'),
        'team_experience': data.get('team_experience', 'senior'),
        'code_complexity': data.get('code_complexity', 'medium'),
        'dependencies_changed': data.get('dependencies_changed', 0)
    }
    
    # Mock ML prediction - replace with actual trained model
    risk_score = calculate_risk_score(features)
    
    # Risk categories
    if risk_score < 0.3:
        risk_level = 'low'
        recommendation = 'Proceed with deployment'
    elif risk_score < 0.7:
        risk_level = 'medium'
        recommendation = 'Consider additional testing before deployment'
    else:
        risk_level = 'high'
        recommendation = 'Recommend postponing deployment for further review'
    
    return jsonify({
        'risk_score': round(risk_score, 3),
        'risk_level': risk_level,
        'recommendation': recommendation,
        'contributing_factors': get_contributing_factors(features),
        'confidence': 0.89,
        'model_version': '1.2.0'
    })

@predictions_bp.route('/historical-analysis', methods=['GET'])
def get_historical_analysis():
    """Get historical deployment success/failure analysis"""
    # Mock historical data
    historical_data = {
        'total_deployments': 1247,
        'successful_deployments': 1089,
        'failed_deployments': 158,
        'success_rate': 87.3,
        'trend_analysis': {
            'last_30_days': {
                'deployments': 45,
                'success_rate': 91.1,
                'trend': 'improving'
            },
            'last_90_days': {
                'deployments': 142,
                'success_rate': 88.7,
                'trend': 'stable'
            }
        },
        'risk_factors': [
            {'factor': 'High code complexity', 'impact': 0.23},
            {'factor': 'Weekend deployments', 'impact': 0.18},
            {'factor': 'Low test coverage', 'impact': 0.31},
            {'factor': 'Multiple dependency changes', 'impact': 0.15}
        ]
    }
    
    return jsonify(historical_data)

@predictions_bp.route('/model-metrics', methods=['GET'])
def get_model_metrics():
    """Get ML model performance metrics"""
    metrics = {
        'model_name': 'DeploymentRiskPredictor',
        'version': '1.2.0',
        'training_date': '2024-01-01T00:00:00Z',
        'performance': {
            'accuracy': 0.892,
            'precision': 0.867,
            'recall': 0.834,
            'f1_score': 0.850,
            'auc_roc': 0.915
        },
        'feature_importance': [
            {'feature': 'test_coverage', 'importance': 0.28},
            {'feature': 'code_complexity', 'importance': 0.23},
            {'feature': 'previous_failures', 'importance': 0.19},
            {'feature': 'code_changes', 'importance': 0.16},
            {'feature': 'team_experience', 'importance': 0.14}
        ],
        'training_data_size': 5000,
        'last_retrained': '2024-01-01T00:00:00Z'
    }
    
    return jsonify(metrics)

def calculate_risk_score(features):
    """Calculate deployment risk score based on features"""
    # Mock calculation - replace with actual trained model
    score = 0.0
    
    # Code changes impact
    score += min(features['code_changes'] / 100, 0.3)
    
    # Test coverage impact (inverse relationship)
    score += (1 - features['test_coverage']) * 0.4
    
    # Previous failures impact
    score += min(features['previous_failures'] / 10, 0.2)
    
    # Deployment time impact
    if features['deployment_time'] == 'weekend':
        score += 0.15
    elif features['deployment_time'] == 'evening':
        score += 0.1
    
    # Team experience impact
    if features['team_experience'] == 'junior':
        score += 0.1
    elif features['team_experience'] == 'mixed':
        score += 0.05
    
    # Code complexity impact
    complexity_scores = {'low': 0.0, 'medium': 0.1, 'high': 0.2}
    score += complexity_scores.get(features['code_complexity'], 0.1)
    
    return min(score, 1.0)

def get_contributing_factors(features):
    """Get factors contributing to risk score"""
    factors = []
    
    if features['test_coverage'] < 0.8:
        factors.append('Low test coverage')
    
    if features['code_changes'] > 50:
        factors.append('High number of code changes')
    
    if features['previous_failures'] > 2:
        factors.append('Recent deployment failures')
    
    if features['deployment_time'] == 'weekend':
        factors.append('Weekend deployment')
    
    if features['team_experience'] == 'junior':
        factors.append('Junior team experience')
    
    if features['code_complexity'] == 'high':
        factors.append('High code complexity')
    
    return factors
