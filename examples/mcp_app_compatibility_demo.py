"""
Demonstration: Create a graph via MCP server and load it in the main application.

This script shows that graphs created programmatically through the MCP server
can be loaded and executed in the main ViPr application.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.session import GraphSession


def create_simple_calculator():
    """Create a simple calculator graph using MCP server."""
    print("Creating a simple calculator graph via MCP server...")
    
    # Initialize MCP session
    session = GraphSession()
    
    # Create input nodes
    print("  - Creating Integer input nodes...")
    result1 = session.create_node("Integer", title="First Number", x=100, y=100, properties={"value": 42})
    result2 = session.create_node("Integer", title="Second Number", x=100, y=200, properties={"value": 8})
    
    # Create arithmetic operations
    print("  - Creating arithmetic operation nodes...")
    result3 = session.create_node("Add", title="Sum", x=300, y=100)
    result4 = session.create_node("Multiply", title="Product", x=300, y=200)
    result5 = session.create_node("Subtract", title="Difference", x=300, y=300)
    
    # Create display nodes
    print("  - Creating Display nodes...")
    result6 = session.create_node("Display", title="Sum Result", x=500, y=100)
    result7 = session.create_node("Display", title="Product Result", x=500, y=200)
    result8 = session.create_node("Display", title="Difference Result", x=500, y=300)
    
    # Get node IDs
    num1_id = result1["node_id"]
    num2_id = result2["node_id"]
    add_id = result3["node_id"]
    mul_id = result4["node_id"]
    sub_id = result5["node_id"]
    disp1_id = result6["node_id"]
    disp2_id = result7["node_id"]
    disp3_id = result8["node_id"]
    
    # Connect nodes
    print("  - Creating connections...")
    # Connect to Add
    session.connect_nodes(source_node_id=num1_id, source_socket="out", target_node_id=add_id, target_socket="A")
    session.connect_nodes(source_node_id=num2_id, source_socket="out", target_node_id=add_id, target_socket="B")
    session.connect_nodes(source_node_id=add_id, source_socket="sum", target_node_id=disp1_id, target_socket="in")
    
    # Connect to Multiply
    session.connect_nodes(source_node_id=num1_id, source_socket="out", target_node_id=mul_id, target_socket="A")
    session.connect_nodes(source_node_id=num2_id, source_socket="out", target_node_id=mul_id, target_socket="B")
    session.connect_nodes(source_node_id=mul_id, source_socket="product", target_node_id=disp2_id, target_socket="in")
    
    # Connect to Subtract
    session.connect_nodes(source_node_id=num1_id, source_socket="out", target_node_id=sub_id, target_socket="A")
    session.connect_nodes(source_node_id=num2_id, source_socket="out", target_node_id=sub_id, target_socket="B")
    session.connect_nodes(source_node_id=sub_id, source_socket="difference", target_node_id=disp3_id, target_socket="in")
    
    # Save the graph
    print("  - Saving graph...")
    save_path = session.save_graph("mcp_calculator.json")
    print(f"✓ Graph saved to: {save_path}")
    
    # Test execution in MCP session
    print("\n  - Testing execution in MCP session...")
    result = session.run_graph()
    
    if result["success"]:
        print("  ✓ Execution successful!")
        print("\n  Output values:")
        outputs = result["outputs"]
        for node_title, node_outputs in outputs.items():
            for output_name, output_value in node_outputs.items():
                if isinstance(output_value, dict) and "value" in output_value:
                    print(f"    {node_title}.{output_name}: {output_value['value']}")
    else:
        print(f"  ✗ Execution failed: {result.get('error')}")
    
    return save_path


def verify_loadable_in_app(graph_path):
    """Verify the graph can be loaded in the main application."""
    print(f"\n\nVerifying graph can be loaded in main application...")
    print(f"  Graph file: {graph_path}")
    
    from execution.serialization import GraphSerializer
    from nodes.registry import NODE_REGISTRY
    from execution.engine import ExecutionEngine
    
    # Load using application serializer
    print("  - Loading graph using application serializer...")
    serializer = GraphSerializer()
    serializer.set_node_registry(NODE_REGISTRY)
    
    nodes, connections = serializer.load_graph("mcp_calculator.json")
    
    print(f"  ✓ Loaded {len(nodes)} nodes and {len(connections)} connections")
    
    # List loaded nodes
    print("\n  Loaded nodes:")
    for node in nodes:
        print(f"    - {node.title} ({node.__class__.__name__})")
    
    # Execute the graph
    print("\n  - Executing graph using ExecutionEngine...")
    engine = ExecutionEngine()
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    if success:
        print("  ✓ Execution successful!")
        print("\n  Final values:")
        for node in nodes:
            if node.__class__.__name__ == "DisplayNode":
                print(f"    {node.title}: {node.display_value}")
    else:
        print(f"  ✗ Execution failed: {error_msg}")
        if error_node:
            print(f"    Error at node: {error_node.title}")
    
    return success


def main():
    print("=" * 70)
    print("MCP Server ↔ Main Application Serialization Compatibility Demo")
    print("=" * 70)
    
    # Create graph via MCP server
    graph_path = create_simple_calculator()
    
    # Verify it can be loaded in main application
    success = verify_loadable_in_app(graph_path)
    
    print("\n" + "=" * 70)
    if success:
        print("✓ SUCCESS: Graphs created by MCP server can be loaded in the app!")
    else:
        print("✗ FAILURE: Compatibility issue detected")
    print("=" * 70)
    
    print("\n💡 TIP: You can now open 'mcp_calculator.json' in the main ViPr")
    print("   application by running:")
    print("   python main.py")
    print("   Then use Ctrl+L to load the graph.")


if __name__ == "__main__":
    main()
