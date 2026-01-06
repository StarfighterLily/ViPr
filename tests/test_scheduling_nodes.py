"""
Tests for Scheduling & Timing Nodes (Category 14)
"""
import pytest
import time
from datetime import datetime
from nodes.scheduling_nodes import (
    CronScheduleNode, RateLimiterNode, CountdownTimerNode,
    PeriodicTriggerNode, TimeoutWatchdogNode, DebouncerNode,
    ThrottlerNode
)
from type_system import TypedValue, IntType, FloatType, StringType, BoolType


def set_test_input(node, input_index, value, value_type=None):
    """Helper to set test input by creating a mock connection"""
    if not isinstance(value, TypedValue):
        if value_type is None:
            # Infer type
            if isinstance(value, bool):
                value_type = BoolType()
            elif isinstance(value, int):
                value_type = IntType()
            elif isinstance(value, float):
                value_type = FloatType()
            elif isinstance(value, str):
                value_type = StringType()
            else:
                value_type = IntType()
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestCronScheduleNode:
    """Tests for CronScheduleNode"""
    
    def test_cron_schedule_every_minute(self):
        """Test cron pattern for every minute"""
        node = CronScheduleNode(0, 0)
        
        # Pattern: every minute
        set_test_input(node, 0, "* * * * *", StringType())
        
        # First call should trigger (first minute boundary)
        node.compute()
        should_run = node.values["should_run"].value
        assert isinstance(should_run, bool)
        # Should trigger on first execution
        assert should_run == True
        
        # Second call in same minute should not trigger again
        node.compute()
        should_run = node.values["should_run"].value
        assert should_run == False
    
    def test_cron_schedule_specific_time(self):
        """Test cron pattern for specific time"""
        node = CronScheduleNode(0, 0)
        
        # Pattern: 9:00 AM on weekdays (minute=0, hour=9, day=*, month=*, weekday=1-5)
        set_test_input(node, 0, "0 9 * * 1-5", StringType())
        
        # Use a specific timestamp for testing
        # 2025-12-15 09:00:00 (Monday)
        monday_9am = datetime(2025, 12, 15, 9, 0, 0).timestamp()
        set_test_input(node, 1, monday_9am, FloatType())
        
        node.compute()
        should_run = node.values["should_run"].value
        assert should_run == True
        
        # Different time should not trigger
        monday_8am = datetime(2025, 12, 15, 8, 0, 0).timestamp()
        set_test_input(node, 1, monday_8am, FloatType())
        node.last_match_time = None  # Reset to allow new match
        node.compute()
        should_run = node.values["should_run"].value
        assert should_run == False
    
    def test_cron_schedule_every_15_minutes(self):
        """Test cron pattern with */15 syntax"""
        node = CronScheduleNode(0, 0)
        
        # Pattern: every 15 minutes
        set_test_input(node, 0, "*/15 * * * *", StringType())
        
        # Test at minute 0 (divisible by 15)
        time_min0 = datetime(2025, 12, 15, 9, 0, 0).timestamp()
        set_test_input(node, 1, time_min0, FloatType())
        node.compute()
        assert node.values["should_run"].value == True
        
        # Test at minute 15
        node.last_match_time = None
        time_min15 = datetime(2025, 12, 15, 9, 15, 0).timestamp()
        set_test_input(node, 1, time_min15, FloatType())
        node.compute()
        assert node.values["should_run"].value == True
        
        # Test at minute 7 (not divisible by 15)
        node.last_match_time = None
        time_min7 = datetime(2025, 12, 15, 9, 7, 0).timestamp()
        set_test_input(node, 1, time_min7, FloatType())
        node.compute()
        assert node.values["should_run"].value == False
    
    def test_cron_schedule_invalid_pattern(self):
        """Test invalid cron pattern"""
        node = CronScheduleNode(0, 0)
        
        # Invalid pattern (too few fields)
        set_test_input(node, 0, "* *", StringType())
        
        node.compute()
        should_run = node.values["should_run"].value
        next_run = node.values["next_run"].value
        
        assert should_run == False
        assert "Invalid" in next_run


class TestRateLimiterNode:
    """Tests for RateLimiterNode"""
    
    def test_rate_limiter_basic(self):
        """Test basic rate limiting"""
        node = RateLimiterNode(0, 0)
        
        # Allow 3 operations per 10 seconds
        set_test_input(node, 1, 3, IntType())
        set_test_input(node, 2, 10.0, FloatType())
        
        # First trigger should be allowed
        set_test_input(node, 0, 1, IntType())
        node.compute()
        assert node.values["allowed"].value == True
        assert node.values["remaining"].value == 2
        
        # Second trigger (different value)
        set_test_input(node, 0, 2, IntType())
        node.compute()
        assert node.values["allowed"].value == True
        assert node.values["remaining"].value == 1
        
        # Third trigger
        set_test_input(node, 0, 3, IntType())
        node.compute()
        assert node.values["allowed"].value == True
        assert node.values["remaining"].value == 0
        
        # Fourth trigger should be blocked
        set_test_input(node, 0, 4, IntType())
        node.compute()
        assert node.values["allowed"].value == False
        assert node.values["remaining"].value == 0
    
    def test_rate_limiter_same_value_no_retrigger(self):
        """Test that same trigger value doesn't count multiple times"""
        node = RateLimiterNode(0, 0)
        
        set_test_input(node, 1, 5, IntType())
        set_test_input(node, 2, 10.0, FloatType())
        
        # Set trigger value
        set_test_input(node, 0, 1, IntType())
        node.compute()
        first_count = len(node.operation_history)
        
        # Same value again - should not add to count
        node.compute()
        second_count = len(node.operation_history)
        
        assert first_count == second_count


class TestCountdownTimerNode:
    """Tests for CountdownTimerNode"""
    
    def test_countdown_timer_basic(self):
        """Test basic countdown functionality"""
        node = CountdownTimerNode(0, 0)
        
        # 5 second countdown
        set_test_input(node, 0, 5.0, FloatType())
        set_test_input(node, 1, 0, IntType())
        
        # Start countdown
        node.compute()
        remaining1 = node.values["remaining"].value
        done1 = node.values["done"].value
        progress1 = node.values["progress"].value
        
        assert remaining1 <= 5.0
        assert done1 == False or remaining1 == 0
        assert 0 <= progress1 <= 1.0
        
        # Small delay then check again
        time.sleep(0.1)
        node.compute()
        remaining2 = node.values["remaining"].value
        progress2 = node.values["progress"].value
        
        assert remaining2 < remaining1 or remaining1 == 0
        assert progress2 >= progress1
    
    def test_countdown_timer_reset(self):
        """Test countdown reset functionality"""
        node = CountdownTimerNode(0, 0)
        
        set_test_input(node, 0, 2.0, FloatType())
        set_test_input(node, 1, 0, IntType())
        
        # Start countdown
        node.compute()
        time.sleep(0.1)
        node.compute()
        remaining_before_reset = node.values["remaining"].value
        
        # Reset by changing reset value
        set_test_input(node, 1, 1, IntType())
        node.compute()
        remaining_after_reset = node.values["remaining"].value
        
        # After reset, should have more time remaining
        assert remaining_after_reset > remaining_before_reset or remaining_before_reset == 0
    
    def test_countdown_timer_completion(self):
        """Test countdown completion detection"""
        node = CountdownTimerNode(0, 0)
        
        # Very short countdown
        set_test_input(node, 0, 0.05, FloatType())
        set_test_input(node, 1, 0, IntType())
        
        node.compute()
        time.sleep(0.1)
        node.compute()
        
        assert node.values["done"].value == True
        assert node.values["remaining"].value == 0.0
        assert node.values["progress"].value == 1.0


class TestPeriodicTriggerNode:
    """Tests for PeriodicTriggerNode"""
    
    def test_periodic_trigger_basic(self):
        """Test basic periodic triggering"""
        node = PeriodicTriggerNode(0, 0)
        
        # Trigger every 0.1 seconds
        set_test_input(node, 0, 0.1, FloatType())
        set_test_input(node, 1, True, BoolType())
        
        # First call initializes
        node.compute()
        first_triggered = node.values["triggered"].value
        first_count = node.values["count"].value
        
        # Should NOT trigger on first call (just initializes)
        assert first_triggered == False
        assert first_count == 0
        
        # Immediate second call - not enough time passed
        node.compute()
        second_triggered = node.values["triggered"].value
        
        assert second_triggered == False
        
        # After delay
        time.sleep(0.15)
        node.compute()
        third_triggered = node.values["triggered"].value
        third_count = node.values["count"].value
        
        assert third_triggered == True
        assert third_count == 1
    
    def test_periodic_trigger_disabled(self):
        """Test periodic trigger when disabled"""
        node = PeriodicTriggerNode(0, 0)
        
        set_test_input(node, 0, 0.1, FloatType())
        set_test_input(node, 1, False, BoolType())  # Disabled
        
        node.compute()
        time.sleep(0.15)
        node.compute()
        
        triggered = node.values["triggered"].value
        assert triggered == False


class TestTimeoutWatchdogNode:
    """Tests for TimeoutWatchdogNode"""
    
    def test_timeout_watchdog_no_timeout(self):
        """Test watchdog with activity within timeout"""
        node = TimeoutWatchdogNode(0, 0)
        
        # 1 second timeout
        set_test_input(node, 0, 1.0, FloatType())
        set_test_input(node, 1, "activity1", StringType())
        
        node.compute()
        timed_out = node.values["timed_out"].value
        elapsed = node.values["elapsed"].value
        time_remaining = node.values["time_remaining"].value
        
        assert timed_out == False
        assert elapsed < 1.0
        assert time_remaining > 0
    
    def test_timeout_watchdog_timeout_occurs(self):
        """Test watchdog timeout detection"""
        node = TimeoutWatchdogNode(0, 0)
        
        # Very short timeout
        set_test_input(node, 0, 0.05, FloatType())
        set_test_input(node, 1, "activity1", StringType())
        
        node.compute()
        time.sleep(0.1)
        node.compute()
        
        timed_out = node.values["timed_out"].value
        time_remaining = node.values["time_remaining"].value
        
        assert timed_out == True
        assert time_remaining == 0.0
    
    def test_timeout_watchdog_activity_reset(self):
        """Test watchdog reset on activity"""
        node = TimeoutWatchdogNode(0, 0)
        
        set_test_input(node, 0, 0.2, FloatType())
        set_test_input(node, 1, "activity1", StringType())
        
        node.compute()
        time.sleep(0.1)
        
        # Change activity before timeout
        set_test_input(node, 1, "activity2", StringType())
        node.compute()
        
        timed_out = node.values["timed_out"].value
        assert timed_out == False


class TestDebouncerNode:
    """Tests for DebouncerNode"""
    
    def test_debouncer_basic(self):
        """Test basic debouncing"""
        node = DebouncerNode(0, 0)
        
        # 0.1 second debounce delay
        set_test_input(node, 1, 0.1, FloatType())
        
        # Set initial value
        set_test_input(node, 0, 10, IntType())
        node.compute()
        
        # Should not be stable yet
        stable = node.values["stable"].value
        assert stable == False
        
        # Wait for stability
        time.sleep(0.15)
        node.compute()
        
        stable = node.values["stable"].value
        output = node.values["output"].value
        
        assert stable == True
        assert output == 10
    
    def test_debouncer_rapid_changes(self):
        """Test debouncer filters rapid changes"""
        node = DebouncerNode(0, 0)
        
        set_test_input(node, 1, 0.2, FloatType())
        
        # Rapid value changes
        for i in range(5):
            set_test_input(node, 0, i, IntType())
            node.compute()
            time.sleep(0.03)  # Less than debounce delay
        
        # Should not be stable due to changes
        stable = node.values["stable"].value
        assert stable == False
        
        # Wait for final value to stabilize
        time.sleep(0.25)
        node.compute()
        
        stable = node.values["stable"].value
        output = node.values["output"].value
        
        assert stable == True
        assert output == 4  # Last value


class TestThrottlerNode:
    """Tests for ThrottlerNode"""
    
    def test_throttler_basic(self):
        """Test basic throttling"""
        node = ThrottlerNode(0, 0)
        
        # Update at most once per 0.1 seconds
        set_test_input(node, 1, 0.1, FloatType())
        
        # First update
        set_test_input(node, 0, 1, IntType())
        node.compute()
        updated1 = node.values["updated"].value
        output1 = node.values["output"].value
        
        assert updated1 == True
        assert output1 == 1
        
        # Immediate second update - should be throttled
        set_test_input(node, 0, 2, IntType())
        node.compute()
        updated2 = node.values["updated"].value
        output2 = node.values["output"].value
        
        assert updated2 == False
        assert output2 == 1  # Still old value
        
        # After interval
        time.sleep(0.15)
        set_test_input(node, 0, 3, IntType())
        node.compute()
        updated3 = node.values["updated"].value
        output3 = node.values["output"].value
        
        assert updated3 == True
        assert output3 == 3


class TestSchedulingNodesCodeGeneration:
    """Tests for code generation in scheduling nodes"""
    
    def test_cron_schedule_code_generation(self):
        """Test CronScheduleNode code generation"""
        node = CronScheduleNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "from datetime import datetime" in code
        assert "cron_" in code
        assert "# Cron Schedule Check" in code
    
    def test_rate_limiter_code_generation(self):
        """Test RateLimiterNode code generation"""
        node = RateLimiterNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "ratelimit_" in code
        assert "# Rate Limiter" in code
    
    def test_countdown_timer_code_generation(self):
        """Test CountdownTimerNode code generation"""
        node = CountdownTimerNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "countdown_" in code
        assert "# Countdown Timer" in code
    
    def test_periodic_trigger_code_generation(self):
        """Test PeriodicTriggerNode code generation"""
        node = PeriodicTriggerNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "periodic_" in code
        assert "# Periodic Trigger" in code
    
    def test_timeout_watchdog_code_generation(self):
        """Test TimeoutWatchdogNode code generation"""
        node = TimeoutWatchdogNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "timeout_" in code
        assert "# Timeout Watchdog" in code
    
    def test_debouncer_code_generation(self):
        """Test DebouncerNode code generation"""
        node = DebouncerNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "debounce_" in code
        assert "# Debouncer" in code
    
    def test_throttler_code_generation(self):
        """Test ThrottlerNode code generation"""
        node = ThrottlerNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import time" in code
        assert "throttle_" in code
        assert "# Throttler" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
