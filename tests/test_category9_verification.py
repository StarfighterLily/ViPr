"""
Category 9 Verification Script - Monitoring & Observability Nodes
Verifies that all 9 nodes instantiate and integrate properly
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nodes.registry import NODE_REGISTRY, CATEGORIZED_NODE_REGISTRY
from type_system import StringType, IntType, FloatType, BoolType, ArrayType, DictType


def verify_node_instantiation():
    """Verify all Category 9 nodes can be instantiated"""
    print("=" * 70)
    print("CATEGORY 9 NODE INSTANTIATION VERIFICATION")
    print("=" * 70)
    
    category_9_nodes = [
        "Logging",
        "Metrics Counter",
        "Metrics Gauge",
        "Performance Timer",
        "Error Tracker",
        "Event Publisher",
        "Event Subscriber",
        "Debug Inspect",
        "Metrics Reporter"
    ]
    
    print(f"\nVerifying {len(category_9_nodes)} monitoring & observability nodes...\n")
    
    all_passed = True
    for node_name in category_9_nodes:
        try:
            # Check node is in registry
            if node_name not in NODE_REGISTRY:
                print(f"❌ {node_name}: NOT IN REGISTRY")
                all_passed = False
                continue
            
            # Instantiate node
            node_factory = NODE_REGISTRY[node_name]
            node = node_factory((100, 100))
            
            # Verify basic properties
            assert node is not None, "Node is None"
            assert hasattr(node, 'input_sockets'), "No input_sockets"
            assert hasattr(node, 'output_sockets'), "No output_sockets"
            assert hasattr(node, 'compute'), "No compute method"
            assert hasattr(node, 'generate_code'), "No generate_code method"
            
            # Verify sockets have proper structure
            for socket in node.input_sockets:
                assert 'name' in socket, f"Input socket missing 'name'"
                assert 'accepted_types' in socket, f"Input socket missing 'accepted_types'"
            
            for socket in node.output_sockets:
                assert 'name' in socket, f"Output socket missing 'name'"
                assert 'output_types' in socket, f"Output socket missing 'output_types'"
            
            print(f"✅ {node_name}")
            print(f"   Inputs: {len(node.input_sockets)}, Outputs: {len(node.output_sockets)}")
            
        except Exception as e:
            print(f"❌ {node_name}: {str(e)}")
            all_passed = False
    
    return all_passed


def verify_category_menu_integration():
    """Verify Category 9 is properly integrated into categorized menu"""
    print("\n" + "=" * 70)
    print("CATEGORY MENU INTEGRATION VERIFICATION")
    print("=" * 70)
    
    if "Monitoring & Observability" not in CATEGORIZED_NODE_REGISTRY:
        print("❌ 'Monitoring & Observability' category NOT in CATEGORIZED_NODE_REGISTRY")
        return False
    
    category_menu = CATEGORIZED_NODE_REGISTRY["Monitoring & Observability"]
    
    expected_nodes = {
        "Logging",
        "Metrics Counter",
        "Metrics Gauge",
        "Performance Timer",
        "Error Tracker",
        "Event Publisher",
        "Event Subscriber",
        "Debug Inspect",
        "Metrics Reporter"
    }
    
    print(f"\n✅ Category 'Monitoring & Observability' exists")
    print(f"   Nodes in category: {len(category_menu)}")
    
    for node_name in expected_nodes:
        if node_name not in category_menu:
            print(f"   ❌ {node_name} missing from category menu")
            return False
        print(f"   ✅ {node_name}")
    
    return True


def verify_node_sockets():
    """Verify critical socket configurations"""
    print("\n" + "=" * 70)
    print("SOCKET CONFIGURATION VERIFICATION")
    print("=" * 70)
    
    socket_specs = {
        "Logging": {
            "inputs": ["Message", "Level", "Logger Name"],
            "outputs": ["Logged", "Status"]
        },
        "Metrics Counter": {
            "inputs": ["Metric Name", "Delta", "Namespace"],
            "outputs": ["Current Value", "Previous Value"]
        },
        "Metrics Gauge": {
            "inputs": ["Metric Name", "Value", "Namespace"],
            "outputs": ["Current Value", "Previous Value"]
        },
        "Performance Timer": {
            "inputs": ["Operation Name", "Data", "Action"],
            "outputs": ["Elapsed (ms)", "Status"]
        },
        "Error Tracker": {
            "inputs": ["Error Message", "Context", "Namespace"],
            "outputs": ["Tracked", "Error Count"]
        },
        "Event Publisher": {
            "inputs": ["Event Name", "Data", "Channel"],
            "outputs": ["Published", "Status"]
        },
        "Event Subscriber": {
            "inputs": ["Event Name", "Channel"],
            "outputs": ["Events", "Event Count"]
        },
        "Debug Inspect": {
            "inputs": ["Value", "Label", "Breakpoint"],
            "outputs": ["Value Out", "Inspection Data"]
        },
        "Metrics Reporter": {
            "inputs": ["Namespace"],
            "outputs": ["Metrics Summary", "Summary JSON"]
        }
    }
    
    print()
    all_passed = True
    for node_name, specs in socket_specs.items():
        node_factory = NODE_REGISTRY[node_name]
        node = node_factory((0, 0))
        
        input_names = [s['name'] for s in node.input_sockets]
        output_names = [s['name'] for s in node.output_sockets]
        
        inputs_ok = len(input_names) == len(specs['inputs'])
        outputs_ok = len(output_names) == len(specs['outputs'])
        
        status = "✅" if (inputs_ok and outputs_ok) else "⚠️"
        print(f"{status} {node_name}")
        print(f"   Inputs: {input_names}")
        print(f"   Outputs: {output_names}")
        
        if not (inputs_ok and outputs_ok):
            all_passed = False
    
    return all_passed


def verify_code_generation():
    """Verify nodes can generate code"""
    print("\n" + "=" * 70)
    print("CODE GENERATION VERIFICATION")
    print("=" * 70)
    
    test_nodes = ["Logging", "Metrics Counter", "Performance Timer"]
    
    print()
    all_passed = True
    for node_name in test_nodes:
        try:
            node = NODE_REGISTRY[node_name]((0, 0))
            code = node.generate_code(0, {})
            
            if not code or not isinstance(code, str):
                print(f"⚠️ {node_name}: No code generated")
                all_passed = False
            else:
                lines = code.strip().split('\n')
                print(f"✅ {node_name}")
                print(f"   Generated {len(lines)} lines of Python code")
        except Exception as e:
            print(f"❌ {node_name}: {str(e)}")
            all_passed = False
    
    return all_passed


def main():
    """Run all verification tests"""
    results = {
        "Node Instantiation": verify_node_instantiation(),
        "Category Menu": verify_category_menu_integration(),
        "Socket Configuration": verify_node_sockets(),
        "Code Generation": verify_code_generation()
    }
    
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print()
    all_passed = all(results.values())
    
    if all_passed:
        print("🎉 All Category 9 verification tests PASSED!")
        return 0
    else:
        print("⚠️ Some verification tests FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
