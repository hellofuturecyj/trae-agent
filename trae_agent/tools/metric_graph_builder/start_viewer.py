"""
Convenience script to start the Dependency Graph Web Viewer
"""

import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    required = ['flask', 'flask_cors', 'networkx']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing required packages: {', '.join(missing)}")
        print(f"\nInstall them with:")
        print(f"    pip install {' '.join(missing)}")
        return False
    
    return True

def check_graph_json():
    """Check if dependency_graph.json exists"""
    if not Path("dependency_graph.json").exists():
        print("⚠️  dependency_graph.json not found!")
        print("\nBuilding graph from source files...")
        print("This may take a few minutes...\n")
        
        try:
            subprocess.run([sys.executable, "dependency_graph.py"], check=True)
            print("\n✅ Graph built successfully!")
            return True
        except subprocess.CalledProcessError:
            print("\n❌ Failed to build graph. Please check the error messages above.")
            return False
    else:
        print("✅ dependency_graph.json found")
        return True

def start_server():
    """Start the Flask web server"""
    print("\n🚀 Starting web server...")
    print("Server will be available at: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        # Start server in a subprocess
        process = subprocess.Popen(
            [sys.executable, "web_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
        
        # Wait a bit for server to start
        time.sleep(3)
        
        # Open browser
        webbrowser.open('http://localhost:5000')
        
        # Stream output
        for line in process.stdout:
            print(line, end='')
            
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down server...")
        process.terminate()
        sys.exit(0)

def main():
    print("="*60)
    print("  MSN Spark Dependency Graph Web Viewer")
    print("="*60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check graph data
    if not check_graph_json():
        sys.exit(1)
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()