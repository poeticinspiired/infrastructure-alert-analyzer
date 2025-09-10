from flask import Blueprint, request, jsonify
from utils.graph_algorithms import GraphAnalyzer
import json

alerts_bp = Blueprint('alerts', __name__)

@alerts_bp.route('/', methods=['GET'])
def get_alerts():
    """Get all infrastructure alerts"""
    # Mock data - replace with actual database query
    alerts = [
        {
            'id': 1,
            'severity': 'critical',
            'service': 'web-server-01',
            'message': 'High CPU usage detected',
            'timestamp': '2024-01-10T10:00:00Z',
            'dependencies': ['database-01', 'cache-server-01']
        },
        {
            'id': 2,
            'severity': 'warning',
            'service': 'database-01',
            'message': 'Slow query performance',
            'timestamp': '2024-01-10T10:05:00Z',
            'dependencies': ['storage-system-01']
        },
        {
            'id': 3,
            'severity': 'critical',
            'service': 'cache-server-01',
            'message': 'Memory usage at 95%',
            'timestamp': '2024-01-10T10:03:00Z',
            'dependencies': []
        }
    ]
    
    return jsonify({
        'alerts': alerts,
        'count': len(alerts)
    })

@alerts_bp.route('/grouped', methods=['GET'])
def get_grouped_alerts():
    """Get alerts grouped by their contextual relationships"""
    analyzer = GraphAnalyzer()
    
    # Mock alert data
    alerts = [
        {'id': 1, 'service': 'web-server-01', 'severity': 'critical', 'dependencies': ['database-01', 'cache-server-01']},
        {'id': 2, 'service': 'database-01', 'severity': 'warning', 'dependencies': ['storage-system-01']},
        {'id': 3, 'service': 'cache-server-01', 'severity': 'critical', 'dependencies': []}
    ]
    
    # Group related alerts using graph algorithms
    grouped_alerts = analyzer.group_related_alerts(alerts)
    
    return jsonify({
        'grouped_alerts': grouped_alerts,
        'groups_count': len(grouped_alerts)
    })

@alerts_bp.route('/root-cause', methods=['POST'])
def analyze_root_cause():
    """Analyze root cause of alert groups using graph traversal"""
    data = request.get_json()
    alert_ids = data.get('alert_ids', [])
    
    analyzer = GraphAnalyzer()
    
    # Mock analysis - replace with actual root cause analysis
    root_cause_analysis = analyzer.find_root_cause(alert_ids)
    
    return jsonify({
        'root_cause': root_cause_analysis,
        'confidence': 0.87,
        'affected_services': ['web-server-01', 'database-01', 'cache-server-01']
    })

@alerts_bp.route('/<int:alert_id>', methods=['GET'])
def get_alert_details(alert_id):
    """Get detailed information about a specific alert"""
    # Mock detailed alert data
    alert_detail = {
        'id': alert_id,
        'severity': 'critical',
        'service': 'web-server-01',
        'message': 'High CPU usage detected',
        'timestamp': '2024-01-10T10:00:00Z',
        'metrics': {
            'cpu_usage': 89.5,
            'memory_usage': 67.2,
            'response_time': 2.3
        },
        'dependencies': [
            {'service': 'database-01', 'relationship': 'depends_on'},
            {'service': 'cache-server-01', 'relationship': 'depends_on'}
        ],
        'related_alerts': [2, 3]
    }
    
    return jsonify(alert_detail)
