"""
Dependency Graph for MSN Spark Metrics System
Tracks relationships between Base Columns, Custom Columns, and Metrics
"""

import json
import xml.etree.ElementTree as ET
import re
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
import networkx as nx


class NodeType(Enum):
    BASE_COLUMN = "BaseColumn"
    CUSTOM_COLUMN = "CustomColumn"
    METRIC = "Metric"


@dataclass
class GraphNode:
    """Represents a node in the dependency graph"""
    name: str
    node_type: NodeType
    data_type: str
    definition: Optional[str] = None
    source_file: Optional[str] = None
    level: Optional[str] = None
    is_public: bool = True
    description: Optional[str] = None
    dependencies: Set[str] = field(default_factory=set)
    original_name: Optional[str] = None  # Store the original name without namespace


class DependencyGraph:
    """
    In-memory graph for tracking dependencies between metrics, custom columns, and base columns.
    Uses NetworkX for efficient graph operations and querying.
    """
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.nodes: Dict[str, GraphNode] = {}
        
    def add_node(self, node: GraphNode) -> None:
        """Add a node to the graph"""
        self.nodes[node.name] = node
        self.graph.add_node(
            node.name,
            type=node.node_type.value,
            data_type=node.data_type,
            definition=node.definition,
            source_file=node.source_file,
            level=node.level,
            is_public=node.is_public,
            description=node.description,
            original_name=node.original_name
        )
    
    def add_dependency(self, from_node: str, to_node: str) -> None:
        """Add a directed edge representing a dependency"""
        if from_node in self.nodes and to_node in self.nodes:
            self.nodes[from_node].dependencies.add(to_node)
            self.graph.add_edge(from_node, to_node)
    
    def get_dependencies(self, node_name: str, recursive: bool = False) -> Set[str]:
        """Get all dependencies of a node"""
        if node_name not in self.graph:
            return set()
        
        if recursive:
            return set(nx.descendants(self.graph, node_name))
        else:
            return set(self.graph.successors(node_name))
    
    def get_dependents(self, node_name: str, recursive: bool = False) -> Set[str]:
        """Get all nodes that depend on this node"""
        if node_name not in self.graph:
            return set()
        
        if recursive:
            return set(nx.ancestors(self.graph, node_name))
        else:
            return set(self.graph.predecessors(node_name))
    
    def get_dependency_chain(self, node_name: str) -> List[List[str]]:
        """Get all dependency chains from a node to base columns"""
        if node_name not in self.graph:
            return []
        
        paths = []
        for base_col in self.get_base_columns():
            try:
                for path in nx.all_simple_paths(self.graph, node_name, base_col):
                    paths.append(path)
            except nx.NetworkXNoPath:
                continue
        return paths
    
    def detect_circular_dependencies(self) -> List[List[str]]:
        """Detect circular dependencies in the graph"""
        try:
            cycles = list(nx.simple_cycles(self.graph))
            return cycles
        except:
            return []
    
    def get_metrics(self) -> List[str]:
        """Get all metric nodes"""
        return [name for name, node in self.nodes.items() 
                if node.node_type == NodeType.METRIC]
    
    def get_custom_columns(self) -> List[str]:
        """Get all custom column nodes"""
        return [name for name, node in self.nodes.items() 
                if node.node_type == NodeType.CUSTOM_COLUMN]
    
    def get_base_columns(self) -> List[str]:
        """Get all base column nodes"""
        return [name for name, node in self.nodes.items() 
                if node.node_type == NodeType.BASE_COLUMN]
    
    def get_node_info(self, node_name: str) -> Optional[GraphNode]:
        """Get detailed information about a node"""
        return self.nodes.get(node_name)
    
    def find_nodes_by_pattern(self, pattern: str, node_type: Optional[NodeType] = None) -> List[str]:
        """Find nodes matching a pattern"""
        regex = re.compile(pattern, re.IGNORECASE)
        results = []
        
        for name, node in self.nodes.items():
            if node_type and node.node_type != node_type:
                continue
            if regex.search(name):
                results.append(name)
        
        return results
    
    def get_impact_analysis(self, node_name: str) -> Dict[str, any]:
        """Analyze the impact of changing a node"""
        if node_name not in self.graph:
            return {"error": "Node not found"}
        
        node = self.nodes[node_name]
        direct_dependents = self.get_dependents(node_name, recursive=False)
        all_dependents = self.get_dependents(node_name, recursive=True)
        
        metrics_affected = [n for n in all_dependents 
                          if self.nodes[n].node_type == NodeType.METRIC]
        custom_columns_affected = [n for n in all_dependents 
                                  if self.nodes[n].node_type == NodeType.CUSTOM_COLUMN]
        
        return {
            "node": node_name,
            "type": node.node_type.value,
            "direct_dependents": len(direct_dependents),
            "total_dependents": len(all_dependents),
            "metrics_affected": len(metrics_affected),
            "custom_columns_affected": len(custom_columns_affected),
            "affected_metrics": metrics_affected,
            "affected_custom_columns": custom_columns_affected
        }
    
    def export_to_json(self, filepath: str) -> None:
        """Export graph to JSON format"""
        data = {
            "nodes": [
                {
                    "name": name,
                    "type": node.node_type.value,
                    "data_type": node.data_type,
                    "definition": node.definition,
                    "source_file": node.source_file,
                    "level": node.level,
                    "is_public": node.is_public,
                    "description": node.description,
                    "original_name": node.original_name,
                    "dependencies": list(node.dependencies)
                }
                for name, node in self.nodes.items()
            ],
            "edges": list(self.graph.edges())
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def get_statistics(self) -> Dict[str, any]:
        """Get graph statistics"""
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "base_columns": len(self.get_base_columns()),
            "custom_columns": len(self.get_custom_columns()),
            "metrics": len(self.get_metrics()),
            "circular_dependencies": len(self.detect_circular_dependencies()),
            "avg_dependencies_per_node": sum(len(n.dependencies) for n in self.nodes.values()) / len(self.nodes) if self.nodes else 0
        }


class DependencyGraphBuilder:
    """Builder class to construct the dependency graph from source files"""
    
    def load_from_json(self, json_file: str) -> DependencyGraph:
        """
        Load dependency graph from a previously exported JSON file.
        This is much faster than parsing all XML files from scratch.

        Args:
            json_file: Path to the dependency_graph.json file

        Returns:
            DependencyGraph: The loaded graph
        """
        print(f"Loading graph from {json_file}...")

        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Create a new graph
        self.graph = DependencyGraph()

        # Load nodes
        print(f"Loading {len(data['nodes'])} nodes...")
        for node_data in data['nodes']:
            node = GraphNode(
                name=node_data['name'],
                node_type=NodeType(node_data['type']),
                data_type=node_data['data_type'],
                definition=node_data.get('definition'),
                source_file=node_data.get('source_file'),
                level=node_data.get('level'),
                is_public=node_data.get('is_public', True),
                description=node_data.get('description'),
                original_name=node_data.get('original_name'),
                dependencies=set(node_data.get('dependencies', []))
            )
            self.graph.add_node(node)

            # Rebuild the base column name map
            if node.node_type == NodeType.BASE_COLUMN and node.original_name:
                self.base_column_name_map[node.original_name] = node.name

        # Load edges
        print(f"Loading {len(data['edges'])} edges...")
        for from_node, to_node in data['edges']:
            if from_node in self.graph.nodes and to_node in self.graph.nodes:
                self.graph.graph.add_edge(from_node, to_node)

        # Report statistics
        stats = self.graph.get_statistics()
        print(f"\nGraph Loaded Successfully:")
        print(f"  Total Nodes: {stats['total_nodes']}")
        print(f"  Total Edges: {stats['total_edges']}")
        print(f"  Base Columns: {stats['base_columns']}")
        print(f"  Custom Columns: {stats['custom_columns']}")
        print(f"  Metrics: {stats['metrics']}")
        print(f"  Circular Dependencies: {stats['circular_dependencies']}")

        return self.graph
