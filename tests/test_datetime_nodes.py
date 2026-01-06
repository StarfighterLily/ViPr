"""
Tests for datetime nodes (Category 3)
"""
import pytest
from datetime import datetime, timedelta
from nodes.datetime_nodes import (
    CurrentDateTimeNode, DateCreateNode, TimeCreateNode, DateFormatNode,
    DateParseNode, DateDifferenceNode, DateAddNode, DayOfWeekNode,
    DateExtractNode, UnixTimestampNode, TimeZoneConvertNode
)
from type_system import TypedValue, IntType, FloatType, StringType


class TestCurrentDateTimeNode:
    """Tests for CurrentDateTimeNode"""
    
    def test_current_datetime_outputs(self):
        """Test that current datetime node outputs correct formats"""
        node = CurrentDateTimeNode(0, 0)
        node.compute()
        
        # Check all outputs are generated
        assert "datetime" in node.values
        assert "date" in node.values
        assert "time" in node.values
        assert "timestamp" in node.values
        
        # Check types
        assert node.values["datetime"].type == StringType()
        assert node.values["date"].type == StringType()
        assert node.values["time"].type == StringType()
        assert node.values["timestamp"].type == FloatType()
        
        # Verify format patterns
        datetime_str = node.values["datetime"].value
        date_str = node.values["date"].value
        time_str = node.values["time"].value
        
        # Should be able to parse outputs
        assert len(datetime_str.split()) == 2  # Date and time
        assert len(date_str.split('-')) == 3  # YYYY-MM-DD
        assert len(time_str.split(':')) == 3  # HH:MM:SS
    
    def test_code_generation(self):
        """Test code generation"""
        node = CurrentDateTimeNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "datetime.now()" in code
        assert "strftime" in code
        assert "node_" in code


class TestDateCreateNode:
    """Tests for DateCreateNode"""
    
    def test_create_valid_date(self):
        """Test creating a valid date"""
        node = DateCreateNode(0, 0)
        
        # Set inputs
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(2025, IntType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(12, IntType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(25, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["date"].is_error()
        assert node.values["date"].value == "2025-12-25"
    
    def test_invalid_date(self):
        """Test handling invalid date"""
        node = DateCreateNode(0, 0)
        
        # Set invalid inputs (Feb 30)
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(2025, IntType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(2, IntType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(30, IntType())}})()
        }
        
        node.compute()
        
        assert node.values["date"].is_error()


class TestTimeCreateNode:
    """Tests for TimeCreateNode"""
    
    def test_create_valid_time(self):
        """Test creating a valid time"""
        node = TimeCreateNode(0, 0)
        
        # Set inputs
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(14, IntType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(30, IntType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(45, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["time"].is_error()
        assert node.values["time"].value == "14:30:45"
    
    def test_invalid_time(self):
        """Test handling invalid time"""
        node = TimeCreateNode(0, 0)
        
        # Set invalid inputs (25 hours)
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(25, IntType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(0, IntType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(0, IntType())}})()
        }
        
        node.compute()
        
        assert node.values["time"].is_error()


class TestDateFormatNode:
    """Tests for DateFormatNode"""
    
    def test_format_date(self):
        """Test formatting a date"""
        node = DateFormatNode(0, 0)
        
        # Set inputs
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-12-25", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("%d/%m/%Y", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["formatted"].is_error()
        assert node.values["formatted"].value == "25/12/2025"
    
    def test_format_datetime_with_names(self):
        """Test formatting datetime with month/day names"""
        node = DateFormatNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-12-25 14:30:00", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("%B %d, %Y at %I:%M %p", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["formatted"].is_error()
        assert "December 25, 2025" in node.values["formatted"].value


class TestDateParseNode:
    """Tests for DateParseNode"""
    
    def test_parse_date(self):
        """Test parsing a date string"""
        node = DateParseNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("25/12/2025", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("%d/%m/%Y", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["datetime"].is_error()
        assert not node.values["date"].is_error()
        assert "2025-12-25" in node.values["datetime"].value
    
    def test_parse_invalid_format(self):
        """Test parsing with wrong format"""
        node = DateParseNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("25/12/2025", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("%Y-%m-%d", StringType())}})()
        }
        
        node.compute()
        
        assert node.values["datetime"].is_error()


class TestDateDifferenceNode:
    """Tests for DateDifferenceNode"""
    
    def test_date_difference(self):
        """Test calculating difference between dates"""
        node = DateDifferenceNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-02", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["days"].is_error()
        assert node.values["days"].value == 1.0
        assert node.values["hours"].value == 24.0
        assert node.values["minutes"].value == 1440.0
        assert node.values["seconds"].value == 86400.0
    
    def test_negative_difference(self):
        """Test difference when date2 is before date1"""
        node = DateDifferenceNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-02", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["days"].is_error()
        assert node.values["days"].value == -1.0


class TestDateAddNode:
    """Tests for DateAddNode"""
    
    def test_add_days(self):
        """Test adding days to a date"""
        node = DateAddNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(5, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["result"].is_error()
        assert "2025-01-06" in node.values["result"].value
    
    def test_add_hours_and_minutes(self):
        """Test adding hours and minutes"""
        node = DateAddNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01 10:00:00", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(0, IntType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(2, IntType())}})()
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(30, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["result"].is_error()
        assert "12:30:00" in node.values["result"].value
    
    def test_subtract_days(self):
        """Test subtracting days (negative input)"""
        node = DateAddNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-10", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(-5, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["result"].is_error()
        assert "2025-01-05" in node.values["result"].value


class TestDayOfWeekNode:
    """Tests for DayOfWeekNode"""
    
    def test_day_of_week(self):
        """Test extracting day of week"""
        node = DayOfWeekNode(0, 0)
        
        # 2025-01-01 is a Wednesday
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["name"].is_error()
        assert node.values["name"].value == "Wednesday"
        assert node.values["number"].value == 2  # 0=Monday, 2=Wednesday
        assert node.values["abbr"].value == "Wed"


class TestDateExtractNode:
    """Tests for DateExtractNode"""
    
    def test_extract_date_components(self):
        """Test extracting date components"""
        node = DateExtractNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-12-25 14:30:45", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["year"].is_error()
        assert node.values["year"].value == 2025
        assert node.values["month"].value == 12
        assert node.values["day"].value == 25
        assert node.values["hour"].value == 14
        assert node.values["minute"].value == 30
        assert node.values["second"].value == 45
    
    def test_extract_from_date_only(self):
        """Test extracting from date without time"""
        node = DateExtractNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-06-15", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["year"].is_error()
        assert node.values["year"].value == 2025
        assert node.values["month"].value == 6
        assert node.values["day"].value == 15
        # Time components should be 0 when not provided
        assert node.values["hour"].value == 0
        assert node.values["minute"].value == 0
        assert node.values["second"].value == 0


class TestUnixTimestampNode:
    """Tests for UnixTimestampNode"""
    
    def test_timestamp_to_datetime(self):
        """Test converting timestamp to datetime"""
        node = UnixTimestampNode(0, 0)
        
        # Known timestamp: 2025-01-01 00:00:00 UTC = ~1735689600
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue(1735689600, IntType())}})()
        }
        
        node.compute()
        
        assert not node.values["datetime"].is_error()
        # Should contain 2025-01-01 (time may vary based on local timezone)
        assert "2025-01-01" in node.values["datetime"].value
    
    def test_datetime_to_timestamp(self):
        """Test converting datetime to timestamp"""
        node = UnixTimestampNode(0, 0)
        
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01 00:00:00", StringType())}})()
        }
        
        node.compute()
        
        assert not node.values["timestamp"].is_error()
        # Should be a reasonable timestamp value (around 1735689600 depending on timezone)
        assert isinstance(node.values["timestamp"].value, float)
        assert node.values["timestamp"].value > 1700000000  # After 2023


class TestTimeZoneConvertNode:
    """Tests for TimeZoneConvertNode"""
    
    def test_utc_to_eastern(self):
        """Test converting UTC to Eastern time"""
        node = TimeZoneConvertNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01 12:00:00", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("UTC", StringType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("America/New_York", StringType())}})()
        }
        
        node.compute()
        
        # Should convert successfully (EST is UTC-5, EDT is UTC-4)
        assert not node.values["converted"].is_error()
        # In January, New York is in EST (UTC-5)
        assert "2025-01-01 07:00:00" in node.values["converted"].value
    
    def test_invalid_timezone(self):
        """Test handling invalid timezone"""
        node = TimeZoneConvertNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("2025-01-01 12:00:00", StringType())}})()
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("InvalidZone", StringType())}})()
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (), {'values': {'out': TypedValue("UTC", StringType())}})()
        }
        
        node.compute()
        
        assert node.values["converted"].is_error()


class TestCodeGeneration:
    """Tests for code generation of datetime nodes"""
    
    def test_all_nodes_generate_code(self):
        """Test that all datetime nodes can generate code"""
        nodes = [
            CurrentDateTimeNode(0, 0),
            DateCreateNode(0, 0),
            TimeCreateNode(0, 0),
            DateFormatNode(0, 0),
            DateParseNode(0, 0),
            DateDifferenceNode(0, 0),
            DateAddNode(0, 0),
            DayOfWeekNode(0, 0),
            DateExtractNode(0, 0),
            UnixTimestampNode(0, 0),
            TimeZoneConvertNode(0, 0),
        ]
        
        for node in nodes:
            variable_map = {}
            # Mock input connections if needed
            for i, socket in enumerate(node.input_sockets):
                variable_map[(f"mock_input_{i}", 999)] = f"input_{i}"
            
            code = node.generate_code(0, variable_map)
            assert isinstance(code, str)
            assert len(code) > 0
            assert "node_" in code or "datetime" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
