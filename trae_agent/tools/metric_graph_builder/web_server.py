"""
Web server for Dependency Graph Visualization
Provides a web interface to query and visualize the dependency graph
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
import os
from trae_agent.tools.metric_graph_builder.graph_api import initialize_service_from_json, get_service, GraphAPIService

app = Flask(__name__)
CORS(app)

# Initialize the graph service
GRAPH_JSON_PATH = "dependency_graph.json"

try:
    if os.path.exists(GRAPH_JSON_PATH):
        service = initialize_service_from_json(GRAPH_JSON_PATH)
        print("Graph service initialized successfully from JSON")
    else:
        print(f"Warning: {GRAPH_JSON_PATH} not found. Please build the graph first.")
        service = None
except Exception as e:
    print(f"Error initializing graph service: {e}")
    service = None


@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('.', 'graph_viewer.html')


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get graph statistics"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    try:
        stats = service.get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/node/<node_name>', methods=['GET'])
def get_node(node_name: str):
    """Get detailed information about a node"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    try:
        result = service.query_node(node_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/dependencies/<node_name>', methods=['GET'])
def get_dependencies(node_name: str):
    """Get dependencies of a node"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    recursive = request.args.get('recursive', 'true').lower() == 'true'
    
    try:
        result = service.query_dependencies(node_name, recursive=recursive)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/impact/<node_name>', methods=['GET'])
def get_impact(node_name: str):
    """Get impact analysis for a node"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    try:
        result = service.query_impact(node_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/search', methods=['GET'])
def search_nodes():
    """Search for nodes by pattern"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    pattern = request.args.get('pattern', '')
    node_type = request.args.get('type', None)
    
    if not pattern:
        return jsonify({"error": "Pattern parameter is required"}), 400
    
    try:
        result = service.search_nodes(pattern, node_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/path', methods=['GET'])
def get_path():
    """Get dependency path between two nodes"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    from_node = request.args.get('from')
    to_node = request.args.get('to')
    
    if not from_node or not to_node:
        return jsonify({"error": "Both 'from' and 'to' parameters are required"}), 400
    
    try:
        result = service.get_dependency_path(from_node, to_node)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/circular', methods=['GET'])
def check_circular():
    """Check for circular dependencies"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    try:
        result = service.check_circular_dependencies()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/graph/subgraph/<node_name>', methods=['GET'])
def get_subgraph(node_name: str):
    """Get subgraph data for visualization"""
    if service is None:
        return jsonify({"error": "Graph service not initialized"}), 500
    
    depth = int(request.args.get('depth', 2))
    
    try:
        # Get the node and its dependencies/dependents
        node_info = service.query_node(node_name)
        if "error" in node_info:
            return jsonify(node_info), 404
        
        # Build subgraph
        nodes = [node_name]
        edges = []
        
        # Add dependencies (what this node depends on)
        deps = service.query_dependencies(node_name, recursive=True)
        dependencies = deps.get('dependencies', [])[:20]  # Limit to 20
        nodes.extend(dependencies)
        
        for dep in dependencies:
            edges.append({"from": node_name, "to": dep, "type": "depends_on"})
        
        # Add dependents (what depends on this node)
        impact = service.query_impact(node_name)
        dependents = list(set(impact.get('affected_metrics', []) + 
                             impact.get('affected_custom_columns', [])))[:20]
        nodes.extend(dependents)
        
        for dependent in dependents:
            edges.append({"from": dependent, "to": node_name, "type": "depends_on"})
        
        # Get node details
        nodes = list(set(nodes))
        node_data = []
        for n in nodes:
            info = service.query_node(n)
            if "error" not in info:
                node_data.append({
                    "id": n,
                    "label": n,
                    "type": info["type"],
                    "data_type": info["data_type"]
                })
        
        return jsonify({
            "nodes": node_data,
            "edges": edges
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)