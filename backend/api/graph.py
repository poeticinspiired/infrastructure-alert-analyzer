from flask import Blueprint, request, jsonify
from utils.graph_algorithms import GraphAnalyzer
import json

graph_bp = Blueprint('graph', __name__)

@graph_bp.route('/infrastructure', methods=['GET'])
def get_infrastructure_graph():
    """Get the complete infrastructure dependency graph"""
    # Mock infrastructure graph data
    graph_data = {
        'nodes': [
            {'id': 'web-server-01', 'type': 'web_server', 'status': 'critical', 'metrics': {'cpu': 89, 'memory': 67}},
            {'id': 'web-server-02', 'type': 'web_server', 'status': 'healthy', 'metrics': {'cpu': 45, 'memory': 34}},
            {'id': 'load-balancer-01', 'type': 'load_balancer', 'status': 'healthy', 'metrics': {'throughput': 1200}},
            {'id': 'database-01', 'type': 'database', 'status': 'warning', 'metrics': {'connections': 85, 'query_time': 2.3}},
            {'id': 'database-02', 'type': 'database', 'status': 'healthy', 'metrics': {'connections': 23, 'query_time': 0.8}},
            {'id': 'cache-server-01', 'type': 'cache', 'status': 'critical', 'metrics': {'memory': 95, 'hit_rate': 0.67}},
            {'id': 'storage-system-01', 'type': 'storage', 'status': 'healthy', 'metrics': {'usage': 67, 'iops': 450}},
            {'id': 'kafka-broker-01', 'type': 'message_queue', 'status': 'healthy', 'metrics': {'lag': 12, 'throughput': 850}}
        ],
        'edges': [
            {'source': 'load-balancer-01', 'target': 'web-server-01', 'type': 'routes_to', 'weight': 1},
            {'source': 'load-balancer-01', 'target': 'web-server-02', 'type': 'routes_to', 'weight': 1},
            {'source': 'web-server-01', 'target': 'database-01', 'type': 'depends_on', 'weight': 3},
            {'source': 'web-server-01', 'target': 'cache-server-01', 'type': 'depends_on', 'weight': 2},
            {'source': 'web-server-02', 'target': 'database-02', 'type': 'depends_on', 'weight': 3},
            {'source': 'database-01', 'target': 'storage-system-01', 'type': 'depends_on', 'weight': 2},
            {'source': 'database-02', 'target': 'storage-system-01', 'type': 'depends_on', 'weight': 2},
            {'source': 'web-server-01', 'target': 'kafka-broker-01', 'type': 'publishes_to', 'weight': 1},
            {'source': 'web-server-02', 'target': 'kafka-broker-01', 'type': 'publishes_to', 'weight': 1}
        ]
    }
    
    return jsonify(graph_data)

@graph_bp.route('/affected-services', methods=['POST'])
def get_affected_services():
    """Get services affected by a failure using BFS traversal"""
    data = request.get_json()
    failed_service = data.get('service_id')
    
    analyzer = GraphAnalyzer()
    
    # Get affected services using BFS
    affected_services = analyzer.find_affected_services_bfs(failed_service)
    
    return jsonify({
        'failed_service': failed_service,
        'affected_services': affected_services,
        'total_affected': len(affected_services),
        'severity_assessment': calculate_impact_severity(affected_services)
    })

@graph_bp.route('/dependency-path', methods=['POST'])
def find_dependency_path():
    """Find dependency path between two services"""
    data = request.get_json()
    source = data.get('source')
    target = data.get('target')
    
    analyzer = GraphAnalyzer()
    
    # Find path between services
    path = analyzer.find_dependency_path(source, target)
    
    return jsonify({
        'source': source,
        'target': target,
        'path': path,
        'path_length': len(path) - 1 if path else 0,
        'exists': path is not None
    })

@graph_bp.route('/critical-services', methods=['GET'])
def get_critical_services():
    """Get services that are critical to system operation (high centrality)"""
    analyzer = GraphAnalyzer()
    
    # Calculate centrality metrics
    critical_services = analyzer.calculate_service_criticality()
    
    return jsonify({
        'critical_services': critical_services,
        'analysis_method': 'betweenness_centrality',
        'threshold': 0.1
    })

@graph_bp.route('/visualization-data', methods=['GET'])
def get_visualization_data():
    """Get data formatted for D3.js visualization"""
    # Get infrastructure graph
    graph_data = get_infrastructure_graph().get_json()
    
    # Format for D3.js
    d3_data = {
        'nodes': [
            {
                **node,
                'group': get_node_group(node['type']),
                'size': get_node_size(node['status']),
                'color': get_node_color(node['status'])
            }
            for node in graph_data['nodes']
        ],
        'links': [
            {
                **edge,
                'strength': edge['weight'] * 0.3,
                'distance': 100 - (edge['weight'] * 20)
            }
            for edge in graph_data['edges']
        ]
    }
    
    return jsonify(d3_data)

def calculate_impact_severity(affected_services):
    """Calculate the severity of impact based on affected services"""
    if len(affected_services) >= 5:
        return 'critical'
    elif len(affected_services) >= 3:
        return 'high'
    elif len(affected_services) >= 1:
        return 'medium'
    else:
        return 'low'

def get_node_group(node_type):
    """Get node group for D3.js visualization"""
    groups = {
        'web_server': 1,
        'database': 2,
        'cache': 3,
        'storage': 4,
        'load_balancer': 5,
        'message_queue': 6
    }
    return groups.get(node_type, 0)

def get_node_size(status):
    """Get node size based on status for visualization"""
    sizes = {
        'critical': 20,
        'warning': 15,
        'healthy': 10
    }
    return sizes.get(status, 10)

def get_node_color(status):
    """Get node color based on status"""
    colors = {
        'critical': '#ff4444',
        'warning': '#ffaa00',
        'healthy': '#44ff44'
    }
    return colors.get(status, '#888888')
