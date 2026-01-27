"""
Example usage of the Dependency Graph API
"""

from graph_api import initialize_service, initialize_service_from_json, get_service
from trae_agent.tools.metric_graph_builder.dependency_graph import DependencyGraphBuilder
import os


# Choose initialization method
use_json = True  # Set to False to build from source files

if use_json and os.path.exists("dependency_graph.json"):
    # Option 1: Load from pre-built JSON (FAST - recommended for SWE-Agent)
    print("Loading from JSON file...")
    # Fast method (recommended for SWE-Agent)
    from dependency_graph import DependencyGraphBuilder
    builder = DependencyGraphBuilder()
    graph = builder.load_from_json("dependency_graph.json")

    # Or use the API service
    service = initialize_service_from_json("dependency_graph.json")
    
else:
    # Option 2: Build from source files (SLOW - only needed first time or when files change)
    print("Building from source files...")
    schema_file = r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\RootTableSchema.json"
    
    custom_column_files = [
        r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\MDLComputations.Base.xml",
        r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\MDLComputations_perf.Base.xml",
        r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\MDLComputations.Base.Dimensions.xml",
        r"D:\code\XTCacheMSNSpark\SharedDefinitions\MDLComputations.Base.xml"
    ]
    
    metric_files = [
        r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\MDLComputations.xml",
        r"D:\code\XTCacheMSNSpark\XTCacheMSNSpark\UserDefinedFiles\MDLComputations_perf.xml",
        r"D:\code\XTCacheMSNSpark\SharedDefinitions\MDLComputations.xml"
    ]
    
    service = initialize_service(schema_file, custom_column_files, metric_files)
    
    # Save for next time
    builder = DependencyGraphBuilder()
    builder.graph.export_to_json("dependency_graph.json")
    print("\nGraph exported to dependency_graph.json for future use")

print("\n" + "="*60)

# Example queries
print("\n=== Query Node Information ===")
result = service.query_node("_edgeTTVR")
print(f"Node: {result.get('name')}")
print(f"Type: {result.get('type')}")
print(f"Data Type: {result.get('data_type')}")
print(f"Direct Dependencies: {len(result.get('direct_dependencies', []))}")
print(f"Direct Dependents: {len(result.get('direct_dependents', []))}")

print("\n=== Query Dependencies (recursive) ===")
deps = service.query_dependencies("_edgeTTVR", recursive=True)
print(f"Total recursive dependencies: {deps['count']}")
print(f"Sample dependencies: {deps['dependencies'][:5]}")

print("\n=== Impact Analysis ===")
impact = service.query_impact("_edgeBaseTTVR")
print(f"Node: {impact['node']}")
print(f"Type: {impact['type']}")
print(f"Direct Dependents: {impact['direct_dependents']}")
print(f"Total Dependents: {impact['total_dependents']}")
print(f"Metrics Affected: {impact['metrics_affected']}")
print(f"Custom Columns Affected: {impact['custom_columns_affected']}")

print("\n=== Search Nodes ===")
search_result = service.search_nodes("TTVR", node_type="metric")
print(f"Found {search_result['count']} metrics matching 'TTVR'")
print(f"Sample results: {search_result['results'][:5]}")

print("\n=== Check Circular Dependencies ===")
cycles = service.check_circular_dependencies()
print(f"Has Cycles: {cycles['has_cycles']}")
print(f"Cycle Count: {cycles['cycle_count']}")

print("\n=== Graph Statistics ===")
stats = service.get_statistics()
for key, value in stats.items():
    print(f"{key}: {value}")