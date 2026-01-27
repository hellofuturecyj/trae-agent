import os

from trae_agent.tools.metric_graph_builder.graph_api import initialize_service_from_json

# Use absolute path to ensure dependency_graph.json is found correctly
CURRENT_FILE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_JSON_PATH = os.path.join(CURRENT_FILE_DIR, "dependency_graph.json")


if __name__ == "__main__":
    try:
        if os.path.exists(GRAPH_JSON_PATH):
            service = initialize_service_from_json(GRAPH_JSON_PATH)
            print(f"Graph service initialized successfully from: {GRAPH_JSON_PATH}")
        else:
            print(f"Warning: {GRAPH_JSON_PATH} not found. Please build the graph first.")
            service = None
    except Exception as e:
        print(f"Error initializing graph service: {e}")
        service = None

    node = "PageConfigType"
    if service is not None:
        print(service.query_dependencies(node, True))
        print("-------------------------")
        print(service.query_impact(node))
    else:
        print("Error: Graph service not initialized. Cannot perform queries.")