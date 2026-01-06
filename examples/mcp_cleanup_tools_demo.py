"""
Example usage of MCP server cleanup and reset tools.

This demonstrates when and how to use each cleanup tool:
- clear_graph: Complete removal of all nodes and connections
- clear_connections: Remove connections but keep nodes (for rewiring)
- new_graph: Start a fresh graph with "untitled.json" name
- reinitialize_session: Full session reset including execution engine state
- cleanup_graph: Repair corrupted connections
"""

import asyncio
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from mcp_server.server import call_tool


async def example_clear_graph():
    """Example: Clear all nodes and connections."""
    print("\n=== Example: clear_graph ===")
    print("Use when: You want to remove everything and start fresh")
    
    # Load a graph
    await call_tool("load_graph", {"filename": "default.json"})
    result = await call_tool("graph_summary", {})
    data = json.loads(result[0].text)
    print(f"Before clear: {data['summary']['node_count']} nodes, {data['summary']['connection_count']} connections")
    
    # Clear everything
    result = await call_tool("clear_graph", {})
    data = json.loads(result[0].text)
    print(f"Cleared: {data['cleared_nodes']} nodes, {data['cleared_connections']} connections")
    print(f"Result: Empty session, no active graph")


async def example_clear_connections():
    """Example: Clear connections while keeping nodes."""
    print("\n=== Example: clear_connections ===")
    print("Use when: You want to rewire existing nodes differently")
    
    # Load a graph
    await call_tool("load_graph", {"filename": "default.json"})
    result = await call_tool("graph_summary", {})
    data = json.loads(result[0].text)
    node_count = data['summary']['node_count']
    conn_count = data['summary']['connection_count']
    print(f"Before: {node_count} nodes, {conn_count} connections")
    
    # Clear only connections
    result = await call_tool("clear_connections", {})
    data = json.loads(result[0].text)
    print(f"Cleared: {data['cleared_connections']} connections")
    print(f"Result: {data['node_count']} nodes preserved, ready for rewiring")


async def example_new_graph():
    """Example: Create a new empty graph."""
    print("\n=== Example: new_graph ===")
    print("Use when: You want to start building a new graph from scratch")
    
    # Load an existing graph
    await call_tool("load_graph", {"filename": "default.json"})
    
    # Create new empty graph
    result = await call_tool("new_graph", {})
    data = json.loads(result[0].text)
    print(f"Previous graph: {data['previous_graph']}")
    print(f"New graph: {data['active_graph']}")
    print(f"Cleared: {data['cleared_nodes']} nodes, {data['cleared_connections']} connections")
    
    # Now you can add nodes to build your new graph
    print("Ready to create nodes with create_node tool...")


async def example_reinitialize_session():
    """Example: Complete session reset."""
    print("\n=== Example: reinitialize_session ===")
    print("Use when: You need a complete fresh start (error recovery, switching workflows)")
    
    # Load and run a graph
    await call_tool("load_graph", {"filename": "default.json"})
    await call_tool("run_graph", {})
    
    # Reset everything
    result = await call_tool("reinitialize_session", {})
    data = json.loads(result[0].text)
    print(f"Previous graph: {data['previous_graph']}")
    print(f"Cleared: {data['cleared_nodes']} nodes, {data['cleared_connections']} connections")
    print(f"Result: {data['message']}")
    print("Execution engine state completely reset")


async def example_cleanup_graph():
    """Example: Repair corrupted connections."""
    print("\n=== Example: cleanup_graph ===")
    print("Use when: Graph has invalid connections that need repair")
    
    # Load a graph
    await call_tool("load_graph", {"filename": "default.json"})
    
    # Run cleanup to repair any issues
    result = await call_tool("cleanup_graph", {})
    data = json.loads(result[0].text)
    print(f"Active graph: {data['active_graph']}")
    print(f"Removed connections: {data['removed_connections']}")
    print(f"Valid connections: {data['connection_count']}")
    print("Graph repaired and validated")


async def example_workflow():
    """Example: Complete workflow using cleanup tools."""
    print("\n=== Example: Complete Workflow ===")
    print("Scenario: Load graph, modify it, clear and start fresh")
    
    # 1. Load existing graph
    print("\n1. Load existing graph...")
    await call_tool("load_graph", {"filename": "default.json"})
    
    # 2. Analyze it
    print("\n2. Analyze graph...")
    result = await call_tool("graph_summary", {})
    data = json.loads(result[0].text)
    print(f"   Found {data['summary']['node_count']} nodes")
    
    # 3. Run it
    print("\n3. Run graph...")
    result = await call_tool("run_graph", {})
    data = json.loads(result[0].text)
    print(f"   Execution: {'success' if data['success'] else 'failed'}")
    
    # 4. Clear connections to rewire
    print("\n4. Clear connections for rewiring...")
    await call_tool("clear_connections", {})
    print("   Connections cleared, nodes preserved")
    
    # 5. Actually, let's start completely fresh
    print("\n5. Starting completely fresh...")
    result = await call_tool("reinitialize_session", {})
    data = json.loads(result[0].text)
    print(f"   {data['message']}")
    
    # 6. Create new graph
    print("\n6. Create new graph...")
    await call_tool("new_graph", {})
    print("   Ready to build new graph!")


async def main():
    print("=" * 70)
    print("MCP Server Cleanup Tools - Usage Examples")
    print("=" * 70)
    
    try:
        await example_clear_graph()
        await example_clear_connections()
        await example_new_graph()
        await example_reinitialize_session()
        await example_cleanup_graph()
        await example_workflow()
        
        print("\n" + "=" * 70)
        print("All examples completed successfully!")
        print("=" * 70)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
