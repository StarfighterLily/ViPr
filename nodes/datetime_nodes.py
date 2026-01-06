"""
Date and Time Operation Nodes for ViPr
Category 3: Date & Time Operations
"""
from datetime import datetime, timedelta, timezone
import time
from zoneinfo import ZoneInfo
from nodes.base import Node
from type_system import (
    IntType,
    FloatType,
    StringType,
    TypedValue,
    create_error_value,
)


class CurrentDateTimeNode(Node):
    """Get current date, time, or both
    
    Outputs:
        - datetime: Current datetime as string (YYYY-MM-DD HH:MM:SS format)
        - date: Current date as string (YYYY-MM-DD)
        - time: Current time as string (HH:MM:SS)
        - timestamp: Unix timestamp as float
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Current DateTime")
        self.add_output("datetime", [StringType()])
        self.add_output("date", [StringType()])
        self.add_output("time", [StringType()])
        self.add_output("timestamp", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        now = datetime.now()
        self.values["datetime"] = TypedValue(now.strftime("%Y-%m-%d %H:%M:%S"), StringType())
        self.values["date"] = TypedValue(now.strftime("%Y-%m-%d"), StringType())
        self.values["time"] = TypedValue(now.strftime("%H:%M:%S"), StringType())
        self.values["timestamp"] = TypedValue(now.timestamp(), FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"node_{id(self)}"
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Current DateTime\n"
            f"{indent}from datetime import datetime\n"
            f"{indent}now = datetime.now()\n"
            f"{indent}{output_var} = now.strftime('%Y-%m-%d %H:%M:%S')\n"
        )


class DateCreateNode(Node):
    """Create date from components (year, month, day)
    
    Inputs:
        - year: Year (e.g., 2025)
        - month: Month (1-12)
        - day: Day (1-31)
    
    Outputs:
        - date: Date string in YYYY-MM-DD format
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 80, title="Date Create")
        self.add_input("year", [IntType()])
        self.add_input("month", [IntType()])
        self.add_input("day", [IntType()])
        self.add_output("date", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        year_val = self._get_input_value(0)
        month_val = self._get_input_value(1)
        day_val = self._get_input_value(2)
        
        if not year_val or not month_val or not day_val:
            self.values["date"] = create_error_value("Missing input(s)")
            return
        
        if year_val.is_error() or month_val.is_error() or day_val.is_error():
            self.values["date"] = create_error_value("Input error")
            return
        
        try:
            dt = datetime(year_val.value, month_val.value, day_val.value)
            self.values["date"] = TypedValue(dt.strftime("%Y-%m-%d"), StringType())
        except (ValueError, OverflowError) as e:
            self.values["date"] = create_error_value(f"Invalid date: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        year_var = variable_map.get(self.input_sockets[0].get('connected_to'), "2000")
        month_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        day_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1")
        output_var = f"node_{id(self)}_date"
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Date Create\n"
            f"{indent}try:\n"
            f"{indent}    dt = datetime({year_var}, {month_var}, {day_var})\n"
            f"{indent}    {output_var} = dt.strftime('%Y-%m-%d')\n"
            f"{indent}except (ValueError, OverflowError) as e:\n"
            f"{indent}    {output_var} = f'Error: {{e}}'\n"
        )


class TimeCreateNode(Node):
    """Create time from components (hour, minute, second)
    
    Inputs:
        - hour: Hour (0-23)
        - minute: Minute (0-59)
        - second: Second (0-59)
    
    Outputs:
        - time: Time string in HH:MM:SS format
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 80, title="Time Create")
        self.add_input("hour", [IntType()])
        self.add_input("minute", [IntType()])
        self.add_input("second", [IntType()])
        self.add_output("time", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        hour_val = self._get_input_value(0)
        minute_val = self._get_input_value(1)
        second_val = self._get_input_value(2)
        
        if not hour_val or not minute_val or not second_val:
            self.values["time"] = create_error_value("Missing input(s)")
            return
        
        if hour_val.is_error() or minute_val.is_error() or second_val.is_error():
            self.values["time"] = create_error_value("Input error")
            return
        
        try:
            dt = datetime(2000, 1, 1, hour_val.value, minute_val.value, second_val.value)
            self.values["time"] = TypedValue(dt.strftime("%H:%M:%S"), StringType())
        except (ValueError, OverflowError) as e:
            self.values["time"] = create_error_value(f"Invalid time: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        hour_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        minute_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        second_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = f"node_{id(self)}"
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Time Create\n"
            f"{indent}from datetime import datetime\n"
            f"{indent}try:\n"
            f"{indent}    dt = datetime(2000, 1, 1, {hour_var}, {minute_var}, {second_var})\n"
            f"{indent}    {output_var} = dt.strftime('%H:%M:%S')\n"
            f"{indent}except (ValueError, OverflowError) as e:\n"
            f"{indent}    {output_var} = f'Error: {{e}}'\n"
        )


class DateFormatNode(Node):
    """Format date/time to string with custom pattern
    
    Inputs:
        - datetime: Date/time string (YYYY-MM-DD HH:MM:SS or YYYY-MM-DD)
        - format: Format pattern (e.g., %d/%m/%Y, %B %d, %Y)
    
    Outputs:
        - formatted: Formatted date string
    
    Common format codes:
        %Y - 4-digit year, %m - month, %d - day
        %H - hour (24h), %M - minute, %S - second
        %B - full month name, %A - full weekday name
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Date Format")
        self.add_input("datetime", [StringType()])
        self.add_input("format", [StringType()])
        self.add_output("formatted", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        dt_val = self._get_input_value(0)
        fmt_val = self._get_input_value(1)
        
        if not dt_val or not fmt_val:
            self.values["formatted"] = create_error_value("Missing input(s)")
            return
        
        if dt_val.is_error() or fmt_val.is_error():
            self.values["formatted"] = create_error_value("Input error")
            return
        
        try:
            # Try parsing with time first, then without
            try:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d")
            
            result = dt.strftime(fmt_val.value)
            self.values["formatted"] = TypedValue(result, StringType())
        except (ValueError, TypeError) as e:
            self.values["formatted"] = create_error_value(f"Format error: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        dt_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        fmt_var = variable_map.get(self.input_sockets[1].get('connected_to'))
        output_var = f"node_{self.id}_formatted"
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Date Format\n"
            f"{indent}try:\n"
            f"{indent}    try:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    except ValueError:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d')\n"
            f"{indent}    {output_var} = dt.strftime({fmt_var})\n"
            f"{indent}except (ValueError, TypeError) as e:\n"
            f"{indent}    {output_var} = f'Error: {{e}}'\n"
        )


class DateParseNode(Node):
    """Parse string to date with format pattern
    
    Inputs:
        - string: Date string to parse
        - format: Format pattern matching the input string
    
    Outputs:
        - datetime: Parsed datetime in YYYY-MM-DD HH:MM:SS format
        - date: Date part only (YYYY-MM-DD)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Date Parse")
        self.add_input("string", [StringType()])
        self.add_input("format", [StringType()])
        self.add_output("datetime", [StringType()])
        self.add_output("date", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        str_val = self._get_input_value(0)
        fmt_val = self._get_input_value(1)
        
        if not str_val or not fmt_val:
            self.values["datetime"] = create_error_value("Missing input(s)")
            self.values["date"] = create_error_value("Missing input(s)")
            return
        
        if str_val.is_error() or fmt_val.is_error():
            self.values["datetime"] = create_error_value("Input error")
            self.values["date"] = create_error_value("Input error")
            return
        
        try:
            dt = datetime.strptime(str_val.value, fmt_val.value)
            self.values["datetime"] = TypedValue(dt.strftime("%Y-%m-%d %H:%M:%S"), StringType())
            self.values["date"] = TypedValue(dt.strftime("%Y-%m-%d"), StringType())
        except (ValueError, TypeError) as e:
            self.values["datetime"] = create_error_value(f"Parse error: {e}")
            self.values["date"] = create_error_value(f"Parse error: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        fmt_var = variable_map.get(self.input_sockets[1].get('connected_to'))
        dt_var = f"node_{self.id}_datetime"
        date_var = f"node_{self.id}_date"
        
        variable_map[id(self)] = dt_var
        variable_map[id(self)] = date_var
        
        return (
            f"{indent}# Date Parse\n"
            f"{indent}try:\n"
            f"{indent}    dt = datetime.strptime({str_var}, {fmt_var})\n"
            f"{indent}    {dt_var} = dt.strftime('%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    {date_var} = dt.strftime('%Y-%m-%d')\n"
            f"{indent}except (ValueError, TypeError) as e:\n"
            f"{indent}    {dt_var} = f'Error: {{e}}'\n"
            f"{indent}    {date_var} = f'Error: {{e}}'\n"
        )


class DateDifferenceNode(Node):
    """Calculate difference between two dates
    
    Inputs:
        - date1: First date (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)
        - date2: Second date (same format)
    
    Outputs:
        - days: Difference in days (float)
        - hours: Difference in hours (float)
        - minutes: Difference in minutes (float)
        - seconds: Difference in seconds (float)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 80, title="Date Difference")
        self.add_input("date1", [StringType()])
        self.add_input("date2", [StringType()])
        self.add_output("days", [FloatType()])
        self.add_output("hours", [FloatType()])
        self.add_output("minutes", [FloatType()])
        self.add_output("seconds", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        date1_val = self._get_input_value(0)
        date2_val = self._get_input_value(1)
        
        if not date1_val or not date2_val:
            error = create_error_value("Missing input(s)")
            self.values["days"] = error
            self.values["hours"] = error
            self.values["minutes"] = error
            self.values["seconds"] = error
            return
        
        if date1_val.is_error() or date2_val.is_error():
            error = create_error_value("Input error")
            self.values["days"] = error
            self.values["hours"] = error
            self.values["minutes"] = error
            self.values["seconds"] = error
            return
        
        try:
            # Try parsing with time first, then without
            def parse_date(s):
                try:
                    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    return datetime.strptime(s, "%Y-%m-%d")
            
            dt1 = parse_date(date1_val.value)
            dt2 = parse_date(date2_val.value)
            
            delta = dt2 - dt1
            total_seconds = delta.total_seconds()
            
            self.values["days"] = TypedValue(total_seconds / 86400, FloatType())
            self.values["hours"] = TypedValue(total_seconds / 3600, FloatType())
            self.values["minutes"] = TypedValue(total_seconds / 60, FloatType())
            self.values["seconds"] = TypedValue(total_seconds, FloatType())
        except (ValueError, TypeError) as e:
            error = create_error_value(f"Date parse error: {e}")
            self.values["days"] = error
            self.values["hours"] = error
            self.values["minutes"] = error
            self.values["seconds"] = error
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        date1_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        date2_var = variable_map.get(self.input_sockets[1].get('connected_to'))
        
        days_var = f"node_{self.id}_days"
        hours_var = f"node_{self.id}_hours"
        minutes_var = f"node_{self.id}_minutes"
        seconds_var = f"node_{self.id}_seconds"
        
        variable_map[id(self)] = days_var
        variable_map[id(self)] = hours_var
        variable_map[id(self)] = minutes_var
        variable_map[id(self)] = seconds_var
        
        return (
            f"{indent}# Date Difference\n"
            f"{indent}try:\n"
            f"{indent}    def parse_date(s):\n"
            f"{indent}        try:\n"
            f"{indent}            return datetime.strptime(s, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}        except ValueError:\n"
            f"{indent}            return datetime.strptime(s, '%Y-%m-%d')\n"
            f"{indent}    dt1 = parse_date({date1_var})\n"
            f"{indent}    dt2 = parse_date({date2_var})\n"
            f"{indent}    delta = dt2 - dt1\n"
            f"{indent}    total_seconds = delta.total_seconds()\n"
            f"{indent}    {days_var} = total_seconds / 86400\n"
            f"{indent}    {hours_var} = total_seconds / 3600\n"
            f"{indent}    {minutes_var} = total_seconds / 60\n"
            f"{indent}    {seconds_var} = total_seconds\n"
            f"{indent}except (ValueError, TypeError) as e:\n"
            f"{indent}    {days_var} = {hours_var} = {minutes_var} = {seconds_var} = f'Error: {{e}}'\n"
        )


class DateAddNode(Node):
    """Add duration to a date
    
    Inputs:
        - date: Date string (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)
        - days: Days to add (can be negative)
        - hours: Hours to add (can be negative)
        - minutes: Minutes to add (can be negative)
        - seconds: Seconds to add (can be negative)
    
    Outputs:
        - result: New datetime (YYYY-MM-DD HH:MM:SS)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 90, title="Date Add")
        self.add_input("date", [StringType()])
        self.add_input("days", [IntType(), FloatType()])
        self.add_input("hours", [IntType(), FloatType()])
        self.add_input("minutes", [IntType(), FloatType()])
        self.add_input("seconds", [IntType(), FloatType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        date_val = self._get_input_value(0)
        days_val = self._get_input_value(1)
        hours_val = self._get_input_value(2)
        minutes_val = self._get_input_value(3)
        seconds_val = self._get_input_value(4)
        
        if not date_val:
            self.values["result"] = create_error_value("Missing date input")
            return
        
        if date_val.is_error():
            self.values["result"] = create_error_value("Date input error")
            return
        
        # Default to 0 if duration inputs are missing
        days = days_val.value if days_val and not days_val.is_error() else 0
        hours = hours_val.value if hours_val and not hours_val.is_error() else 0
        minutes = minutes_val.value if minutes_val and not minutes_val.is_error() else 0
        seconds = seconds_val.value if seconds_val and not seconds_val.is_error() else 0
        
        try:
            # Try parsing with time first, then without
            try:
                dt = datetime.strptime(date_val.value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                dt = datetime.strptime(date_val.value, "%Y-%m-%d")
            
            delta = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
            result_dt = dt + delta
            
            self.values["result"] = TypedValue(result_dt.strftime("%Y-%m-%d %H:%M:%S"), StringType())
        except (ValueError, TypeError, OverflowError) as e:
            self.values["result"] = create_error_value(f"Date add error: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        date_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        days_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        hours_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        minutes_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0")
        seconds_var = variable_map.get(self.input_sockets[4].get('connected_to'), "0")
        output_var = f"node_{self.id}_result"
        
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Date Add\n"
            f"{indent}try:\n"
            f"{indent}    try:\n"
            f"{indent}        dt = datetime.strptime({date_var}, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    except ValueError:\n"
            f"{indent}        dt = datetime.strptime({date_var}, '%Y-%m-%d')\n"
            f"{indent}    delta = timedelta(days={days_var}, hours={hours_var}, minutes={minutes_var}, seconds={seconds_var})\n"
            f"{indent}    result_dt = dt + delta\n"
            f"{indent}    {output_var} = result_dt.strftime('%Y-%m-%d %H:%M:%S')\n"
            f"{indent}except (ValueError, TypeError, OverflowError) as e:\n"
            f"{indent}    {output_var} = f'Error: {{e}}'\n"
        )


class DayOfWeekNode(Node):
    """Extract day of week from date
    
    Inputs:
        - date: Date string (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)
    
    Outputs:
        - name: Day name (Monday, Tuesday, etc.)
        - number: Day number (0=Monday, 6=Sunday)
        - abbr: Day abbreviation (Mon, Tue, etc.)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Day of Week")
        self.add_input("date", [StringType()])
        self.add_output("name", [StringType()])
        self.add_output("number", [IntType()])
        self.add_output("abbr", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        date_val = self._get_input_value(0)
        
        if not date_val or date_val.is_error():
            error = create_error_value("Missing or invalid date")
            self.values["name"] = error
            self.values["number"] = error
            self.values["abbr"] = error
            return
        
        try:
            # Try parsing with time first, then without
            try:
                dt = datetime.strptime(date_val.value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                dt = datetime.strptime(date_val.value, "%Y-%m-%d")
            
            self.values["name"] = TypedValue(dt.strftime("%A"), StringType())
            self.values["number"] = TypedValue(dt.weekday(), IntType())
            self.values["abbr"] = TypedValue(dt.strftime("%a"), StringType())
        except (ValueError, TypeError) as e:
            error = create_error_value(f"Parse error: {e}")
            self.values["name"] = error
            self.values["number"] = error
            self.values["abbr"] = error
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        date_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        name_var = f"node_{self.id}_name"
        number_var = f"node_{self.id}_number"
        abbr_var = f"node_{self.id}_abbr"
        
        variable_map[id(self)] = name_var
        variable_map[id(self)] = number_var
        variable_map[id(self)] = abbr_var
        
        return (
            f"{indent}# Day of Week\n"
            f"{indent}try:\n"
            f"{indent}    try:\n"
            f"{indent}        dt = datetime.strptime({date_var}, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    except ValueError:\n"
            f"{indent}        dt = datetime.strptime({date_var}, '%Y-%m-%d')\n"
            f"{indent}    {name_var} = dt.strftime('%A')\n"
            f"{indent}    {number_var} = dt.weekday()\n"
            f"{indent}    {abbr_var} = dt.strftime('%a')\n"
            f"{indent}except (ValueError, TypeError) as e:\n"
            f"{indent}    {name_var} = {abbr_var} = f'Error: {{e}}'\n"
            f"{indent}    {number_var} = -1\n"
        )


class DateExtractNode(Node):
    """Extract components from a date
    
    Inputs:
        - datetime: Date/time string (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)
    
    Outputs:
        - year: Year (e.g., 2025)
        - month: Month (1-12)
        - day: Day (1-31)
        - hour: Hour (0-23)
        - minute: Minute (0-59)
        - second: Second (0-59)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 100, title="Date Extract")
        self.add_input("datetime", [StringType()])
        self.add_output("year", [IntType()])
        self.add_output("month", [IntType()])
        self.add_output("day", [IntType()])
        self.add_output("hour", [IntType()])
        self.add_output("minute", [IntType()])
        self.add_output("second", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        dt_val = self._get_input_value(0)
        
        if not dt_val or dt_val.is_error():
            error = create_error_value("Missing or invalid datetime")
            self.values["year"] = error
            self.values["month"] = error
            self.values["day"] = error
            self.values["hour"] = error
            self.values["minute"] = error
            self.values["second"] = error
            return
        
        try:
            # Try parsing with time first, then without
            try:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d")
            
            self.values["year"] = TypedValue(dt.year, IntType())
            self.values["month"] = TypedValue(dt.month, IntType())
            self.values["day"] = TypedValue(dt.day, IntType())
            self.values["hour"] = TypedValue(dt.hour, IntType())
            self.values["minute"] = TypedValue(dt.minute, IntType())
            self.values["second"] = TypedValue(dt.second, IntType())
        except (ValueError, TypeError) as e:
            error = create_error_value(f"Parse error: {e}")
            self.values["year"] = error
            self.values["month"] = error
            self.values["day"] = error
            self.values["hour"] = error
            self.values["minute"] = error
            self.values["second"] = error
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        dt_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        
        year_var = f"node_{self.id}_year"
        month_var = f"node_{self.id}_month"
        day_var = f"node_{self.id}_day"
        hour_var = f"node_{self.id}_hour"
        minute_var = f"node_{self.id}_minute"
        second_var = f"node_{self.id}_second"
        
        variable_map[id(self)] = year_var
        variable_map[id(self)] = month_var
        variable_map[id(self)] = day_var
        variable_map[id(self)] = hour_var
        variable_map[id(self)] = minute_var
        variable_map[id(self)] = second_var
        
        return (
            f"{indent}# Date Extract\n"
            f"{indent}try:\n"
            f"{indent}    try:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    except ValueError:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d')\n"
            f"{indent}    {year_var} = dt.year\n"
            f"{indent}    {month_var} = dt.month\n"
            f"{indent}    {day_var} = dt.day\n"
            f"{indent}    {hour_var} = dt.hour\n"
            f"{indent}    {minute_var} = dt.minute\n"
            f"{indent}    {second_var} = dt.second\n"
            f"{indent}except (ValueError, TypeError) as e:\n"
            f"{indent}    {year_var} = {month_var} = {day_var} = -1\n"
            f"{indent}    {hour_var} = {minute_var} = {second_var} = -1\n"
        )


class UnixTimestampNode(Node):
    """Convert between Unix timestamp and readable date
    
    Inputs:
        - timestamp: Unix timestamp (seconds since epoch) - optional
        - datetime: Datetime string (YYYY-MM-DD HH:MM:SS) - optional
    
    Outputs:
        - timestamp: Unix timestamp as float
        - datetime: Datetime string (YYYY-MM-DD HH:MM:SS)
    
    If timestamp input provided, converts to datetime
    If datetime input provided, converts to timestamp
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 60, title="Unix Timestamp")
        self.add_input("timestamp", [IntType(), FloatType()])
        self.add_input("datetime", [StringType()])
        self.add_output("timestamp", [FloatType()])
        self.add_output("datetime", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        ts_val = self._get_input_value(0)
        dt_val = self._get_input_value(1)
        
        # Prioritize timestamp input
        if ts_val and not ts_val.is_error():
            try:
                dt = datetime.fromtimestamp(ts_val.value)
                self.values["datetime"] = TypedValue(dt.strftime("%Y-%m-%d %H:%M:%S"), StringType())
                self.values["timestamp"] = TypedValue(float(ts_val.value), FloatType())
            except (ValueError, OSError, OverflowError) as e:
                self.values["datetime"] = create_error_value(f"Timestamp error: {e}")
                self.values["timestamp"] = create_error_value(f"Timestamp error: {e}")
        elif dt_val and not dt_val.is_error():
            try:
                # Try parsing with time first, then without
                try:
                    dt = datetime.strptime(dt_val.value, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    dt = datetime.strptime(dt_val.value, "%Y-%m-%d")
                
                ts = dt.timestamp()
                self.values["timestamp"] = TypedValue(ts, FloatType())
                self.values["datetime"] = TypedValue(dt.strftime("%Y-%m-%d %H:%M:%S"), StringType())
            except (ValueError, TypeError) as e:
                self.values["datetime"] = create_error_value(f"Parse error: {e}")
                self.values["timestamp"] = create_error_value(f"Parse error: {e}")
        else:
            error = create_error_value("Need timestamp or datetime input")
            self.values["timestamp"] = error
            self.values["datetime"] = error
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        ts_input_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        dt_input_var = variable_map.get(self.input_sockets[1].get('connected_to'))
        
        ts_output_var = f"node_{self.id}_timestamp"
        dt_output_var = f"node_{self.id}_datetime"
        
        variable_map[id(self)] = ts_output_var
        variable_map[id(self)] = dt_output_var
        
        code = f"{indent}# Unix Timestamp\n"
        
        if ts_input_var:
            code += (
                f"{indent}try:\n"
                f"{indent}    dt = datetime.fromtimestamp({ts_input_var})\n"
                f"{indent}    {dt_output_var} = dt.strftime('%Y-%m-%d %H:%M:%S')\n"
                f"{indent}    {ts_output_var} = float({ts_input_var})\n"
                f"{indent}except (ValueError, OSError, OverflowError) as e:\n"
                f"{indent}    {dt_output_var} = f'Error: {{e}}'\n"
                f"{indent}    {ts_output_var} = 0.0\n"
            )
        elif dt_input_var:
            code += (
                f"{indent}try:\n"
                f"{indent}    try:\n"
                f"{indent}        dt = datetime.strptime({dt_input_var}, '%Y-%m-%d %H:%M:%S')\n"
                f"{indent}    except ValueError:\n"
                f"{indent}        dt = datetime.strptime({dt_input_var}, '%Y-%m-%d')\n"
                f"{indent}    {ts_output_var} = dt.timestamp()\n"
                f"{indent}    {dt_output_var} = dt.strftime('%Y-%m-%d %H:%M:%S')\n"
                f"{indent}except (ValueError, TypeError) as e:\n"
                f"{indent}    {dt_output_var} = f'Error: {{e}}'\n"
                f"{indent}    {ts_output_var} = 0.0\n"
            )
        else:
            code += (
                f"{indent}{ts_output_var} = 0.0\n"
                f"{indent}{dt_output_var} = 'Error: Need input'\n"
            )
        
        return code


class TimeZoneConvertNode(Node):
    """Convert datetime between time zones
    
    Inputs:
        - datetime: Datetime string (YYYY-MM-DD HH:MM:SS)
        - from_tz: Source timezone (e.g., 'UTC', 'America/New_York')
        - to_tz: Target timezone (e.g., 'UTC', 'Europe/London')
    
    Outputs:
        - converted: Converted datetime string
    
    Common timezones:
        UTC, America/New_York, America/Los_Angeles,
        Europe/London, Europe/Paris, Asia/Tokyo, etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 70, title="TZ Convert")
        self.add_input("datetime", [StringType()])
        self.add_input("from_tz", [StringType()])
        self.add_input("to_tz", [StringType()])
        self.add_output("converted", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        dt_val = self._get_input_value(0)
        from_tz_val = self._get_input_value(1)
        to_tz_val = self._get_input_value(2)
        
        if not dt_val or not from_tz_val or not to_tz_val:
            self.values["converted"] = create_error_value("Missing input(s)")
            return
        
        if dt_val.is_error() or from_tz_val.is_error() or to_tz_val.is_error():
            self.values["converted"] = create_error_value("Input error")
            return
        
        try:
            # Parse datetime
            try:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                dt = datetime.strptime(dt_val.value, "%Y-%m-%d")
            
            # Get timezones
            from_tz = ZoneInfo(from_tz_val.value)
            to_tz = ZoneInfo(to_tz_val.value)
            
            # Localize and convert
            dt_localized = dt.replace(tzinfo=from_tz)
            dt_converted = dt_localized.astimezone(to_tz)
            
            self.values["converted"] = TypedValue(
                dt_converted.strftime("%Y-%m-%d %H:%M:%S"),
                StringType()
            )
        except Exception as e:
            self.values["converted"] = create_error_value(f"TZ error: {e}")
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        dt_var = variable_map.get(self.input_sockets[0].get('connected_to'))
        from_tz_var = variable_map.get(self.input_sockets[1].get('connected_to'))
        to_tz_var = variable_map.get(self.input_sockets[2].get('connected_to'))
        output_var = f"node_{self.id}_converted"
        
        variable_map[id(self)] = output_var
        
        return (
            f"{indent}# Time Zone Convert\n"
            f"{indent}try:\n"
            f"{indent}    from zoneinfo import ZoneInfo\n"
            f"{indent}    try:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d %H:%M:%S')\n"
            f"{indent}    except ValueError:\n"
            f"{indent}        dt = datetime.strptime({dt_var}, '%Y-%m-%d')\n"
            f"{indent}    from_tz = ZoneInfo({from_tz_var})\n"
            f"{indent}    to_tz = ZoneInfo({to_tz_var})\n"
            f"{indent}    dt_localized = dt.replace(tzinfo=from_tz)\n"
            f"{indent}    dt_converted = dt_localized.astimezone(to_tz)\n"
            f"{indent}    {output_var} = dt_converted.strftime('%Y-%m-%d %H:%M:%S')\n"
            f"{indent}except Exception as e:\n"
            f"{indent}    {output_var} = f'Error: {{e}}'\n"
        )
