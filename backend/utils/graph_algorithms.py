import networkx as nx
from collections import deque, defaultdict
from typing import List, Dict, Set, Optional, Tuple
import json

class UnionFind:
    """
    Union-Find (Disjoint Set) data structure for grouping related alerts
    """
    
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n
    
    def find(self, x: int) -> int:
        """Find the root of the set containing x with path compression"""
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    
    def union(self, x: int, y: int) -> bool:
        """Union two sets containing x and y"""
        root_x = self.find(x)
        root_y = self.find(y)
        
        if root_x == root_y:
            return False
        
        # Union by rank
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1
        
        self.components -= 1
        return True
    
    def connected(self, x: int, y: int) -> bool:
        """Check if x and y are in the same connected component"""
        return self.find(x) == self.find(y)
    
    def get_components(self) -> Dict[int, List[int]]:
        """Get all connected components as a dictionary"""
        components = defaultdict(list)
        for i in range(len(self.parent)):
            components[self.find(i)].append(i)
        return dict(components)

class GraphAnalyzer:
    """
    Graph-based analyzer for infrastructure dependencies and alert relationships
    """
    
    def __init__(self):
        self.infrastructure_graph = self._create_sample_infrastructure_graph()
    
    def _create_sample_infrastructure_graph(self) -> nx.DiGraph:
        """Create a sample infrastructure dependency graph"""
        G = nx.DiGraph()
        
        # Add nodes (services)
        services = [
            ('web-server-01', {'type': 'web_server', 'criticality': 0.8}),
            ('web-server-02', {'type': 'web_server', 'criticality': 0.7}),
            ('load-balancer-01', {'type': 'load_balancer', 'criticality': 0.9}),
            ('database-01', {'type': 'database', 'criticality': 0.95}),
            ('database-02', {'type': 'database', 'criticality': 0.85}),
            ('cache-server-01', {'type': 'cache', 'criticality': 0.6}),
            ('storage-system-01', {'type': 'storage', 'criticality': 0.9}),
            ('kafka-broker-01', {'type': 'message_queue', 'criticality': 0.7}),
            ('monitoring-01', {'type': 'monitoring', 'criticality': 0.5}),
            ('api-gateway-01', {'type': 'gateway', 'criticality': 0.8})
        ]
        
        G.add_nodes_from(services)
        
        # Add edges (dependencies)
        dependencies = [
            ('load-balancer-01', 'web-server-01', {'weight': 3, 'type': 'routes_to'}),
            ('load-balancer-01', 'web-server-02', {'weight': 3, 'type': 'routes_to'}),
            ('web-server-01', 'database-01', {'weight': 5, 'type': 'depends_on'}),
            ('web-server-01', 'cache-server-01', {'weight': 3, 'type': 'depends_on'}),
            ('web-server-02', 'database-02', {'weight': 5, 'type': 'depends_on'}),
            ('web-server-02', 'cache-server-01', {'weight': 2, 'type': 'depends_on'}),
            ('database-01', 'storage-system-01', {'weight': 4, 'type': 'depends_on'}),
            ('database-02', 'storage-system-01', {'weight': 4, 'type': 'depends_on'}),
            ('web-server-01', 'kafka-broker-01', {'weight': 2, 'type': 'publishes_to'}),
            ('web-server-02', 'kafka-broker-01', {'weight': 2, 'type': 'publishes_to'}),
            ('api-gateway-01', 'web-server-01', {'weight': 4, 'type': 'routes_to'}),
            ('api-gateway-01', 'web-server-02', {'weight': 4, 'type': 'routes_to'}),
            ('monitoring-01', 'database-01', {'weight': 1, 'type': 'monitors'}),
            ('monitoring-01', 'web-server-01', {'weight': 1, 'type': 'monitors'})
        ]
        
        G.add_edges_from(dependencies)
        
        return G
    
    def find_affected_services_bfs(self, failed_service: str, max_depth: int = 3) -> List[Dict]:
        """
        Use BFS to find all services affected by a failure
        
        Args:
            failed_service: The service that has failed
            max_depth: Maximum depth to traverse (default: 3)
            
        Returns:
            List of affected services with their distance from the failed service
        """
        if failed_service not in self.infrastructure_graph:
            return []
        
        affected_services = []
        visited = set()
        queue = deque([(failed_service, 0)])  # (service, distance)
        visited.add(failed_service)
        
        while queue:
            current_service, distance = queue.popleft()
            
            if distance > 0:  # Don't include the failed service itself
                affected_services.append({
                    'service': current_service,
                    'distance': distance,
                    'impact_level': self._calculate_impact_level(distance),
                    'service_type': self.infrastructure_graph.nodes[current_service].get('type', 'unknown')
                })
            
            if distance < max_depth:
                # Find services that depend on the current service (reverse direction)
                for neighbor in self.infrastructure_graph.predecessors(current_service):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, distance + 1))
        
        return sorted(affected_services, key=lambda x: (x['distance'], x['service']))
    
    def _calculate_impact_level(self, distance: int) -> str:
        """Calculate impact level based on distance from failed service"""
        if distance == 1:
            return 'high'
        elif distance == 2:
            return 'medium'
        else:
            return 'low'
    
    def group_related_alerts(self, alerts: List[Dict]) -> List[Dict]:
        """
        Group related alerts using Union-Find algorithm based on service dependencies
        
        Args:
            alerts: List of alert dictionaries
            
        Returns:
            List of alert groups
        """
        if not alerts:
            return []
        
        # Create mapping from service to alert index
        service_to_alerts = defaultdict(list)
        for i, alert in enumerate(alerts):
            service = alert.get('service', '')
            if service:
                service_to_alerts[service].append(i)
        
        # Initialize Union-Find
        n = len(alerts)
        uf = UnionFind(n)
        
        # Group alerts based on service dependencies
        for i in range(n):
            for j in range(i + 1, n):
                service_i = alerts[i].get('service', '')
                service_j = alerts[j].get('service', '')
                
                if self._are_services_related(service_i, service_j):
                    uf.union(i, j)
        
        # Create groups
        components = uf.get_components()
        grouped_alerts = []
        
        for group_id, alert_indices in components.items():
            if len(alert_indices) > 0:
                group_alerts = [alerts[i] for i in alert_indices]
                group = {
                    'group_id': group_id,
                    'alerts': group_alerts,
                    'size': len(group_alerts),
                    'severity': self._determine_group_severity(group_alerts),
                    'services': list(set(alert.get('service', '') for alert in group_alerts if alert.get('service')))
                }
                grouped_alerts.append(group)
        
        return sorted(grouped_alerts, key=lambda x: (-x['size'], x['severity']))
    
    def _are_services_related(self, service1: str, service2: str) -> bool:
        """Check if two services are related (connected in the dependency graph)"""
        if not service1 or not service2 or service1 == service2:
            return False
        
        if service1 not in self.infrastructure_graph or service2 not in self.infrastructure_graph:
            return False
        
        # Check if there's a path between services (in either direction)
        try:
            return (nx.has_path(self.infrastructure_graph, service1, service2) or 
                   nx.has_path(self.infrastructure_graph, service2, service1))
        except nx.NetworkXError:
            return False
    
    def _determine_group_severity(self, alerts: List[Dict]) -> str:
        """Determine the overall severity of an alert group"""
        severity_levels = {'critical': 3, 'warning': 2, 'info': 1, 'healthy': 0}
        
        max_severity = 0
        for alert in alerts:
            severity = alert.get('severity', 'info')
            max_severity = max(max_severity, severity_levels.get(severity, 0))
        
        for level, value in severity_levels.items():
            if value == max_severity:
                return level
        
        return 'info'
    
    def find_root_cause(self, alert_ids: List[int]) -> Dict:
        """
        Find the root cause of a group of alerts using graph analysis
        
        Args:
            alert_ids: List of alert IDs to analyze
            
        Returns:
            Root cause analysis results
        """
        # This is a simplified mock implementation
        # In a real system, this would analyze the dependency graph and alert patterns
        
        root_cause = {
            'most_likely_cause': 'database-01',
            'cause_type': 'infrastructure_failure',
            'confidence': 0.87,
            'reasoning': 'Database-01 is a critical dependency for multiple affected services',
            'recommended_actions': [
                'Check database-01 health and connectivity',
                'Review database performance metrics',
                'Consider failing over to database-02 if available',
                'Investigate storage-system-01 for underlying issues'
            ],
            'affected_service_chain': [
                'database-01',
                'web-server-01',
                'load-balancer-01'
            ]
        }
        
        return root_cause
    
    def find_dependency_path(self, source: str, target: str) -> Optional[List[str]]:
        """
        Find the shortest dependency path between two services
        
        Args:
            source: Source service
            target: Target service
            
        Returns:
            List of services in the path, or None if no path exists
        """
        if (source not in self.infrastructure_graph or 
            target not in self.infrastructure_graph):
            return None
        
        try:
            return nx.shortest_path(self.infrastructure_graph, source, target)
        except nx.NetworkXNoPath:
            return None
    
    def calculate_service_criticality(self) -> List[Dict]:
        """
        Calculate service criticality using betweenness centrality
        
        Returns:
            List of services sorted by criticality
        """
        centrality = nx.betweenness_centrality(self.infrastructure_graph)
        
        critical_services = []
        for service, centrality_score in centrality.items():
            service_data = self.infrastructure_graph.nodes[service]
            critical_services.append({
                'service': service,
                'centrality_score': round(centrality_score, 4),
                'service_type': service_data.get('type', 'unknown'),
                'base_criticality': service_data.get('criticality', 0.5),
                'combined_score': round((centrality_score + service_data.get('criticality', 0.5)) / 2, 4)
            })
        
        return sorted(critical_services, key=lambda x: x['combined_score'], reverse=True)
    
    def get_graph_statistics(self) -> Dict:
        """Get statistics about the infrastructure graph"""
        return {
            'total_services': self.infrastructure_graph.number_of_nodes(),
            'total_dependencies': self.infrastructure_graph.number_of_edges(),
            'average_degree': sum(dict(self.infrastructure_graph.degree()).values()) / self.infrastructure_graph.number_of_nodes(),
            'is_connected': nx.is_weakly_connected(self.infrastructure_graph),
            'number_of_components': nx.number_weakly_connected_components(self.infrastructure_graph),
            'service_types': self._count_service_types()
        }
    
    def _count_service_types(self) -> Dict[str, int]:
        """Count services by type"""
        type_counts = defaultdict(int)
        for node, data in self.infrastructure_graph.nodes(data=True):
            service_type = data.get('type', 'unknown')
            type_counts[service_type] += 1
        return dict(type_counts)
