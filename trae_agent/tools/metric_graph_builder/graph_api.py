"""
API Service for Dependency Graph
Provides services for SWE-Agent to query the dependency graph
"""

from typing import List, Dict, Optional
from trae_agent.tools.metric_graph_builder.dependency_graph import DependencyGraph, DependencyGraphBuilder, NodeType


class GraphAPIService:
    """API service to provide graph query capabilities for SWE-Agent"""
    
    def __init__(self, graph: DependencyGraph):
        self.graph = graph
    
    def query_node(self, node_name: str) -> Dict:
        """Query detailed information about a node"""
        node = self.graph.get_node_info(node_name)
        if not node:
            return {"error": f"Node '{node_name}' not found"}
        
        return {
            "name": node.name,
            "type": node.node_type.value,
            "data_type": node.data_type,
            "definition": node.definition,
            "source_file": node.source_file,
            "level": node.level,
            "is_public": node.is_public,
            "description": node.description,
            "direct_dependencies": list(self.graph.get_dependencies(node_name, recursive=False)),
            "direct_dependents": list(self.graph.get_dependents(node_name, recursive=False))
        }
    
    def query_dependencies(self, node_name: str, recursive: bool = True) -> Dict:
        """Query all dependencies of a node"""
        dependencies = self.graph.get_dependencies(node_name, recursive=recursive)
        
        return {
            "node": node_name,
            "recursive": recursive,
            "count": len(dependencies),
            "dependencies": list(dependencies)
        }
    
    def query_impact(self, node_name: str) -> Dict:
        """Query the impact of modifying a node"""
        return self.graph.get_impact_analysis(node_name)
    
    def search_nodes(self, pattern: str, node_type: Optional[str] = None) -> Dict:
        """Search for nodes by pattern"""
        type_filter = None
        if node_type:
            type_filter = NodeType[node_type.upper().replace(" ", "_")]
        
        results = self.graph.find_nodes_by_pattern(pattern, type_filter)
        
        return {
            "pattern": pattern,
            "node_type": node_type,
            "count": len(results),
            "results": results
        }
    
    def get_dependency_path(self, from_node: str, to_node: str) -> Dict:
        """Find dependency path between two nodes"""
        import networkx as nx
        
        try:
            paths = list(nx.all_simple_paths(self.graph.graph, from_node, to_node, cutoff=10))
            return {
                "from": from_node,
                "to": to_node,
                "paths_found": len(paths),
                "shortest_path": min(paths, key=len) if paths else None,
                "all_paths": paths
            }
        except nx.NetworkXNoPath:
            return {
                "from": from_node,
                "to": to_node,
                "error": "No path found"
            }
    
    def check_circular_dependencies(self) -> Dict:
        """Check for circular dependencies"""
        cycles = self.graph.detect_circular_dependencies()
        
        return {
            "has_cycles": len(cycles) > 0,
            "cycle_count": len(cycles),
            "cycles": cycles
        }
    
    def get_statistics(self) -> Dict:
        """Get graph statistics"""
        return self.graph.get_statistics()


# Singleton instance
_graph_service: Optional[GraphAPIService] = None

def initialize_service_from_json(json_file: str) -> GraphAPIService:
    """
    Initialize the graph API service from a pre-built JSON file.
    This is much faster than parsing all source files.
    
    Args:
        json_file: Path to the dependency_graph.json file
        
    Returns:
        GraphAPIService: The initialized service
    """
    global _graph_service
    
    builder = DependencyGraphBuilder()
    graph = builder.load_from_json(json_file)
    _graph_service = GraphAPIService(graph)
    
    return _graph_service


def get_service() -> GraphAPIService:
    """Get the graph API service instance"""
    if _graph_service is None:
        raise RuntimeError("Graph service not initialized. Call initialize_service() or initialize_service_from_json() first.")
    return _graph_service