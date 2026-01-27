# MSN Spark Dependency Graph Web Viewer

A beautiful web interface to explore and visualize the dependency relationships between metrics, custom columns, and base columns in the MSN Spark system.

## Features

- 🔍 **Search & Filter**: Search for nodes by name pattern with type filtering
- 📊 **Interactive Visualization**: Visual graph representation using vis.js
- 📈 **Statistics Dashboard**: Real-time statistics about the graph
- 🔗 **Dependency Tracking**: View direct and recursive dependencies
- 💡 **Impact Analysis**: See what will be affected by changes
- 🔄 **Circular Dependency Detection**: Identify problematic circular references
- 🎨 **Color-Coded Nodes**: 
  - Green: Base Columns
  - Orange: Custom Columns
  - Blue: Metrics

## Prerequisites

## Quick Start

### 1. Build the Dependency Graph (First Time Only)

This will create `dependency_graph.json`.

### 2. Start the Web Server

The server will start on `http://localhost:5000`

### 3. Open the Web Interface

Open your browser and navigate to: `http://localhost:5000`

## Usage Guide

### Search for Nodes

1. Enter a search pattern in the search box (e.g., "TTVR", "_edge", "Performance")
2. Select a filter (All, Base, Custom, or Metric)
3. Click "Search" or press Enter
4. Click any result to visualize its dependency graph

### View Node Details

- Click on any node in the graph to see detailed information
- The info panel shows:
  - Node type and data type
  - Source file
  - Definition (if available)
  - Direct dependencies
  - Direct dependents

### Quick Actions

- **Check Circular Dependencies**: Detect any circular reference issues
- **Show All Metrics**: List all metric nodes
- **Show All Base Columns**: List all base column nodes

### Navigate Dependencies

- Click on dependency names in the info panel to jump to those nodes
- The graph automatically updates to show the selected node's context

## API Endpoints

The web server exposes the following REST API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/statistics` | GET | Get graph statistics |
| `/api/node/<name>` | GET | Get node details |
| `/api/dependencies/<name>` | GET | Get node dependencies |
| `/api/impact/<name>` | GET | Get impact analysis |
| `/api/search?pattern=<pattern>&type=<type>` | GET | Search nodes |
| `/api/path?from=<node1>&to=<node2>` | GET | Find dependency path |
| `/api/circular` | GET | Check circular dependencies |
| `/api/graph/subgraph/<name>?depth=<n>` | GET | Get subgraph data |

## Performance Tips

1. **Use JSON Loading**: Always load from `dependency_graph.json` instead of rebuilding from source files
2. **Rebuild Only When Needed**: Only rebuild the graph when source files change
3. **Limit Search Results**: The interface automatically limits results to 100 items
4. **Subgraph Depth**: Default depth is 2 levels for optimal visualization

## Troubleshooting

### "Graph service not initialized"

Make sure `dependency_graph.json` exists. Run:

### Port 5000 already in use

Change the port in `web_server.py`:

### CORS errors

Make sure `flask-cors` is installed:

## Development

To extend the web interface:

1. **Add new API endpoints** in `web_server.py`
2. **Add new graph operations** in `graph_api.py`
3. **Modify visualization** in the `<script>` section of `graph_viewer.html`

## License

Internal Microsoft Tool - MSN Spark Team
