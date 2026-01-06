"""
Demo script for digital unit conversions (storage and speed).

This demonstrates the new Convert Storage and Convert Speed nodes
along with their list helpers.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nodes.unit_conversion_nodes import (
    ConvertStorageNode, ConvertSpeedNode,
    ListStorageUnitsNode, ListSpeedUnitsNode
)
from type_system import TypedValue, FloatType, StringType


def set_test_input(node, input_index, value):
    """Helper to set node inputs for testing"""
    if not isinstance(value, TypedValue):
        if isinstance(value, (int, float)):
            value = TypedValue(value, FloatType())
        elif isinstance(value, str):
            value = TypedValue(value, StringType())
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


def demo_storage_conversions():
    """Demonstrate storage unit conversions"""
    print("=" * 70)
    print("STORAGE UNIT CONVERSIONS")
    print("=" * 70)
    
    # List available units
    list_node = ListStorageUnitsNode(0, 0)
    list_node.compute()
    print("\nAvailable Storage Units:")
    print(list_node.values["units"].value)
    print()
    
    conversions = [
        (1024, "byte", "kibibyte", "Binary storage (1 KiB)"),
        (1000, "byte", "kilobyte", "Decimal storage (1 KB)"),
        (1, "gibibyte", "gigabyte", "GiB to GB comparison"),
        (500, "megabyte", "gigabyte", "500 MB in GB"),
        (1, "terabyte", "gigabyte", "1 TB in GB"),
        (8, "bit", "byte", "Bits to bytes"),
        (1, "floppy", "megabyte", "Floppy disk capacity"),
        (1, "cd", "gigabyte", "CD capacity"),
        (1, "dvd", "gigabyte", "DVD capacity"),
        (1, "blu-ray", "gigabyte", "Blu-ray capacity"),
    ]
    
    for value, from_unit, to_unit, description in conversions:
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, float(value))
        set_test_input(node, 1, from_unit)
        set_test_input(node, 2, to_unit)
        node.compute()
        
        result = node.values["result"]
        if not result.is_error():
            print(f"{description:30} {value} {from_unit} = {result.value:.6f} {to_unit}")
        else:
            print(f"{description:30} ERROR: {result.value}")


def demo_speed_conversions():
    """Demonstrate network speed conversions"""
    print("\n" + "=" * 70)
    print("NETWORK SPEED CONVERSIONS")
    print("=" * 70)
    
    # List available units
    list_node = ListSpeedUnitsNode(0, 0)
    list_node.compute()
    print("\nAvailable Speed Units:")
    print(list_node.values["units"].value)
    print()
    
    conversions = [
        (1, "gbps", "mbps", "Gigabit to megabit"),
        (100, "mbps", "byte/s", "100 Mbps download speed"),
        (1, "mb/s", "mbps", "MB/s vs Mbps"),
        (1, "gigabit ethernet", "mbps", "Gigabit Ethernet"),
        (1, "fast ethernet", "mbps", "Fast Ethernet"),
        (1, "usb 2.0", "mbps", "USB 2.0 speed"),
        (1, "usb 3.0", "gbps", "USB 3.0 speed"),
        (1, "thunderbolt 3", "gbps", "Thunderbolt 3 speed"),
        (1, "modem 56k", "kbps", "56k modem"),
        (1, "t1", "mbps", "T1 line speed"),
        (1, "isdn", "kbps", "ISDN line speed"),
    ]
    
    for value, from_unit, to_unit, description in conversions:
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, float(value))
        set_test_input(node, 1, from_unit)
        set_test_input(node, 2, to_unit)
        node.compute()
        
        result = node.values["result"]
        if not result.is_error():
            print(f"{description:30} {value} {from_unit} = {result.value:.2f} {to_unit}")
        else:
            print(f"{description:30} ERROR: {result.value}")


def demo_practical_examples():
    """Demonstrate practical real-world examples"""
    print("\n" + "=" * 70)
    print("PRACTICAL EXAMPLES")
    print("=" * 70)
    
    # Example 1: Download time calculation
    print("\n1. Download Time Calculation:")
    print("   Downloading a 4.7 GB DVD over 100 Mbps connection")
    
    # Convert DVD size to megabits
    storage_node = ConvertStorageNode(0, 0)
    set_test_input(storage_node, 0, 4.7)
    set_test_input(storage_node, 1, "gigabyte")
    set_test_input(storage_node, 2, "megabit")
    storage_node.compute()
    
    size_in_megabits = storage_node.values["result"].value
    speed_mbps = 100
    time_seconds = size_in_megabits / speed_mbps
    time_minutes = time_seconds / 60
    
    print(f"   File size: {size_in_megabits:.0f} megabits")
    print(f"   Download time: {time_minutes:.1f} minutes ({time_seconds:.0f} seconds)")
    
    # Example 2: USB transfer speed comparison
    print("\n2. USB Transfer Speed Comparison:")
    print("   Transferring 10 GB file on different USB versions")
    
    for usb_type, unit in [("USB 2.0", "usb 2.0"), ("USB 3.0", "usb 3.0"), ("USB 3.1", "usb 3.1")]:
        # Convert USB speed to MB/s for practical understanding
        speed_node = ConvertSpeedNode(0, 0)
        set_test_input(speed_node, 0, 1.0)
        set_test_input(speed_node, 1, unit)
        set_test_input(speed_node, 2, "mb/s")
        speed_node.compute()
        
        speed_mbs = speed_node.values["result"].value
        file_size_gb = 10
        time_seconds = (file_size_gb * 1000) / speed_mbs
        
        print(f"   {usb_type:10} ({speed_mbs:.0f} MB/s): {time_seconds:.1f} seconds")
    
    # Example 3: Binary vs Decimal storage
    print("\n3. Binary vs Decimal Storage (The GiB vs GB Confusion):")
    print("   How hard drive manufacturers advertise vs actual capacity")
    
    advertised_tb = 1
    
    # Convert 1 TB to GiB to see actual usable space
    storage_node = ConvertStorageNode(0, 0)
    set_test_input(storage_node, 0, float(advertised_tb))
    set_test_input(storage_node, 1, "terabyte")
    set_test_input(storage_node, 2, "gibibyte")
    storage_node.compute()
    
    actual_gib = storage_node.values["result"].value
    
    print(f"   Advertised: {advertised_tb} TB (1,000,000,000,000 bytes)")
    print(f"   Actual: {actual_gib:.2f} GiB")
    print(f"   'Missing': {1024 - actual_gib:.2f} GiB")


if __name__ == "__main__":
    demo_storage_conversions()
    demo_speed_conversions()
    demo_practical_examples()
    print("\n" + "=" * 70)
    print("Demo complete!")
    print("=" * 70)
