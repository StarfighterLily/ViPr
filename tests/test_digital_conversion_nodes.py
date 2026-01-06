"""
Tests for digital unit conversion nodes (storage and speed).
"""

import pytest
from nodes.unit_conversion_nodes import ConvertStorageNode, ConvertSpeedNode
from type_system import TypedValue, FloatType, StringType


def set_test_input(node, input_index, value):
    """Mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        if isinstance(value, (int, float)):
            value = TypedValue(value, FloatType())
        elif isinstance(value, str):
            value = TypedValue(value, StringType())
        else:
            raise TypeError(f"Unsupported value type: {type(value)}")
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestConvertStorageNode:
    """Tests for storage unit conversion"""
    
    def test_bytes_to_kilobytes(self):
        """Test converting bytes to kilobytes (decimal)"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1000.0)
        set_test_input(node, 1, "byte")
        set_test_input(node, 2, "kilobyte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1.0
    
    def test_bytes_to_kibibytes(self):
        """Test converting bytes to kibibytes (binary)"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1024.0)
        set_test_input(node, 1, "byte")
        set_test_input(node, 2, "kibibyte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1.0
    
    def test_megabytes_to_gigabytes(self):
        """Test converting megabytes to gigabytes"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1000.0)
        set_test_input(node, 1, "megabyte")
        set_test_input(node, 2, "gigabyte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1.0
    
    def test_gibibytes_to_gigabytes(self):
        """Test difference between binary and decimal units"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "gibibyte")
        set_test_input(node, 2, "gigabyte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        # 1 GiB = 1.073741824 GB
        assert abs(result.value - 1.073741824) < 0.0001
    
    def test_bits_to_bytes(self):
        """Test converting bits to bytes"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 8.0)
        set_test_input(node, 1, "bit")
        set_test_input(node, 2, "byte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1.0
    
    def test_legacy_units_floppy(self):
        """Test legacy unit: floppy disk"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "floppy")
        set_test_input(node, 2, "megabyte")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        # 1.44 MB floppy
        assert abs(result.value - 1.47456) < 0.001
    
    def test_case_insensitive(self):
        """Test that unit names are case-insensitive"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "MEGABYTE")
        set_test_input(node, 2, "kb")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1000.0
    
    def test_unknown_unit_error(self):
        """Test error handling for unknown units"""
        node = ConvertStorageNode(0, 0)
        set_test_input(node, 0, 100.0)
        set_test_input(node, 1, "invalid_unit")
        set_test_input(node, 2, "byte")
        
        node.compute()
        result = node.values["result"]
        
        assert result.is_error()
        assert "Unknown storage unit" in result.value


class TestConvertSpeedNode:
    """Tests for network speed conversion"""
    
    def test_kbps_to_mbps(self):
        """Test converting kilobits per second to megabits per second"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1000.0)
        set_test_input(node, 1, "kbps")
        set_test_input(node, 2, "mbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1.0
    
    def test_mbps_to_bytes_per_second(self):
        """Test converting megabits per second to bytes per second"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "mbps")
        set_test_input(node, 2, "byte/s")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        # 1 Mbps = 125,000 bytes/s
        assert result.value == 125000.0
    
    def test_gigabit_ethernet(self):
        """Test legacy unit: gigabit ethernet"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "gigabit ethernet")
        set_test_input(node, 2, "mbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1000.0
    
    def test_usb_3_0_speed(self):
        """Test legacy unit: USB 3.0 speed"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "usb 3.0")
        set_test_input(node, 2, "gbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 5.0
    
    def test_56k_modem(self):
        """Test legacy unit: 56k modem"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "modem 56k")
        set_test_input(node, 2, "kbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 56.0
    
    def test_bytes_vs_bits(self):
        """Test difference between bytes/s and bits/s"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "mb/s")
        set_test_input(node, 2, "mbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        # 1 MB/s = 8 Mbps
        assert result.value == 8.0
    
    def test_binary_vs_decimal(self):
        """Test difference between binary (KiB/s) and decimal (KB/s)"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "mib/s")
        set_test_input(node, 2, "mb/s")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        # 1 MiB/s = 1.048576 MB/s
        assert abs(result.value - 1.048576) < 0.0001
    
    def test_case_insensitive(self):
        """Test that unit names are case-insensitive"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 1.0)
        set_test_input(node, 1, "GBPS")
        set_test_input(node, 2, "mbps")
        
        node.compute()
        result = node.values["result"]
        
        assert not result.is_error()
        assert result.value == 1000.0
    
    def test_unknown_unit_error(self):
        """Test error handling for unknown units"""
        node = ConvertSpeedNode(0, 0)
        set_test_input(node, 0, 100.0)
        set_test_input(node, 1, "invalid_unit")
        set_test_input(node, 2, "bps")
        
        node.compute()
        result = node.values["result"]
        
        assert result.is_error()
        assert "Unknown speed unit" in result.value


class TestCodeGeneration:
    """Tests for code generation"""
    
    def test_storage_code_generation(self):
        """Test that storage conversion generates valid code"""
        node = ConvertStorageNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "STORAGE_UNITS" in code
        assert "storage_result_" in code
        assert code.strip().startswith("#")
    
    def test_speed_code_generation(self):
        """Test that speed conversion generates valid code"""
        node = ConvertSpeedNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "SPEED_UNITS" in code
        assert "speed_result_" in code
        assert code.strip().startswith("#")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
