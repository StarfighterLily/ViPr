"""
Monitoring & Observability Nodes for ViPr

Provides nodes for logging, metrics collection, performance profiling, 
error tracking, event streaming, and debugging:
- Structured logging with severity levels
- Metrics collection (counters, gauges, histograms)
- Performance profiling (timing, memory measurement)
- Error tracking and aggregation
- Event streaming (publish/subscribe pattern)
- Debug breakpoints and inspection
"""

import time
import logging
import threading
from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List
from nodes.base import Node
from type_system.value_types import (
    StringType, IntType, FloatType, BoolType, ArrayType, 
    DictType, AnyType, TypedValue, ErrorType, create_error_value
)


# Global logging configuration
_LOGGERS = {}
_METRICS = defaultdict(dict)
_METRICS_LOCK = threading.Lock()
_EVENTS = defaultdict(list)
_EVENTS_LOCK = threading.Lock()
_TIMERS = {}


def get_logger(name):
    """Get or create a logger"""
    if name not in _LOGGERS:
        logger = logging.getLogger(name)
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        _LOGGERS[name] = logger
    return _LOGGERS[name]


class LoggingNode(Node):
    """Structured logging with configurable severity levels"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Logging")
        self.add_input("message", [StringType()])
        self.add_input("level", [StringType()])
        self.add_input("logger_name", [StringType()])
        self.add_output("logged", [BoolType()])
        self.add_output("status", [StringType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, message, level, logger_name = self.get_inputs_safely(
            0, 1, 2, defaults=["", "INFO", "ViPr"]
        )
        if error:
            self.set_output_safely("logged", False, BoolType())
            self.set_output_safely("status", str(error), StringType())
            self.display_value = "Error: Invalid input"
            return
        
        if not message:
            self.set_output_safely("logged", False, BoolType())
            self.set_output_safely("status", "Empty message", StringType())
            self.display_value = "Empty message"
            return
        
        level = level.upper()
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if level not in valid_levels:
            level = "INFO"
        
        try:
            logger = get_logger(logger_name)
            log_method = getattr(logger, level.lower())
            log_method(message)
            
            self.set_output_safely("logged", True, BoolType())
            self.set_output_safely("status", f"Logged at {level}", StringType())
            self.display_value = f"{level}: {message[:30]}"
        except Exception as e:
            self.set_output_safely("logged", False, BoolType())
            self.set_output_safely("status", str(e), StringType())
            self.display_value = f"Error: {str(e)[:30]}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        message_var = variable_map.get(self.input_sockets[0].get('connection'), '"message"')
        level_var = variable_map.get(self.input_sockets[1].get('connection'), '"INFO"')
        logger_var = variable_map.get(self.input_sockets[2].get('connection'), '"ViPr"')
        output_var = f"log_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
import logging

def setup_logger(name):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    return logger

logger = setup_logger({logger_var})
log_method = getattr(logger, {level_var}.lower())
log_method({message_var})
{output_var} = True
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class MetricsCounterNode(Node):
    """Counter metrics - increment/decrement integer counters"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Metrics Counter")
        self.add_input("metric_name", [StringType()])
        self.add_input("increment", [IntType()])
        self.add_input("namespace", [StringType()])
        self.add_output("current_value", [IntType()])
        self.add_output("previous_value", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, metric_name, increment, namespace = self.get_inputs_safely(
            0, 1, 2, defaults=["", 1, "default"]
        )
        if error or not metric_name:
            self.set_output_safely("current_value", 0, IntType())
            self.set_output_safely("previous_value", 0, IntType())
            self.display_value = "Invalid input"
            return
        
        with _METRICS_LOCK:
            key = f"{namespace}.{metric_name}"
            if key not in _METRICS:
                _METRICS[key] = {"type": "counter", "value": 0}
            
            previous = _METRICS[key]["value"]
            _METRICS[key]["value"] += increment
            current = _METRICS[key]["value"]
        
        self.set_output_safely("current_value", current, IntType())
        self.set_output_safely("previous_value", previous, IntType())
        self.display_value = f"{metric_name}: {current}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        name_var = variable_map.get(self.input_sockets[0].get('connection'), '"metric"')
        incr_var = variable_map.get(self.input_sockets[1].get('connection'), '1')
        ns_var = variable_map.get(self.input_sockets[2].get('connection'), '"default"')
        output_var = f"counter_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
_metrics = {{}}

def increment_counter(name, increment=1, namespace="default"):
    key = f"{{namespace}}.{{name}}"
    if key not in _metrics:
        _metrics[key] = 0
    _metrics[key] += increment
    return _metrics[key]

{output_var} = increment_counter({name_var}, {incr_var}, {ns_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class MetricsGaugeNode(Node):
    """Gauge metrics - set numeric values that can go up or down"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Metrics Gauge")
        self.add_input("metric_name", [StringType()])
        self.add_input("value", [FloatType(), IntType()])
        self.add_input("namespace", [StringType()])
        self.add_output("current_value", [FloatType()])
        self.add_output("previous_value", [FloatType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, metric_name, value, namespace = self.get_inputs_safely(
            0, 1, 2, defaults=["", 0.0, "default"]
        )
        if error or not metric_name:
            self.set_output_safely("current_value", 0.0, FloatType())
            self.set_output_safely("previous_value", 0.0, FloatType())
            self.display_value = "Invalid input"
            return
        
        with _METRICS_LOCK:
            key = f"{namespace}.{metric_name}"
            if key not in _METRICS:
                _METRICS[key] = {"type": "gauge", "value": 0.0}
            
            previous = _METRICS[key]["value"]
            _METRICS[key]["value"] = float(value)
            current = _METRICS[key]["value"]
        
        self.set_output_safely("current_value", current, FloatType())
        self.set_output_safely("previous_value", previous, FloatType())
        self.display_value = f"{metric_name}: {current}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        name_var = variable_map.get(self.input_sockets[0].get('connection'), '"gauge"')
        val_var = variable_map.get(self.input_sockets[1].get('connection'), '0.0')
        ns_var = variable_map.get(self.input_sockets[2].get('connection'), '"default"')
        output_var = f"gauge_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
_gauges = {{}}

def set_gauge(name, value, namespace="default"):
    key = f"{{namespace}}.{{name}}"
    _gauges[key] = float(value)
    return _gauges[key]

{output_var} = set_gauge({name_var}, {val_var}, {ns_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class PerformanceTimerNode(Node):
    """Performance timing - measure operation duration"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Performance Timer")
        self.add_input("operation_name", [StringType()])
        self.add_input("value", [AnyType()])
        self.add_input("action", [StringType()])
        self.add_output("result", [AnyType()])
        self.add_output("elapsed_ms", [FloatType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, op_name, value, action = self.get_inputs_safely(
            0, 1, 2, defaults=["operation", None, "pass"]
        )
        if error or not op_name:
            self.set_output_safely("result", None, AnyType())
            self.set_output_safely("elapsed_ms", 0.0, FloatType())
            self.display_value = "Invalid input"
            return
        
        action = action.lower()
        if action == "start":
            _TIMERS[op_name] = time.time()
            self.set_output_safely("result", None, AnyType())
            self.set_output_safely("elapsed_ms", 0.0, FloatType())
            self.display_value = f"Timer started: {op_name}"
        elif action == "stop":
            if op_name in _TIMERS:
                elapsed = (time.time() - _TIMERS[op_name]) * 1000
                del _TIMERS[op_name]
                self.set_output_safely("result", value, AnyType())
                self.set_output_safely("elapsed_ms", elapsed, FloatType())
                self.display_value = f"{op_name}: {elapsed:.2f}ms"
            else:
                self.set_output_safely("result", value, AnyType())
                self.set_output_safely("elapsed_ms", 0.0, FloatType())
                self.display_value = "Timer not started"
        else:
            self.set_output_safely("result", value, AnyType())
            self.set_output_safely("elapsed_ms", 0.0, FloatType())
            self.display_value = "Unknown action"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        op_var = variable_map.get(self.input_sockets[0].get('connection'), '"op"')
        val_var = variable_map.get(self.input_sockets[1].get('connection'), 'None')
        action_var = variable_map.get(self.input_sockets[2].get('connection'), '"start"')
        output_var = f"timer_result_{id(self)}"
        elapsed_var = f"timer_elapsed_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
import time

_timers = {{}}

def time_operation(op_name, value, action):
    if action.lower() == "start":
        _timers[op_name] = time.time()
        return None, 0.0
    elif action.lower() == "stop":
        if op_name in _timers:
            elapsed = (time.time() - _timers[op_name]) * 1000
            del _timers[op_name]
            return value, elapsed
    return value, 0.0

{output_var}, {elapsed_var} = time_operation({op_var}, {val_var}, {action_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class ErrorTrackerNode(Node):
    """Error tracking - collect and aggregate errors"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Error Tracker")
        self.add_input("error", [ErrorType(), AnyType()])
        self.add_input("context", [StringType()])
        self.add_input("tracker_name", [StringType()])
        self.add_output("tracked", [BoolType()])
        self.add_output("error_count", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
        self.error_logs = {}
    
    def compute(self):
        error, err_value, context, tracker_name = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "", "default"]
        )
        if error:
            # Use the error itself
            err_msg = str(error)
        else:
            err_msg = str(err_value)
        
        if not tracker_name:
            tracker_name = "default"
        
        if tracker_name not in self.error_logs:
            self.error_logs[tracker_name] = []
        
        error_entry = {
            "message": err_msg,
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        self.error_logs[tracker_name].append(error_entry)
        
        count = len(self.error_logs[tracker_name])
        
        self.set_output_safely("tracked", True, BoolType())
        self.set_output_safely("error_count", count, IntType())
        self.display_value = f"Errors: {count}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        err_var = variable_map.get(self.input_sockets[0].get('connection'), '"error"')
        ctx_var = variable_map.get(self.input_sockets[1].get('connection'), '""')
        tracker_var = variable_map.get(self.input_sockets[2].get('connection'), '"default"')
        output_var = f"error_count_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
from datetime import datetime

_error_logs = {{}}

def track_error(error, context, tracker_name="default"):
    if tracker_name not in _error_logs:
        _error_logs[tracker_name] = []
    
    error_entry = {{
        "message": str(error),
        "context": context,
        "timestamp": datetime.now().isoformat()
    }}
    _error_logs[tracker_name].append(error_entry)
    return len(_error_logs[tracker_name])

{output_var} = track_error({err_var}, {ctx_var}, {tracker_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class EventPublisherNode(Node):
    """Event streaming - publish events to subscribers"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Event Publisher")
        self.add_input("event_name", [StringType()])
        self.add_input("event_data", [AnyType()])
        self.add_input("channel", [StringType()])
        self.add_output("published", [BoolType()])
        self.add_output("subscriber_count", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, event_name, event_data, channel = self.get_inputs_safely(
            0, 1, 2, defaults=["", None, "default"]
        )
        if error or not event_name:
            self.set_output_safely("published", False, BoolType())
            self.set_output_safely("subscriber_count", 0, IntType())
            self.display_value = "Invalid event"
            return
        
        with _EVENTS_LOCK:
            key = f"{channel}.{event_name}"
            event_entry = {
                "name": event_name,
                "data": event_data,
                "timestamp": datetime.now().isoformat()
            }
            _EVENTS[key].append(event_entry)
            subscriber_count = len(_EVENTS.get(f"{channel}.subscribers.{event_name}", []))
        
        self.set_output_safely("published", True, BoolType())
        self.set_output_safely("subscriber_count", subscriber_count, IntType())
        self.display_value = f"Published: {event_name}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        name_var = variable_map.get(self.input_sockets[0].get('connection'), '"event"')
        data_var = variable_map.get(self.input_sockets[1].get('connection'), 'None')
        ch_var = variable_map.get(self.input_sockets[2].get('connection'), '"default"')
        output_var = f"pub_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
from datetime import datetime

_events = {{}}

def publish_event(event_name, event_data, channel="default"):
    key = f"{{channel}}.{{event_name}}"
    if key not in _events:
        _events[key] = []
    
    event_entry = {{
        "name": event_name,
        "data": event_data,
        "timestamp": datetime.now().isoformat()
    }}
    _events[key].append(event_entry)
    return True

{output_var} = publish_event({name_var}, {data_var}, {ch_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class EventSubscriberNode(Node):
    """Event streaming - subscribe to events"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Event Subscriber")
        self.add_input("event_name", [StringType()])
        self.add_input("channel", [StringType()])
        self.add_output("events", [ArrayType()])
        self.add_output("event_count", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, event_name, channel = self.get_inputs_safely(
            0, 1, defaults=["", "default"]
        )
        if error or not event_name:
            self.set_output_safely("events", [], ArrayType())
            self.set_output_safely("event_count", 0, IntType())
            self.display_value = "Invalid subscription"
            return
        
        with _EVENTS_LOCK:
            key = f"{channel}.{event_name}"
            events = _EVENTS.get(key, [])
            count = len(events)
        
        self.set_output_safely("events", events, ArrayType())
        self.set_output_safely("event_count", count, IntType())
        self.display_value = f"Subscribed: {event_name} ({count})"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        name_var = variable_map.get(self.input_sockets[0].get('connection'), '"event"')
        ch_var = variable_map.get(self.input_sockets[1].get('connection'), '"default"')
        output_var = f"sub_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
_events = {{}}

def subscribe_to_events(event_name, channel="default"):
    key = f"{{channel}}.{{event_name}}"
    return _events.get(key, [])

{output_var} = subscribe_to_events({name_var}, {ch_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class DebugInspectNode(Node):
    """Debug inspection - inspect values for debugging"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Debug Inspect")
        self.add_input("value", [AnyType()])
        self.add_input("label", [StringType()])
        self.add_input("break_on_inspect", [BoolType()])
        self.add_output("value_out", [AnyType()])
        self.add_output("inspection_data", [DictType()])
        self.display_value = "None"
        self._update_socket_positions()
        self.paused = False
    
    def compute(self):
        error, value, label, break_flag = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "value", False]
        )
        if error:
            value = error
        
        label = label or "unnamed"
        
        # Create inspection data
        inspection = {
            "label": label,
            "type": type(value).__name__,
            "value": str(value),
            "timestamp": datetime.now().isoformat()
        }
        
        if isinstance(value, (list, dict)):
            inspection["length"] = len(value)
        
        # Optional breakpoint
        if break_flag:
            self.paused = True
            inspection["breakpoint"] = "paused"
            self.display_value = f"PAUSED: {label}"
        else:
            self.display_value = f"Debug: {label}"
        
        self.set_output_safely("value_out", value, AnyType())
        self.set_output_safely("inspection_data", inspection, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        val_var = variable_map.get(self.input_sockets[0].get('connection'), 'None')
        label_var = variable_map.get(self.input_sockets[1].get('connection'), '"value"')
        output_var = f"inspect_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
import pprint

def inspect_value(value, label="value"):
    print(f"[DEBUG] {{label}}: {{type(value).__name__}}")
    pprint.pprint(value, width=80)
    return value

{output_var} = inspect_value({val_var}, {label_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)


class MetricsReporterNode(Node):
    """Metrics reporting - get summary of collected metrics"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Metrics Reporter")
        self.add_input("namespace", [StringType()])
        self.add_output("metrics_summary", [DictType()])
        self.add_output("metric_count", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, namespace = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("metrics_summary", {}, DictType())
            self.set_output_safely("metric_count", 0, IntType())
            self.display_value = "Error"
            return
        
        namespace = namespace or "default"
        
        with _METRICS_LOCK:
            summary = {}
            count = 0
            for key, metric in _METRICS.items():
                if key.startswith(f"{namespace}."):
                    metric_name = key[len(f"{namespace}."):]
                    summary[metric_name] = metric["value"]
                    count += 1
        
        self.set_output_safely("metrics_summary", summary, DictType())
        self.set_output_safely("metric_count", count, IntType())
        self.display_value = f"Metrics: {count}"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        ns_var = variable_map.get(self.input_sockets[0].get('connection'), '"default"')
        output_var = f"report_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""
_metrics = {{}}

def get_metrics_summary(namespace="default"):
    summary = {{}}
    for key, value in _metrics.items():
        if key.startswith(f"{{namespace}}."):
            metric_name = key[len(f"{{namespace}}."):] 
            summary[metric_name] = value
    return summary

{output_var} = get_metrics_summary({ns_var})
"""
        return indent + code.strip().replace('\n', '\n' + indent)
