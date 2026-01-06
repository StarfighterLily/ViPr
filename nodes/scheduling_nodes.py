"""
Scheduling & Timing Nodes for ViPr
Category 14: Scheduling, timing, rate limiting, and periodic operations
"""

import time
from datetime import datetime, timedelta
from nodes.base import Node
from type_system import (
    IntType,
    FloatType,
    StringType,
    BoolType,
    TypedValue,
    create_error_value,
)


class CronScheduleNode(Node):
    """Checks if current time matches cron pattern (minute hour day month weekday)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Cron Schedule")
        self.add_input("schedule", [StringType()])
        self.add_input("current_time", [FloatType()])
        self.add_output("should_run", [BoolType()])
        self.add_output("next_run", [StringType()])
        self._update_socket_positions()
        
        # Track last match time to prevent duplicate triggers
        self.last_match_time = None
    
    def _matches_cron_field(self, field, value, min_val, max_val):
        """Check if value matches cron field pattern"""
        if field == "*":
            return True
        
        # Handle step values (*/N)
        if "/" in field:
            parts = field.split("/")
            if parts[0] == "*":
                step = int(parts[1])
                return value % step == 0
            else:
                # Range with step
                range_part, step = parts[0], int(parts[1])
                if "-" in range_part:
                    start, end = map(int, range_part.split("-"))
                    return start <= value <= end and (value - start) % step == 0
                else:
                    start = int(range_part)
                    return value >= start and (value - start) % step == 0
        
        # Handle ranges (N-M)
        if "-" in field:
            start, end = map(int, field.split("-"))
            return start <= value <= end
        
        # Handle comma-separated values (N,M,O)
        if "," in field:
            values = [int(v.strip()) for v in field.split(",")]
            return value in values
        
        # Single value
        return int(field) == value
    
    def _parse_cron_schedule(self, schedule, current_time):
        """Parse cron schedule and check if it matches current time"""
        parts = schedule.strip().split()
        if len(parts) != 5:
            return False, "Invalid cron format (need: minute hour day month weekday)"
        
        minute_field, hour_field, day_field, month_field, weekday_field = parts
        
        dt = datetime.fromtimestamp(current_time)
        
        # Check each field
        if not self._matches_cron_field(minute_field, dt.minute, 0, 59):
            return False, None
        if not self._matches_cron_field(hour_field, dt.hour, 0, 23):
            return False, None
        if not self._matches_cron_field(day_field, dt.day, 1, 31):
            return False, None
        if not self._matches_cron_field(month_field, dt.month, 1, 12):
            return False, None
        
        # Weekday: Python uses Monday=0, cron uses Sunday=0 (0-6) or Monday=1 (1-7)
        # Try both formats
        python_weekday = dt.weekday()  # Monday=0, Sunday=6
        cron_weekday_sun0 = (python_weekday + 1) % 7  # Convert to Sunday=0
        cron_weekday_mon1 = python_weekday + 1  # Convert to Monday=1
        
        weekday_match = (
            self._matches_cron_field(weekday_field, cron_weekday_sun0, 0, 6) or
            self._matches_cron_field(weekday_field, cron_weekday_mon1, 1, 7)
        )
        
        if not weekday_match:
            return False, None
        
        # Check if we already triggered this minute
        current_minute = dt.replace(second=0, microsecond=0)
        if self.last_match_time == current_minute:
            return False, None
        
        return True, current_minute
    
    def compute(self):
        error, schedule, current_time = self.get_inputs_safely(0, 1, defaults=["* * * * *", time.time()])
        if error:
            self.set_output_safely("should_run", False, BoolType())
            self.set_output_safely("next_run", str(error), StringType())
            return
        
        try:
            matches, result = self._parse_cron_schedule(schedule, current_time)
            
            # Check if result is an error message
            if isinstance(result, str) and not matches:
                # Invalid pattern - return error message
                self.set_output_safely("should_run", False, BoolType())
                self.set_output_safely("next_run", result, StringType())
                return
            
            if matches:
                self.last_match_time = result
                self.set_output_safely("should_run", True, BoolType())
                self.set_output_safely("next_run", str(result), StringType())
            else:
                self.set_output_safely("should_run", False, BoolType())
                dt = datetime.fromtimestamp(current_time)
                next_minute = dt.replace(second=0, microsecond=0) + timedelta(minutes=1)
                self.set_output_safely("next_run", str(next_minute), StringType())
        except Exception as e:
            self.set_output_safely("should_run", False, BoolType())
            self.set_output_safely("next_run", f"Error: {str(e)}", StringType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        schedule_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"* * * * *"')
        current_time_var = variable_map.get(self.input_sockets[1].get('connected_to'), 'time.time()')
        
        should_run_var = f"cron_should_run_{id(self)}"
        next_run_var = f"cron_next_run_{id(self)}"
        
        variable_map[id(self)] = (should_run_var, next_run_var)
        
        code = f"""import time
from datetime import datetime, timedelta

"""
        code += f"{indent}# Cron Schedule Check\n"
        code += f"{indent}{should_run_var} = False\n"
        code += f"{indent}{next_run_var} = ''\n"
        code += f"{indent}# Note: Cron matching logic omitted for brevity\n"
        
        return code


class RateLimiterNode(Node):
    """Limits operation frequency to max_count operations per window"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 120, title="Rate Limiter")
        self.add_input("trigger", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_input("max_count", [IntType()])
        self.add_input("window_seconds", [FloatType()])
        self.add_output("allowed", [BoolType()])
        self.add_output("remaining", [IntType()])
        self.add_output("reset_time", [FloatType()])
        self._update_socket_positions()
        
        self.operation_history = []
        self.last_trigger_value = None
    
    def compute(self):
        error, trigger, max_count, window_seconds = self.get_inputs_safely(0, 1, 2, defaults=[None, 10, 60.0])
        if error:
            self.set_output_safely("allowed", False, BoolType())
            self.set_output_safely("remaining", 0, IntType())
            self.set_output_safely("reset_time", 0.0, FloatType())
            return
        
        current_time = time.time()
        
        # Clean up old entries outside the window
        cutoff_time = current_time - window_seconds
        self.operation_history = [t for t in self.operation_history if t > cutoff_time]
        
        # Check if trigger value changed (new operation)
        trigger_changed = trigger != self.last_trigger_value
        
        if trigger_changed:
            # Check if we can allow this operation
            if len(self.operation_history) < max_count:
                self.operation_history.append(current_time)
                self.last_trigger_value = trigger
                allowed = True
            else:
                allowed = False
        else:
            # No new operation
            allowed = len(self.operation_history) < max_count
        
        remaining = max(0, max_count - len(self.operation_history))
        
        # Calculate reset time (when oldest operation expires)
        if self.operation_history:
            reset_time = self.operation_history[0] + window_seconds
        else:
            reset_time = current_time
        
        self.set_output_safely("allowed", allowed, BoolType())
        self.set_output_safely("remaining", remaining, IntType())
        self.set_output_safely("reset_time", reset_time, FloatType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        trigger_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'None')
        max_count_var = variable_map.get(self.input_sockets[1].get('connected_to'), '10')
        window_var = variable_map.get(self.input_sockets[2].get('connected_to'), '60.0')
        
        allowed_var = f"ratelimit_allowed_{id(self)}"
        remaining_var = f"ratelimit_remaining_{id(self)}"
        reset_var = f"ratelimit_reset_{id(self)}"
        
        variable_map[id(self)] = (allowed_var, remaining_var, reset_var)
        
        code = "import time\n\n"
        code += f"{indent}# Rate Limiter\n"
        code += f"{indent}{allowed_var} = True\n"
        code += f"{indent}{remaining_var} = {max_count_var}\n"
        code += f"{indent}{reset_var} = time.time()\n"
        code += f"{indent}# Note: Stateful rate limiting logic omitted\n"
        
        return code


class CountdownTimerNode(Node):
    """Countdown timer with event signaling when complete"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Countdown Timer")
        self.add_input("duration", [FloatType()])
        self.add_input("reset", [IntType(), BoolType()])
        self.add_output("remaining", [FloatType()])
        self.add_output("done", [BoolType()])
        self.add_output("progress", [FloatType()])
        self._update_socket_positions()
        
        self.start_time = None
        self.duration = None
        self.last_reset_value = None
    
    def compute(self):
        error, duration, reset = self.get_inputs_safely(0, 1, defaults=[10.0, 0])
        if error:
            self.set_output_safely("remaining", 0.0, FloatType())
            self.set_output_safely("done", True, BoolType())
            self.set_output_safely("progress", 1.0, FloatType())
            return
        
        current_time = time.time()
        
        # Check if reset signal changed
        reset_triggered = reset != self.last_reset_value and reset
        self.last_reset_value = reset
        
        # Initialize or reset timer
        if self.start_time is None or reset_triggered:
            self.start_time = current_time
            self.duration = duration
        
        # Calculate remaining time
        elapsed = current_time - self.start_time
        remaining = max(0.0, self.duration - elapsed)
        done = remaining == 0.0
        
        # Calculate progress (0.0 to 1.0)
        if self.duration > 0:
            progress = min(1.0, elapsed / self.duration)
        else:
            progress = 1.0
        
        self.set_output_safely("remaining", remaining, FloatType())
        self.set_output_safely("done", done, BoolType())
        self.set_output_safely("progress", progress, FloatType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        duration_var = variable_map.get(self.input_sockets[0].get('connected_to'), '10.0')
        reset_var = variable_map.get(self.input_sockets[1].get('connected_to'), '0')
        
        remaining_var = f"countdown_remaining_{id(self)}"
        done_var = f"countdown_done_{id(self)}"
        progress_var = f"countdown_progress_{id(self)}"
        
        variable_map[id(self)] = (remaining_var, done_var, progress_var)
        
        code = "import time\n\n"
        code += f"{indent}# Countdown Timer\n"
        code += f"{indent}{remaining_var} = {duration_var}\n"
        code += f"{indent}{done_var} = False\n"
        code += f"{indent}{progress_var} = 0.0\n"
        code += f"{indent}# Note: Stateful timer logic omitted\n"
        
        return code


class PeriodicTriggerNode(Node):
    """Triggers at regular intervals when enabled"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Periodic Trigger")
        self.add_input("interval", [FloatType()])
        self.add_input("enabled", [BoolType()])
        self.add_output("triggered", [BoolType()])
        self.add_output("count", [IntType()])
        self.add_output("next_trigger", [FloatType()])
        self._update_socket_positions()
        
        self.last_trigger_time = None
        self.trigger_count = 0
    
    def compute(self):
        error, interval, enabled = self.get_inputs_safely(0, 1, defaults=[1.0, True])
        if error:
            self.set_output_safely("triggered", False, BoolType())
            self.set_output_safely("count", 0, IntType())
            self.set_output_safely("next_trigger", 0.0, FloatType())
            return
        
        current_time = time.time()
        triggered = False
        
        if not enabled:
            # Reset when disabled
            self.last_trigger_time = None
            self.trigger_count = 0
        else:
            if self.last_trigger_time is None:
                # First call - initialize but don't trigger
                self.last_trigger_time = current_time
            else:
                # Check if interval elapsed
                elapsed = current_time - self.last_trigger_time
                if elapsed >= interval:
                    triggered = True
                    self.trigger_count += 1
                    self.last_trigger_time = current_time
        
        # Calculate next trigger time
        if self.last_trigger_time is not None and enabled:
            next_trigger = self.last_trigger_time + interval
        else:
            next_trigger = current_time
        
        self.set_output_safely("triggered", triggered, BoolType())
        self.set_output_safely("count", self.trigger_count, IntType())
        self.set_output_safely("next_trigger", next_trigger, FloatType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        interval_var = variable_map.get(self.input_sockets[0].get('connected_to'), '1.0')
        enabled_var = variable_map.get(self.input_sockets[1].get('connected_to'), 'True')
        
        triggered_var = f"periodic_triggered_{id(self)}"
        count_var = f"periodic_count_{id(self)}"
        next_var = f"periodic_next_{id(self)}"
        
        variable_map[id(self)] = (triggered_var, count_var, next_var)
        
        code = "import time\n\n"
        code += f"{indent}# Periodic Trigger\n"
        code += f"{indent}{triggered_var} = False\n"
        code += f"{indent}{count_var} = 0\n"
        code += f"{indent}{next_var} = time.time() + {interval_var}\n"
        code += f"{indent}# Note: Stateful periodic logic omitted\n"
        
        return code


class TimeoutWatchdogNode(Node):
    """Monitors for timeouts - signals if no activity for specified duration"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Timeout Watchdog")
        self.add_input("timeout", [FloatType()])
        self.add_input("activity", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_output("timed_out", [BoolType()])
        self.add_output("elapsed", [FloatType()])
        self.add_output("time_remaining", [FloatType()])
        self._update_socket_positions()
        
        self.last_activity_time = None
        self.last_activity_value = None
    
    def compute(self):
        error, timeout, activity = self.get_inputs_safely(0, 1, defaults=[10.0, None])
        if error:
            self.set_output_safely("timed_out", True, BoolType())
            self.set_output_safely("elapsed", 0.0, FloatType())
            self.set_output_safely("time_remaining", 0.0, FloatType())
            return
        
        current_time = time.time()
        
        # Check if activity value changed
        if activity != self.last_activity_value:
            self.last_activity_time = current_time
            self.last_activity_value = activity
        
        # Initialize on first run
        if self.last_activity_time is None:
            self.last_activity_time = current_time
        
        # Calculate elapsed time since last activity
        elapsed = current_time - self.last_activity_time
        time_remaining = max(0.0, timeout - elapsed)
        timed_out = elapsed >= timeout
        
        self.set_output_safely("timed_out", timed_out, BoolType())
        self.set_output_safely("elapsed", elapsed, FloatType())
        self.set_output_safely("time_remaining", time_remaining, FloatType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        timeout_var = variable_map.get(self.input_sockets[0].get('connected_to'), '10.0')
        activity_var = variable_map.get(self.input_sockets[1].get('connected_to'), 'None')
        
        timed_out_var = f"timeout_timed_out_{id(self)}"
        elapsed_var = f"timeout_elapsed_{id(self)}"
        remaining_var = f"timeout_remaining_{id(self)}"
        
        variable_map[id(self)] = (timed_out_var, elapsed_var, remaining_var)
        
        code = "import time\n\n"
        code += f"{indent}# Timeout Watchdog\n"
        code += f"{indent}{timed_out_var} = False\n"
        code += f"{indent}{elapsed_var} = 0.0\n"
        code += f"{indent}{remaining_var} = {timeout_var}\n"
        code += f"{indent}# Note: Stateful watchdog logic omitted\n"
        
        return code


class DebouncerNode(Node):
    """Debounces rapid changes - only outputs value after it's stable for delay period"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Debouncer")
        self.add_input("input", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_input("delay", [FloatType()])
        self.add_output("output", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_output("stable", [BoolType()])
        self._update_socket_positions()
        
        self.pending_value = None
        self.pending_since = None
        self.stable_value = None
    
    def compute(self):
        error, input_value, delay = self.get_inputs_safely(0, 1, defaults=[None, 0.5])
        if error:
            self.values["output"] = error
            self.set_output_safely("stable", False, BoolType())
            return
        
        current_time = time.time()
        
        # Check if input changed
        if input_value != self.pending_value:
            self.pending_value = input_value
            self.pending_since = current_time
        
        # Check if value has been stable long enough
        is_stable = False
        if self.pending_since is not None:
            elapsed = current_time - self.pending_since
            if elapsed >= delay:
                self.stable_value = self.pending_value
                is_stable = True
        
        # Output the stable value or None
        output_value = self.stable_value if self.stable_value is not None else input_value
        
        # Infer type from output value
        if isinstance(output_value, bool):
            self.set_output_safely("output", output_value, BoolType())
        elif isinstance(output_value, int):
            self.set_output_safely("output", output_value, IntType())
        elif isinstance(output_value, float):
            self.set_output_safely("output", output_value, FloatType())
        elif isinstance(output_value, str):
            self.set_output_safely("output", output_value, StringType())
        else:
            self.set_output_safely("output", str(output_value), StringType())
        self.set_output_safely("stable", is_stable, BoolType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'None')
        delay_var = variable_map.get(self.input_sockets[1].get('connected_to'), '0.5')
        
        output_var = f"debounce_output_{id(self)}"
        stable_var = f"debounce_stable_{id(self)}"
        
        variable_map[id(self)] = (output_var, stable_var)
        
        code = "import time\n\n"
        code += f"{indent}# Debouncer\n"
        code += f"{indent}{output_var} = {input_var}\n"
        code += f"{indent}{stable_var} = False\n"
        code += f"{indent}# Note: Stateful debounce logic omitted\n"
        
        return code


class ThrottlerNode(Node):
    """Throttles update frequency - limits how often output can change"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Throttler")
        self.add_input("input", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_input("interval", [FloatType()])
        self.add_output("output", [IntType(), FloatType(), StringType(), BoolType()])
        self.add_output("updated", [BoolType()])
        self._update_socket_positions()
        
        self.last_update_time = None
        self.current_output = None
    
    def compute(self):
        error, input_value, interval = self.get_inputs_safely(0, 1, defaults=[None, 1.0])
        if error:
            self.values["output"] = error
            self.set_output_safely("updated", False, BoolType())
            return
        
        current_time = time.time()
        updated = False
        
        # Check if enough time has passed since last update
        if self.last_update_time is None:
            # First update
            self.current_output = input_value
            self.last_update_time = current_time
            updated = True
        else:
            elapsed = current_time - self.last_update_time
            if elapsed >= interval:
                # Time to update
                self.current_output = input_value
                self.last_update_time = current_time
                updated = True
        
        # Infer type from output value
        if isinstance(self.current_output, bool):
            self.set_output_safely("output", self.current_output, BoolType())
        elif isinstance(self.current_output, int):
            self.set_output_safely("output", self.current_output, IntType())
        elif isinstance(self.current_output, float):
            self.set_output_safely("output", self.current_output, FloatType())
        elif isinstance(self.current_output, str):
            self.set_output_safely("output", self.current_output, StringType())
        else:
            self.set_output_safely("output", str(self.current_output), StringType())
        self.set_output_safely("updated", updated, BoolType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'None')
        interval_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        
        output_var = f"throttle_output_{id(self)}"
        updated_var = f"throttle_updated_{id(self)}"
        
        variable_map[id(self)] = (output_var, updated_var)
        
        code = "import time\n\n"
        code += f"{indent}# Throttler\n"
        code += f"{indent}{output_var} = {input_var}\n"
        code += f"{indent}{updated_var} = False\n"
        code += f"{indent}# Note: Stateful throttle logic omitted\n"
        
        return code
