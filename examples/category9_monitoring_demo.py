"""
Category 9 Demonstration - Monitoring & Observability in Action
Shows practical examples of using all 9 monitoring nodes
"""

import sys
import time
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nodes.registry import NODE_REGISTRY
from type_system import TypedValue, StringType, IntType, FloatType, BoolType, ArrayType, DictType


def demo_1_structured_logging():
    """Demo 1: Structured logging with different severity levels"""
    print("\n" + "=" * 70)
    print("DEMO 1: STRUCTURED LOGGING")
    print("=" * 70)
    print("\nLogging messages with different severity levels:\n")
    
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    messages = [
        "Starting application initialization",
        "Database connection established",
        "High memory usage detected",
        "Failed to parse configuration file",
        "System shutdown initiated"
    ]
    
    for level, message in zip(levels, messages):
        node = NODE_REGISTRY["Logging"]((0, 0))
        
        # Set inputs
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(message, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(level, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("app", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        status = node.values["status"].value
        print(f"  [{level:8}] {message}")
        print(f"            Status: {status[:50]}...\n")


def demo_2_metrics_collection():
    """Demo 2: Collecting metrics with counters and gauges"""
    print("\n" + "=" * 70)
    print("DEMO 2: METRICS COLLECTION")
    print("=" * 70)
    print("\nCollecting API request metrics:\n")
    
    # Create counter for requests
    counter = NODE_REGISTRY["Metrics Counter"]((0, 0))
    counter.input_sockets[0]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue("requests_total", StringType())}})(),
        'source_socket': {'name': 'value'}
    }
    counter.input_sockets[1]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue(1, IntType())}})(),
        'source_socket': {'name': 'value'}
    }
    counter.input_sockets[2]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue("api", StringType())}})(),
        'source_socket': {'name': 'value'}
    }
    
    for i in range(3):
        counter.compute()
        print(f"  Request #{i+1}: {counter.values['current_value'].value} total")
    
    # Create gauge for response time
    print("\n  Response times (ms):")
    response_times = [45.2, 52.1, 48.7]
    
    for i, rt in enumerate(response_times):
        gauge = NODE_REGISTRY["Metrics Gauge"]((100, 0))
        gauge.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("response_time_ms", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        gauge.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(rt, FloatType())}})(),
            'source_socket': {'name': 'value'}
        }
        gauge.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("api", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        gauge.compute()
        print(f"    Request {i+1}: {gauge.values['current_value'].value:.1f}ms")


def demo_3_performance_profiling():
    """Demo 3: Performance profiling with timers"""
    print("\n" + "=" * 70)
    print("DEMO 3: PERFORMANCE PROFILING")
    print("=" * 70)
    print("\nTiming different operations:\n")
    
    operations = [
        ("database_query", 0.15),
        ("api_call", 0.25),
        ("file_write", 0.10)
    ]
    
    for op_name, delay in operations:
        # Start timer
        start = NODE_REGISTRY["Performance Timer"]((0, 0))
        start.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(op_name, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        start.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("start", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        start.compute()
        
        # Simulate work
        time.sleep(delay)
        
        # Stop timer
        stop = NODE_REGISTRY["Performance Timer"]((100, 0))
        stop.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(op_name, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        stop.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("result", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        stop.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("stop", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        stop.compute()
        
        elapsed = stop.values["elapsed_ms"].value
        expected = delay * 1000
        print(f"  {op_name:20} {elapsed:6.1f}ms (expected ~{expected:.0f}ms)")


def demo_4_error_tracking():
    """Demo 4: Error aggregation and tracking"""
    print("\n" + "=" * 70)
    print("DEMO 4: ERROR TRACKING")
    print("=" * 70)
    print("\nTracking errors from different components:\n")
    
    errors = [
        ("Connection timeout", "database"),
        ("Invalid token", "auth"),
        ("File not found", "storage"),
        ("Connection timeout", "database"),  # Duplicate
    ]
    
    for error_msg, context in errors:
        tracker = NODE_REGISTRY["Error Tracker"]((0, 0))
        tracker.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(error_msg, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        tracker.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(context, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        tracker.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("errors", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        tracker.compute()
        count = tracker.values["error_count"].value
        print(f"  [{context:10}] {error_msg:25} (Total errors: {count})")


def demo_5_event_pubsub():
    """Demo 5: Event publishing and subscribing"""
    print("\n" + "=" * 70)
    print("DEMO 5: EVENT PUB/SUB SYSTEM")
    print("=" * 70)
    print("\nPublishing events on different channels:\n")
    
    events = [
        ("user_login", {"user_id": 123, "timestamp": "2024-01-15T10:30:00"}),
        ("data_sync", {"records": 500, "duration_ms": 1250}),
        ("api_error", {"status": 500, "message": "Internal server error"}),
    ]
    
    print("  Publishing events:")
    for event_name, data in events:
        pub = NODE_REGISTRY["Event Publisher"]((0, 0))
        pub.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(event_name, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        pub.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(data, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        pub.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("events", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        pub.compute()
        print(f"    ✓ {event_name} -> {data}")
    
    # Subscribe to events
    print("\n  Subscribing to events:")
    sub = NODE_REGISTRY["Event Subscriber"]((100, 0))
    sub.input_sockets[0]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue("user_login", StringType())}})(),
        'source_socket': {'name': 'value'}
    }
    sub.input_sockets[1]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue("events", StringType())}})(),
        'source_socket': {'name': 'value'}
    }
    
    sub.compute()
    count = sub.values["event_count"].value
    print(f"    Received {count} event(s) for 'user_login'")


def demo_6_debug_inspection():
    """Demo 6: Debug inspection for troubleshooting"""
    print("\n" + "=" * 70)
    print("DEMO 6: DEBUG INSPECTION")
    print("=" * 70)
    print("\nInspecting values during execution:\n")
    
    test_values = [
        (42, "answer", IntType(), "int"),
        (3.14159, "pi", FloatType(), "float"),
        ("hello world", "greeting", StringType(), "str"),
        (True, "enabled", BoolType(), "bool"),
        ([1, 2, 3, 4, 5], "numbers", ArrayType(), "list"),
    ]
    
    for value, label, vtype, expected_type in test_values:
        inspector = NODE_REGISTRY["Debug Inspect"]((0, 0))
        inspector.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(value, vtype)}})(),
            'source_socket': {'name': 'value'}
        }
        inspector.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(label, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        inspector.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        inspector.compute()
        
        inspection = inspector.values["inspection_data"].value
        print(f"  [{label}]")
        print(f"    Value: {inspection['value']}")
        print(f"    Type: {inspection['type']}")


def demo_7_metrics_reporting():
    """Demo 7: Metrics reporting and summaries"""
    print("\n" + "=" * 70)
    print("DEMO 7: METRICS REPORTING")
    print("=" * 70)
    print("\nGenerating metrics summaries:\n")
    
    # Create some metrics first
    metrics_data = [
        ("requests", 1523, "api"),
        ("errors", 12, "api"),
        ("cache_hits", 8945, "cache"),
        ("cpu_usage", 65.5, "system"),
    ]
    
    print("  Creating metrics:")
    for name, value, namespace in metrics_data:
        if isinstance(value, float):
            node = NODE_REGISTRY["Metrics Gauge"]((0, 0))
            node.input_sockets[1]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(value, FloatType())}})(),
                'source_socket': {'name': 'value'}
            }
        else:
            node = NODE_REGISTRY["Metrics Counter"]((0, 0))
            node.input_sockets[1]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(value, IntType())}})(),
                'source_socket': {'name': 'value'}
            }
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(name, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(namespace, StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        print(f"    {namespace}/{name}: {value}")
    
    # Generate report
    print("\n  Metrics report for 'api' namespace:")
    reporter = NODE_REGISTRY["Metrics Reporter"]((0, 0))
    reporter.input_sockets[0]['connection'] = {
        'source_node': type('', (), {'values': {"value": TypedValue("api", StringType())}})(),
        'source_socket': {'name': 'value'}
    }
    
    reporter.compute()
    summary = reporter.values["metrics_summary"].value
    
    if isinstance(summary, dict):
        for key, value in summary.items():
            print(f"    {key:20} {value}")


def main():
    """Run all demonstrations"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  CATEGORY 9: MONITORING & OBSERVABILITY NODES DEMONSTRATION".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    try:
        demo_1_structured_logging()
        demo_2_metrics_collection()
        demo_3_performance_profiling()
        demo_4_error_tracking()
        demo_5_event_pubsub()
        demo_6_debug_inspection()
        demo_7_metrics_reporting()
        
        print("\n" + "=" * 70)
        print("✅ ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY")
        print("=" * 70 + "\n")
        
        return 0
    except Exception as e:
        print(f"\n❌ Error during demonstration: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
