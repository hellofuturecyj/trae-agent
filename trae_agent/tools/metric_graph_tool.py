import json
import os
from typing import override

from trae_agent.tools.base import Tool, ToolCallArguments, ToolExecResult, ToolParameter
from trae_agent.tools.metric_graph_builder.graph_api import initialize_service_from_json, GraphAPIService

MetricGraphToolCommands = ["query_impact", "query_dependencies"]
# Use absolute path to ensure dependency_graph.json is found correctly
CURRENT_FILE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_JSON_PATH = os.path.join(CURRENT_FILE_DIR, "metric_graph_builder", "dependency_graph.json")


def initialize_graph_service() -> GraphAPIService | None:
    """Initialize the graph service from JSON file."""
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
    return service


class MetricGraphTool(Tool):
    """Tool to query the impact and dependencies between metrics and columns in metric set."""

    def __init__(self, model_provider: str | None = None) -> None:
        super().__init__(model_provider)
        self._graph_service = initialize_graph_service()

    @override
    def get_model_provider(self) -> str | None:
        return self._model_provider

    @override
    def get_name(self) -> str:
        return "metric_graph"

    @override
    def get_description(self) -> str:
        return """Query the impact and dependencies between metrics and columns in metric set.
* State is persistent across command calls and discussions with the user
* All the metrics(<foray:Statistic>) or custom columns(<Column>) are a node in the metrics graph
* Nodes that have dependencies are connected by edges
* The `query_impact` command searches for all nodes that depend on this node in the metrics graph
* The `query_dependencies` command searches for all dependencies of this node in the metrics graph.
"""

    @override
    def get_parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(
                name="command",
                type="string",
                description=f"The command to run. Allowed options are {', '.join(MetricGraphToolCommands)}.",
                required=True,
                enum=MetricGraphToolCommands,
            ),
            ToolParameter(
                name="identifier",
                type="string",
                description="The identifier of the metric or custom column to search for in the metric graph.",
                required=True,
            ),
        ]

    @override
    async def execute(self, arguments: ToolCallArguments) -> ToolExecResult:
        command = str(arguments.get("command")) if "command" in arguments else None
        if command is None:
            return ToolExecResult(
                error=f"No command provided for the {self.get_name()} tool",
                error_code=-1,
            )
        identifier = str(arguments.get("identifier")) if "identifier" in arguments else None
        if identifier is None:
            return ToolExecResult(
                error=f"No identifier provided for the {self.get_name()} tool",
                error_code=-1,
            )

        match command:
            case "query_impact":
                return ToolExecResult(
                    output=self._query_impact(identifier)
                )
            case "query_dependencies":
                return ToolExecResult(
                    output=self._query_dependencies(identifier)
                )
            case _:
                return ToolExecResult(error=f"Invalid command: {command}", error_code=-1)

    def _query_impact(self, identifier: str) -> str:
        """Query the impact of a metric or column."""
        if self._graph_service is None:
            error_msg = (
                "Graph service not initialized. "
                f"Please ensure dependency_graph.json exists at: {GRAPH_JSON_PATH}"
            )
            print(f"Error: {error_msg}")
            return json.dumps({
                "error": "Graph service not initialized",
                "message": error_msg,
                "status": "failed"
            })

        try:
            impact = self._graph_service.query_impact(identifier)
            return json.dumps(impact)
        except Exception as e:
            error_msg = f"Error querying impact for {identifier}: {e}"
            print(error_msg)
            return json.dumps({
                "error": "Query failed",
                "message": error_msg,
                "status": "failed"
            })

    def _query_dependencies(self, identifier: str) -> str:
        """Query dependencies of a metric or column."""
        if self._graph_service is None:
            error_msg = (
                "Graph service not initialized. "
                f"Please ensure dependency_graph.json exists at: {GRAPH_JSON_PATH}"
            )
            print(f"Error: {error_msg}")
            return json.dumps({
                "error": "Graph service not initialized",
                "message": error_msg,
                "status": "failed"
            })

        try:
            dependencies = self._graph_service.query_dependencies(identifier)
            return json.dumps(dependencies)
        except Exception as e:
            error_msg = f"Error querying dependencies for {identifier}: {e}"
            print(error_msg)
            return json.dumps({
                "error": "Query failed",
                "message": error_msg,
                "status": "failed"
            })