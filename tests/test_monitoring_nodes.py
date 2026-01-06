"""
Tests for Monitoring & Observability Nodes (Category 9)
"""

import pytest
import time
from nodes.monitoring_nodes import (
    LoggingNode, MetricsCounterNode, MetricsGaugeNode, PerformanceTimerNode,
    ErrorTrackerNode, EventPublisherNode, EventSubscriberNode,
    DebugInspectNode, MetricsReporterNode
)
from type_system import TypedValue, StringType, IntType, FloatType, BoolType, ArrayType, DictType, ErrorType, AnyType


class TestLoggingNode:
    """Test structured logging node"""
    
    def test_log_message_with_default_level(self):
        """Test logging with default INFO level"""
        node = LoggingNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("Test message", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("INFO", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("test_logger", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["logged"].value is True
        assert "INFO" in node.values["status"].value
    
    def test_log_with_different_levels(self):
        """Test logging with different severity levels"""
        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            node = LoggingNode(0, 0)
            
            node.input_sockets[0]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(f"Test {level}", StringType())}})(),
                'source_socket': {'name': 'value'}
            }
            node.input_sockets[1]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(level, StringType())}})(),
                'source_socket': {'name': 'value'}
            }
            node.input_sockets[2]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue("test", StringType())}})(),
                'source_socket': {'name': 'value'}
            }
            
            node.compute()
            assert node.values["logged"].value is True


class TestMetricsCounterNode:
    """Test counter metrics node"""
    
    def test_increment_counter(self):
        """Test incrementing a counter"""
        node = MetricsCounterNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("requests", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(1, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("api", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        first_value = node.values["current_value"].value
        assert first_value == 1
        assert node.values["previous_value"].value == 0
        
        # Increment again
        node.compute()
        second_value = node.values["current_value"].value
        assert second_value == 2
        assert node.values["previous_value"].value == 1
    
    def test_counter_with_namespace(self):
        """Test counter metrics with namespacing"""
        node1 = MetricsCounterNode(0, 0)
        node2 = MetricsCounterNode(100, 0)
        
        # Counter in namespace "ns1"
        node1.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("metric", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node1.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(5, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node1.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("ns1", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node1.compute()
        
        # Same metric name in namespace "ns2"
        node2.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("metric", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node2.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(10, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node2.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("ns2", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node2.compute()
        
        # They should be separate
        assert node1.values["current_value"].value == 5
        assert node2.values["current_value"].value == 10


class TestMetricsGaugeNode:
    """Test gauge metrics node"""
    
    def test_set_gauge_value(self):
        """Test setting gauge value"""
        node = MetricsGaugeNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("cpu_usage", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(75.5, FloatType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("system", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        assert node.values["current_value"].value == 75.5
        assert node.values["previous_value"].value == 0.0
        
        # Update gauge
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(80.0, FloatType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["current_value"].value == 80.0
        assert node.values["previous_value"].value == 75.5


class TestPerformanceTimerNode:
    """Test performance timer node"""
    
    def test_timer_start_stop(self):
        """Test starting and stopping timer"""
        start_node = PerformanceTimerNode(0, 0)
        stop_node = PerformanceTimerNode(100, 0)
        
        # Start timer
        start_node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("operation_test", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        start_node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(None, AnyType())}})(),
            'source_socket': {'name': 'value'}
        }
        start_node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("start", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        start_node.compute()
        
        # Sleep a bit
        time.sleep(0.1)
        
        # Stop timer
        stop_node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("operation_test", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        stop_node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("result", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        stop_node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("stop", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        stop_node.compute()
        
        elapsed = stop_node.values["elapsed_ms"].value
        assert elapsed >= 100.0  # At least 100ms


class TestErrorTrackerNode:
    """Test error tracking node"""
    
    def test_track_error(self):
        """Test tracking an error"""
        node = ErrorTrackerNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("Connection failed", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("database.connect", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("errors", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        assert node.values["tracked"].value is True
        assert node.values["error_count"].value == 1


class TestEventPublisherNode:
    """Test event publisher node"""
    
    def test_publish_event(self):
        """Test publishing an event"""
        node = EventPublisherNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("user_login", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue({"user_id": 123}, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("events", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        assert node.values["published"].value is True


class TestEventSubscriberNode:
    """Test event subscriber node"""
    
    def test_subscribe_to_events(self):
        """Test subscribing to events"""
        # First publish an event
        pub_node = EventPublisherNode(0, 0)
        pub_node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("test_event", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        pub_node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue({"data": "test"}, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        pub_node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("channel", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        pub_node.compute()
        
        # Then subscribe
        sub_node = EventSubscriberNode(100, 0)
        sub_node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("test_event", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        sub_node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("channel", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        sub_node.compute()
        
        events = sub_node.values["events"].value
        assert sub_node.values["event_count"].value == 1


class TestDebugInspectNode:
    """Test debug inspection node"""
    
    def test_inspect_value(self):
        """Test inspecting a value"""
        node = DebugInspectNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(42, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("answer", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value_out"].value == 42
        inspection = node.values["inspection_data"].value
        assert inspection["label"] == "answer"
        assert inspection["type"] == "int"


class TestMetricsReporterNode:
    """Test metrics reporter node"""
    
    def test_get_metrics_summary(self):
        """Test getting metrics summary"""
        # Create some metrics in a unique namespace
        unique_ns = f"test_reporter_{id(self)}"
        
        counter_node = MetricsCounterNode(0, 0)
        counter_node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("requests", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        counter_node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(10, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        counter_node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(unique_ns, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        counter_node.compute()

        # Get summary
        reporter = MetricsReporterNode(100, 0)
        reporter.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(unique_ns, StringType())}})(),
            'source_socket': {'name': 'value'}
        }

        reporter.compute()

        summary = reporter.values["metrics_summary"].value
        assert "requests" in summary
        assert summary["requests"] == 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
