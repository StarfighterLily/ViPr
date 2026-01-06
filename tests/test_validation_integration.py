"""Quick integration test for validation nodes in the application"""

from nodes.validation_nodes import (
    TryCatchNode, ValidateTypeNode, ValidateRangeNode,
    ValidateEmailNode, ValidateURLNode, AssertNode, CoalesceNode
)
from nodes.input_nodes import IntegerNode, StringNode
from nodes.output_nodes import DisplayNode
from execution.engine import ExecutionEngine

def test_validation_pipeline():
    """Test a complete validation pipeline"""
    
    # Create nodes
    input_val = IntegerNode(0, 0, value=75)
    validate_range = ValidateRangeNode(100, 0)
    try_catch = TryCatchNode(200, 0)
    display = DisplayNode(300, 0)
    
    # Create connections list
    connections = []
    nodes = [input_val, validate_range, try_catch, display]
    
    # Connect input -> validate
    conn1 = {
        'source_node': input_val,
        'source_socket': input_val.output_sockets[0],
        'target_node': validate_range,
        'target_socket': validate_range.input_sockets[0]
    }
    validate_range.input_sockets[0]['connection'] = conn1
    connections.append(conn1)
    
    # Create min/max for range validation
    min_node = IntegerNode(50, 50, value=0)
    max_node = IntegerNode(50, 100, value=100)
    nodes.extend([min_node, max_node])
    
    conn2 = {
        'source_node': min_node,
        'source_socket': min_node.output_sockets[0],
        'target_node': validate_range,
        'target_socket': validate_range.input_sockets[1]
    }
    validate_range.input_sockets[1]['connection'] = conn2
    connections.append(conn2)
    
    conn3 = {
        'source_node': max_node,
        'source_socket': max_node.output_sockets[0],
        'target_node': validate_range,
        'target_socket': validate_range.input_sockets[2]
    }
    validate_range.input_sockets[2]['connection'] = conn3
    connections.append(conn3)
    
    # Execute
    engine = ExecutionEngine()
    engine.execute(nodes, connections)
    
    # Check result
    print(f"Input value: {input_val.values['out'].value}")
    print(f"Range validation result: {validate_range.values['valid'].value}")
    print(f"Value passed through: {validate_range.values['value'].value}")
    
    assert validate_range.values['valid'].value is True
    assert validate_range.values['value'].value == 75
    
    print("\n✓ Validation pipeline test passed!")


def test_email_validation():
    """Test email validation"""
    
    # Create nodes
    email_input = StringNode(0, 0, value="test@example.com")
    validate_email = ValidateEmailNode(100, 0)
    display = DisplayNode(200, 0)
    
    nodes = [email_input, validate_email, display]
    connections = []
    
    # Connect
    conn = {
        'source_node': email_input,
        'source_socket': email_input.output_sockets[0],
        'target_node': validate_email,
        'target_socket': validate_email.input_sockets[0]
    }
    validate_email.input_sockets[0]['connection'] = conn
    connections.append(conn)
    
    # Execute
    engine = ExecutionEngine()
    engine.execute(nodes, connections)
    
    # Check result
    print(f"Email: {email_input.values['out'].value}")
    print(f"Is valid: {validate_email.values['valid'].value}")
    
    assert validate_email.values['valid'].value is True
    
    print("\n✓ Email validation test passed!")


def test_coalesce():
    """Test coalesce node"""
    
    # Create nodes
    val1 = IntegerNode(0, 0, value=0)  # Will be None-ish
    val2 = IntegerNode(0, 50, value=42)  # First valid value
    val3 = IntegerNode(0, 100, value=99)
    default = IntegerNode(0, 150, value=0)
    
    coalesce = CoalesceNode(100, 0)
    display = DisplayNode(200, 0)
    
    nodes = [val1, val2, val3, default, coalesce, display]
    connections = []
    
    # Connect all inputs to coalesce
    for i, source in enumerate([val1, val2, val3, default]):
        conn = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': coalesce,
            'target_socket': coalesce.input_sockets[i]
        }
        coalesce.input_sockets[i]['connection'] = conn
        connections.append(conn)
    
    # Execute
    engine = ExecutionEngine()
    engine.execute(nodes, connections)
    
    # Check - coalesce returns first non-None value (0 is valid)
    print(f"Val1: {val1.values['out'].value}")
    print(f"Val2: {val2.values['out'].value}")
    print(f"Val3: {val3.values['out'].value}")
    print(f"Coalesced: {coalesce.values['result'].value}")
    
    # Note: Coalesce returns first non-None value, 0 is valid
    assert coalesce.values['result'].value == 0
    
    print("\n✓ Coalesce test passed!")


if __name__ == "__main__":
    print("Testing Category 12: Error Handling & Validation Nodes\n")
    print("=" * 60)
    
    test_validation_pipeline()
    print("\n" + "=" * 60 + "\n")
    
    test_email_validation()
    print("\n" + "=" * 60 + "\n")
    
    test_coalesce()
    
    print("\n" + "=" * 60)
    print("\n✅ All integration tests passed!")
