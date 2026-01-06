"""
Integration test: Chaining storage and speed conversions for download time calculation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nodes.unit_conversion_nodes import ConvertStorageNode, ConvertSpeedNode
from nodes.arithmetic_nodes import FullDivideNode
from type_system import TypedValue, FloatType, StringType


def set_test_input(node, input_index, value):
    """Helper to set node inputs"""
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


def calculate_download_time():
    """
    Calculate download time for a 1 GB file over 100 Mbps connection.
    Chain: Storage conversion -> Speed conversion -> Division
    """
    print("Calculating download time for 1 GB file at 100 Mbps...")
    
    # Step 1: Convert 1 GB to megabits
    storage_node = ConvertStorageNode(0, 0)
    set_test_input(storage_node, 0, 1.0)
    set_test_input(storage_node, 1, "gigabyte")
    set_test_input(storage_node, 2, "megabit")
    storage_node.compute()
    
    file_size_mbits = storage_node.values["result"]
    print(f"  File size: {file_size_mbits.value} Mbits")
    
    # Step 2: Calculate time = size / speed
    divide_node = FullDivideNode(0, 0)
    
    # Mock the connection from storage_node to divide_node
    class MockStorageNode:
        def __init__(self):
            self.values = {"result": file_size_mbits}
    
    mock_storage = MockStorageNode()
    divide_node.input_sockets[0]['connection'] = {
        'source_node': mock_storage,
        'source_socket': {'name': 'result'}
    }
    
    # Set speed directly
    set_test_input(divide_node, 1, 100.0)  # 100 Mbps
    
    divide_node.compute()
    time_seconds = divide_node.values["quotient"]  # Changed from "result" to "quotient"
    
    print(f"  Speed: 100 Mbps")
    print(f"  Download time: {time_seconds.value} seconds ({time_seconds.value / 60:.2f} minutes)")
    
    return time_seconds.value


def calculate_usb_transfer():
    """
    Calculate transfer time for 100 GB over USB 3.0.
    Uses legacy USB 3.0 speed unit.
    """
    print("\nCalculating USB 3.0 transfer time for 100 GB...")
    
    # Step 1: Convert USB 3.0 speed to MB/s
    speed_node = ConvertSpeedNode(0, 0)
    set_test_input(speed_node, 0, 1.0)
    set_test_input(speed_node, 1, "usb 3.0")
    set_test_input(speed_node, 2, "mb/s")
    speed_node.compute()
    
    usb_speed_mbs = speed_node.values["result"]
    print(f"  USB 3.0 speed: {usb_speed_mbs.value} MB/s")
    
    # Step 2: Calculate time = size / speed
    file_size_mb = 100 * 1000  # 100 GB in MB
    time_seconds = file_size_mb / usb_speed_mbs.value
    
    print(f"  File size: 100 GB ({file_size_mb} MB)")
    print(f"  Transfer time: {time_seconds:.1f} seconds ({time_seconds / 60:.2f} minutes)")
    
    return time_seconds


def compare_interfaces():
    """
    Compare transfer speeds across different interfaces.
    """
    print("\nComparing 10 GB file transfer across interfaces...")
    print("-" * 60)
    
    interfaces = [
        ("Fast Ethernet", "fast ethernet", "mbps"),
        ("Gigabit Ethernet", "gigabit ethernet", "mbps"),
        ("USB 2.0", "usb 2.0", "mbps"),
        ("USB 3.0", "usb 3.0", "gbps"),
        ("Thunderbolt 3", "thunderbolt 3", "gbps"),
    ]
    
    for name, unit, display_unit in interfaces:
        # Get speed
        speed_node = ConvertSpeedNode(0, 0)
        set_test_input(speed_node, 0, 1.0)
        set_test_input(speed_node, 1, unit)
        set_test_input(speed_node, 2, "mb/s")
        speed_node.compute()
        
        speed_mbs = speed_node.values["result"].value
        
        # Calculate time for 10 GB
        time_seconds = (10 * 1000) / speed_mbs
        
        # Get display speed
        display_node = ConvertSpeedNode(0, 0)
        set_test_input(display_node, 0, 1.0)
        set_test_input(display_node, 1, unit)
        set_test_input(display_node, 2, display_unit)
        display_node.compute()
        
        display_speed = display_node.values["result"].value
        
        print(f"  {name:20} {display_speed:6.0f} {display_unit:4} = {speed_mbs:6.0f} MB/s -> {time_seconds:6.1f}s")


if __name__ == "__main__":
    print("=" * 60)
    print("DIGITAL CONVERSION INTEGRATION TEST")
    print("=" * 60)
    print()
    
    time1 = calculate_download_time()
    time2 = calculate_usb_transfer()
    compare_interfaces()
    
    print()
    print("=" * 60)
    print("Integration test complete!")
    print("=" * 60)
    
    # Sanity checks
    assert 70 < time1 < 90, f"Download time {time1} seconds seems wrong"
    assert 150 < time2 < 170, f"USB transfer time {time2} seconds seems wrong"  # 100GB at 625 MB/s
    print("✓ All sanity checks passed")
