"""
Statistical and Data Analysis Nodes
Implements statistical operations on arrays: median, percentile, mode, etc.
"""
from nodes.base import Node
from type_system import IntType, FloatType, ArrayType, TypedValue, create_error_value
import statistics
import math


class MedianNode(Node):
    """Calculate the median (middle value) of an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 60, title="Median")
        self.add_input("array", [ArrayType()])
        self.add_output("median", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        if not arr_val or arr_val.is_error():
            self.values["median"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                self.values["median"] = create_error_value("Input must be an array")
                return
            
            if len(arr) == 0:
                self.values["median"] = create_error_value("Cannot compute median of empty array")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["median"] = create_error_value("Array must contain only numbers")
                    return
            
            result = statistics.median(numeric_arr)
            result_type = FloatType() if isinstance(result, float) else IntType()
            self.set_output_safely("median", result, result_type)
        except Exception as e:
            self.values["median"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        output_var = f"node_{self.id}_median"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}{output_var} = statistics.median({input_var})\n"
        return code


class ModeNode(Node):
    """Calculate the mode (most frequent value) of an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 60, title="Mode")
        self.add_input("array", [ArrayType()])
        self.add_output("mode", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        if not arr_val or arr_val.is_error():
            self.values["mode"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                self.values["mode"] = create_error_value("Input must be an array")
                return
            
            if len(arr) == 0:
                self.values["mode"] = create_error_value("Cannot compute mode of empty array")
                return
            
            result = statistics.mode(arr)
            result_type = FloatType() if isinstance(result, float) else IntType()
            self.set_output_safely("mode", result, result_type)
        except statistics.StatisticsError:
            self.values["mode"] = create_error_value("No unique mode found")
        except Exception as e:
            self.values["mode"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        output_var = f"node_{self.id}_mode"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}{output_var} = statistics.mode({input_var})\n"
        return code


class StandardDeviationNode(Node):
    """Calculate standard deviation (population or sample)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 70, title="Std Dev")
        self.add_inputs(
            ("array", [ArrayType()]),
            ("is_sample", [IntType()])  # 0 for population, 1 for sample
        )
        self.add_output("stddev", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        is_sample_val = self._get_input_value(1)
        
        if not arr_val or arr_val.is_error():
            self.values["stddev"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                self.values["stddev"] = create_error_value("Input must be an array")
                return
            
            if len(arr) < 2:
                self.values["stddev"] = create_error_value("Need at least 2 values")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["stddev"] = create_error_value("Array must contain only numbers")
                    return
            
            # Check if sample or population
            is_sample = bool(is_sample_val.value) if is_sample_val and not is_sample_val.is_error() else False
            
            if is_sample:
                result = statistics.stdev(numeric_arr)
            else:
                result = statistics.pstdev(numeric_arr)
            
            self.set_output_safely("stddev", result, FloatType())
        except Exception as e:
            self.values["stddev"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        output_var = f"node_{self.id}_stddev"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}{output_var} = statistics.stdev({input_var})\n"
        return code


class VarianceNode(Node):
    """Calculate variance (population or sample)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 70, title="Variance")
        self.add_inputs(
            ("array", [ArrayType()]),
            ("is_sample", [IntType()])  # 0 for population, 1 for sample
        )
        self.add_output("variance", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        is_sample_val = self._get_input_value(1)
        
        if not arr_val or arr_val.is_error():
            self.values["variance"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                self.values["variance"] = create_error_value("Input must be an array")
                return
            
            if len(arr) < 2:
                self.values["variance"] = create_error_value("Need at least 2 values")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["variance"] = create_error_value("Array must contain only numbers")
                    return
            
            # Check if sample or population
            is_sample = bool(is_sample_val.value) if is_sample_val and not is_sample_val.is_error() else False
            
            if is_sample:
                result = statistics.variance(numeric_arr)
            else:
                result = statistics.pvariance(numeric_arr)
            
            self.set_output_safely("variance", result, FloatType())
        except Exception as e:
            self.values["variance"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        output_var = f"node_{self.id}_variance"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}{output_var} = statistics.variance({input_var})\n"
        return code


class PercentileNode(Node):
    """Calculate the nth percentile of an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 70, title="Percentile")
        self.add_inputs(
            ("array", [ArrayType()]),
            ("percentile", [IntType(), FloatType()])  # 0-100
        )
        self.add_output("result", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        pct_val = self._get_input_value(1)
        
        if not arr_val or arr_val.is_error():
            self.values["result"] = create_error_value("Invalid array input")
            return
        
        if not pct_val or pct_val.is_error():
            self.values["result"] = create_error_value("Invalid percentile input")
            return
        
        try:
            arr = arr_val.value
            percentile = pct_val.value
            
            if not isinstance(arr, (list, tuple)):
                self.values["result"] = create_error_value("First input must be an array")
                return
            
            if not isinstance(percentile, (int, float)) or percentile < 0 or percentile > 100:
                self.values["result"] = create_error_value("Percentile must be 0-100")
                return
            
            if len(arr) == 0:
                self.values["result"] = create_error_value("Cannot compute percentile of empty array")
                return
            
            # Convert to numeric values
            numeric_arr = sorted([x for x in arr if isinstance(x, (int, float))])
            
            if len(numeric_arr) != len(arr):
                self.values["result"] = create_error_value("Array must contain only numbers")
                return
            
            # Calculate percentile using linear interpolation
            index = (percentile / 100) * (len(numeric_arr) - 1)
            lower_idx = int(index)
            upper_idx = min(lower_idx + 1, len(numeric_arr) - 1)
            fraction = index - lower_idx
            
            result = numeric_arr[lower_idx] * (1 - fraction) + numeric_arr[upper_idx] * fraction
            result_type = FloatType() if isinstance(result, float) else IntType()
            self.set_output_safely("result", result, result_type)
        except Exception as e:
            self.values["result"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        pct_var = variable_map.get(self.input_sockets[1]['connection']['source_node'].id) if self.input_sockets[1].get('connection') else "percentile"
        output_var = f"node_{self.id}_percentile"
        variable_map[self.id] = output_var
        code = f"{indent}sorted_arr = sorted({input_var})\n"
        code += f"{indent}index = ({pct_var} / 100) * (len(sorted_arr) - 1)\n"
        code += f"{indent}lower_idx = int(index)\n"
        code += f"{indent}upper_idx = min(lower_idx + 1, len(sorted_arr) - 1)\n"
        code += f"{indent}fraction = index - lower_idx\n"
        code += f"{indent}{output_var} = sorted_arr[lower_idx] * (1 - fraction) + sorted_arr[upper_idx] * fraction\n"
        return code


class QuantileNode(Node):
    """Calculate quartiles (Q1, Q2, Q3) of an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 70, title="Quantile")
        self.add_input("array", [ArrayType()])
        self.add_output("Q1", [IntType(), FloatType()])  # 25th percentile
        self.add_output("Q2", [IntType(), FloatType()])  # 50th percentile (median)
        self.add_output("Q3", [IntType(), FloatType()])  # 75th percentile
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        if not arr_val or arr_val.is_error():
            self.values["Q1"] = create_error_value("Invalid array input")
            self.values["Q2"] = create_error_value("Invalid array input")
            self.values["Q3"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                raise ValueError("Input must be an array")
            
            if len(arr) < 2:
                raise ValueError("Need at least 2 values")
            
            # Convert to numeric values
            numeric_arr = sorted([x for x in arr if isinstance(x, (int, float))])
            
            if len(numeric_arr) != len(arr):
                raise ValueError("Array must contain only numbers")
            
            # Calculate quartiles using percentile method
            def percentile(arr, p):
                index = (p / 100) * (len(arr) - 1)
                lower_idx = int(index)
                upper_idx = min(lower_idx + 1, len(arr) - 1)
                fraction = index - lower_idx
                return arr[lower_idx] * (1 - fraction) + arr[upper_idx] * fraction
            
            q1 = percentile(numeric_arr, 25)
            q2 = percentile(numeric_arr, 50)
            q3 = percentile(numeric_arr, 75)
            
            result_type = FloatType()
            self.set_output_safely("Q1", q1, result_type)
            self.set_output_safely("Q2", q2, result_type)
            self.set_output_safely("Q3", q3, result_type)
        except Exception as e:
            error_val = create_error_value(f"Error: {str(e)}")
            self.values["Q1"] = error_val
            self.values["Q2"] = error_val
            self.values["Q3"] = error_val

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        q1_var = f"node_{self.id}_q1"
        q2_var = f"node_{self.id}_q2"
        q3_var = f"node_{self.id}_q3"
        variable_map[self.id] = (q1_var, q2_var, q3_var)
        
        code = f"{indent}sorted_arr = sorted({input_var})\n"
        code += f"{indent}def percentile(arr, p):\n"
        code += f"{indent}    index = (p / 100) * (len(arr) - 1)\n"
        code += f"{indent}    lower_idx = int(index)\n"
        code += f"{indent}    upper_idx = min(lower_idx + 1, len(arr) - 1)\n"
        code += f"{indent}    fraction = index - lower_idx\n"
        code += f"{indent}    return arr[lower_idx] * (1 - fraction) + arr[upper_idx] * fraction\n"
        code += f"{indent}{q1_var} = percentile(sorted_arr, 25)\n"
        code += f"{indent}{q2_var} = percentile(sorted_arr, 50)\n"
        code += f"{indent}{q3_var} = percentile(sorted_arr, 75)\n"
        return code


class MovingAverageNode(Node):
    """Calculate moving average with configurable window size"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 70, title="Moving Avg")
        self.add_inputs(
            ("array", [ArrayType()]),
            ("window", [IntType()])  # Window size
        )
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        window_val = self._get_input_value(1)
        
        if not arr_val or arr_val.is_error():
            self.values["result"] = create_error_value("Invalid array input")
            return
        
        if not window_val or window_val.is_error():
            self.values["result"] = create_error_value("Invalid window size")
            return
        
        try:
            arr = arr_val.value
            window = int(window_val.value)
            
            if not isinstance(arr, (list, tuple)):
                self.values["result"] = create_error_value("First input must be an array")
                return
            
            if window < 1 or window > len(arr):
                self.values["result"] = create_error_value("Window size must be 1 to array length")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["result"] = create_error_value("Array must contain only numbers")
                    return
            
            # Calculate moving average
            result = []
            for i in range(len(numeric_arr) - window + 1):
                window_sum = sum(numeric_arr[i:i+window])
                result.append(window_sum / window)
            
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        window_var = variable_map.get(self.input_sockets[1]['connection']['source_node'].id) if self.input_sockets[1].get('connection') else "window"
        output_var = f"node_{self.id}_moving_avg"
        variable_map[self.id] = output_var
        code = f"{indent}{output_var} = []\n"
        code += f"{indent}for i in range(len({input_var}) - {window_var} + 1):\n"
        code += f"{indent}    window_sum = sum({input_var}[i:i+{window_var}])\n"
        code += f"{indent}    {output_var}.append(window_sum / {window_var})\n"
        return code


class ZScoreNode(Node):
    """Calculate Z-score (standardized score) for each value in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 110, 60, title="Z-Score")
        self.add_input("array", [ArrayType()])
        self.add_output("z_scores", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        if not arr_val or arr_val.is_error():
            self.values["z_scores"] = create_error_value("Invalid array input")
            return
        
        try:
            arr = arr_val.value
            if not isinstance(arr, (list, tuple)):
                self.values["z_scores"] = create_error_value("Input must be an array")
                return
            
            if len(arr) < 2:
                self.values["z_scores"] = create_error_value("Need at least 2 values")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["z_scores"] = create_error_value("Array must contain only numbers")
                    return
            
            # Calculate mean and standard deviation
            mean = statistics.mean(numeric_arr)
            stdev = statistics.stdev(numeric_arr)
            
            if stdev == 0:
                self.values["z_scores"] = create_error_value("Standard deviation is zero")
                return
            
            # Calculate Z-scores
            z_scores = [(x - mean) / stdev for x in numeric_arr]
            self.set_output_safely("z_scores", z_scores, ArrayType())
        except Exception as e:
            self.values["z_scores"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        output_var = f"node_{self.id}_z_scores"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}mean = statistics.mean({input_var})\n"
        code += f"{indent}stdev = statistics.stdev({input_var})\n"
        code += f"{indent}{output_var} = [(x - mean) / stdev for x in {input_var}]\n"
        return code


class CorrelationNode(Node):
    """Calculate Pearson correlation coefficient between two arrays"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Correlation")
        self.add_inputs(
            ("array1", [ArrayType()]),
            ("array2", [ArrayType()])
        )
        self.add_output("correlation", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        arr1_val = self._get_input_value(0)
        arr2_val = self._get_input_value(1)
        
        if not arr1_val or arr1_val.is_error():
            self.values["correlation"] = create_error_value("Invalid first array")
            return
        
        if not arr2_val or arr2_val.is_error():
            self.values["correlation"] = create_error_value("Invalid second array")
            return
        
        try:
            arr1 = arr1_val.value
            arr2 = arr2_val.value
            
            if not isinstance(arr1, (list, tuple)) or not isinstance(arr2, (list, tuple)):
                self.values["correlation"] = create_error_value("Both inputs must be arrays")
                return
            
            if len(arr1) != len(arr2):
                self.values["correlation"] = create_error_value("Arrays must have same length")
                return
            
            if len(arr1) < 2:
                self.values["correlation"] = create_error_value("Need at least 2 values in each array")
                return
            
            # Convert to numeric values
            numeric_arr1 = []
            numeric_arr2 = []
            for i, item in enumerate(arr1):
                if isinstance(item, (int, float)):
                    numeric_arr1.append(item)
                else:
                    self.values["correlation"] = create_error_value("First array must contain only numbers")
                    return
            
            for item in arr2:
                if isinstance(item, (int, float)):
                    numeric_arr2.append(item)
                else:
                    self.values["correlation"] = create_error_value("Second array must contain only numbers")
                    return
            
            # Calculate correlation using statistics
            result = statistics.correlation(numeric_arr1, numeric_arr2)
            self.set_output_safely("correlation", result, FloatType())
        except AttributeError:
            # statistics.correlation not available in Python < 3.10
            try:
                self.values["correlation"] = create_error_value("Python 3.10+ required for correlation")
            except Exception as e:
                self.values["correlation"] = create_error_value(f"Error: {str(e)}")
        except Exception as e:
            self.values["correlation"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var1 = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array1"
        input_var2 = variable_map.get(self.input_sockets[1]['connection']['source_node'].id) if self.input_sockets[1].get('connection') else "array2"
        output_var = f"node_{self.id}_correlation"
        variable_map[self.id] = output_var
        code = f"{indent}import statistics\n"
        code += f"{indent}{output_var} = statistics.correlation({input_var1}, {input_var2})\n"
        return code


class HistogramNode(Node):
    """Group array values into histogram bins"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 70, title="Histogram")
        self.add_inputs(
            ("array", [ArrayType()]),
            ("bins", [IntType()])  # Number of bins
        )
        self.add_output("histogram", [ArrayType()])  # List of bin counts
        self._update_socket_positions()

    def compute(self):
        arr_val = self._get_input_value(0)
        bins_val = self._get_input_value(1)
        
        if not arr_val or arr_val.is_error():
            self.values["histogram"] = create_error_value("Invalid array input")
            return
        
        if not bins_val or bins_val.is_error():
            self.values["histogram"] = create_error_value("Invalid bins input")
            return
        
        try:
            arr = arr_val.value
            bins = int(bins_val.value)
            
            if not isinstance(arr, (list, tuple)):
                self.values["histogram"] = create_error_value("First input must be an array")
                return
            
            if bins < 1:
                self.values["histogram"] = create_error_value("Number of bins must be >= 1")
                return
            
            if len(arr) == 0:
                self.values["histogram"] = create_error_value("Cannot histogram empty array")
                return
            
            # Convert to numeric values
            numeric_arr = []
            for item in arr:
                if isinstance(item, (int, float)):
                    numeric_arr.append(item)
                else:
                    self.values["histogram"] = create_error_value("Array must contain only numbers")
                    return
            
            # Calculate bin edges
            min_val = min(numeric_arr)
            max_val = max(numeric_arr)
            
            if min_val == max_val:
                # All values are the same
                histogram = [0] * bins
                histogram[0] = len(numeric_arr)
            else:
                bin_width = (max_val - min_val) / bins
                histogram = [0] * bins
                
                for value in numeric_arr:
                    bin_idx = int((value - min_val) / bin_width)
                    # Handle edge case where value == max_val
                    if bin_idx >= bins:
                        bin_idx = bins - 1
                    histogram[bin_idx] += 1
            
            self.set_output_safely("histogram", histogram, ArrayType())
        except Exception as e:
            self.values["histogram"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        input_var = variable_map.get(self.input_sockets[0]['connection']['source_node'].id) if self.input_sockets[0].get('connection') else "array"
        bins_var = variable_map.get(self.input_sockets[1]['connection']['source_node'].id) if self.input_sockets[1].get('connection') else "bins"
        output_var = f"node_{self.id}_histogram"
        variable_map[self.id] = output_var
        code = f"{indent}min_val = min({input_var})\n"
        code += f"{indent}max_val = max({input_var})\n"
        code += f"{indent}{output_var} = [0] * {bins_var}\n"
        code += f"{indent}bin_width = (max_val - min_val) / {bins_var} if max_val > min_val else 1\n"
        code += f"{indent}for value in {input_var}:\n"
        code += f"{indent}    bin_idx = int((value - min_val) / bin_width) if bin_width > 0 else 0\n"
        code += f"{indent}    if bin_idx >= {bins_var}:\n"
        code += f"{indent}        bin_idx = {bins_var} - 1\n"
        code += f"{indent}    {output_var}[bin_idx] += 1\n"
        return code



class LinearRegressionNode(Node):
    """Fit a linear model (y = mx + b) to data points"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Linear Regression")
        self.add_input("x_values", [ArrayType()])
        self.add_input("y_values", [ArrayType()])
        self.add_output("slope", [FloatType()])
        self.add_output("intercept", [FloatType()])
        self.add_output("r_squared", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_arr, y_arr = self.get_inputs_safely(0, 1)
        if error:
            self.values["slope"] = error
            self.values["intercept"] = error
            self.values["r_squared"] = error
            return
        
        try:
            if not isinstance(x_arr, (list, tuple)) or not isinstance(y_arr, (list, tuple)):
                raise ValueError("Inputs must be arrays")
            
            if len(x_arr) == 0 or len(y_arr) == 0:
                raise ValueError("Arrays cannot be empty")
            
            if len(x_arr) != len(y_arr):
                raise ValueError("X and Y arrays must have same length")
            
            # Convert to numeric
            x_vals = [float(v) for v in x_arr]
            y_vals = [float(v) for v in y_arr]
            
            n = len(x_vals)
            sum_x = sum(x_vals)
            sum_y = sum(y_vals)
            sum_xy = sum(x * y for x, y in zip(x_vals, y_vals))
            sum_x2 = sum(x**2 for x in x_vals)
            
            # Calculate slope and intercept
            denominator = n * sum_x2 - sum_x**2
            if abs(denominator) < 1e-10:
                raise ValueError("Cannot fit line (singular matrix)")
            
            slope = (n * sum_xy - sum_x * sum_y) / denominator
            intercept = (sum_y - slope * sum_x) / n
            
            # Calculate R-squared
            y_mean = sum_y / n
            ss_tot = sum((y - y_mean)**2 for y in y_vals)
            ss_res = sum((y - (slope * x + intercept))**2 for x, y in zip(x_vals, y_vals))
            
            if abs(ss_tot) < 1e-10:
                r_squared = 1.0 if abs(ss_res) < 1e-10 else 0.0
            else:
                r_squared = 1 - (ss_res / ss_tot)
            
            self.set_output_safely("slope", slope, FloatType())
            self.set_output_safely("intercept", intercept, FloatType())
            self.set_output_safely("r_squared", r_squared, FloatType())
        except Exception as e:
            err = create_error_value(f"Error: {str(e)}")
            self.values["slope"] = err
            self.values["intercept"] = err
            self.values["r_squared"] = err

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_var = variable_map.get(self.input_sockets[0].get('connection'), "x_values") if self.input_sockets[0].get('connection') else "x_values"
        y_var = variable_map.get(self.input_sockets[1].get('connection'), "y_values") if self.input_sockets[1].get('connection') else "y_values"
        
        code = f"{indent}# Linear Regression\n"
        code += f"{indent}n = len({x_var})\n"
        code += f"{indent}sum_x = sum({x_var})\n"
        code += f"{indent}sum_y = sum({y_var})\n"
        code += f"{indent}sum_xy = sum(x * y for x, y in zip({x_var}, {y_var}))\n"
        code += f"{indent}sum_x2 = sum(x**2 for x in {x_var})\n"
        code += f"{indent}denominator = n * sum_x2 - sum_x**2\n"
        code += f"{indent}slope = (n * sum_xy - sum_x * sum_y) / denominator\n"
        code += f"{indent}intercept = (sum_y - slope * sum_x) / n\n"
        code += f"{indent}y_mean = sum_y / n\n"
        code += f"{indent}ss_tot = sum((y - y_mean)**2 for y in {y_var})\n"
        code += f"{indent}ss_res = sum((y - (slope * x + intercept))**2 for x, y in zip({x_var}, {y_var}))\n"
        code += f"{indent}r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0\n"
        
        variable_map[id(self)] = f"slope_{self.id}"
        return code


class PolynomialFitNode(Node):
    """Fit a polynomial curve to data points"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Polynomial Fit")
        self.add_input("x_values", [ArrayType()])
        self.add_input("y_values", [ArrayType()])
        self.add_input("degree", [IntType()])
        self.add_output("coefficients", [ArrayType()])
        self.add_output("r_squared", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_arr, y_arr, degree = self.get_inputs_safely(0, 1, 2, defaults=[None, None, 2])
        if error:
            self.values["coefficients"] = error
            self.values["r_squared"] = error
            return
        
        try:
            if not isinstance(x_arr, (list, tuple)) or not isinstance(y_arr, (list, tuple)):
                raise ValueError("Inputs must be arrays")
            
            if len(x_arr) == 0 or len(y_arr) == 0:
                raise ValueError("Arrays cannot be empty")
            
            if len(x_arr) != len(y_arr):
                raise ValueError("X and Y arrays must have same length")
            
            degree = int(degree)
            if degree < 0 or degree > len(x_arr) - 1:
                raise ValueError(f"Degree must be between 0 and {len(x_arr) - 1}")
            
            # Convert to numeric
            x_vals = [float(v) for v in x_arr]
            y_vals = [float(v) for v in y_arr]
            
            # Use numpy-free polynomial fit via Vandermonde matrix
            n = len(x_vals)
            
            # Build Vandermonde matrix
            A = []
            for x in x_vals:
                row = [x**i for i in range(degree + 1)]
                A.append(row)
            
            # Simple Gaussian elimination for polynomial fit
            coeffs = self._solve_linear_system(A, y_vals)
            
            # Calculate R-squared
            y_mean = sum(y_vals) / len(y_vals)
            ss_tot = sum((y - y_mean)**2 for y in y_vals)
            
            # Evaluate polynomial at x points
            y_pred = []
            for x in x_vals:
                y = sum(c * (x**i) for i, c in enumerate(coeffs))
                y_pred.append(y)
            
            ss_res = sum((y_actual - y_fit)**2 for y_actual, y_fit in zip(y_vals, y_pred))
            
            if abs(ss_tot) < 1e-10:
                r_squared = 1.0 if abs(ss_res) < 1e-10 else 0.0
            else:
                r_squared = 1 - (ss_res / ss_tot)
            
            self.set_output_safely("coefficients", coeffs, ArrayType())
            self.set_output_safely("r_squared", r_squared, FloatType())
        except Exception as e:
            err = create_error_value(f"Error: {str(e)}")
            self.values["coefficients"] = err
            self.values["r_squared"] = err

    def _solve_linear_system(self, A, b):
        """Solve Ax=b using least squares for overdetermined systems"""
        # For overdetermined systems, use normal equations: A^T A x = A^T b
        n_eqs = len(A)  # number of equations (rows)
        n_vars = len(A[0])  # number of variables (cols)
        
        if n_eqs == n_vars:
            # Square system - use Gaussian elimination
            n = n_eqs
            aug = [A[i] + [b[i]] for i in range(n)]
            
            # Forward elimination
            for col in range(n):
                # Partial pivoting
                max_row = col
                for row in range(col + 1, n):
                    if abs(aug[row][col]) > abs(aug[max_row][col]):
                        max_row = row
                aug[col], aug[max_row] = aug[max_row], aug[col]
                
                if abs(aug[col][col]) < 1e-10:
                    continue
                
                for row in range(col + 1, n):
                    if abs(aug[col][col]) > 1e-10:
                        factor = aug[row][col] / aug[col][col]
                        for j in range(col, n + 1):
                            aug[row][j] -= factor * aug[col][j]
            
            # Back substitution
            x = [0] * n
            for i in range(n - 1, -1, -1):
                x[i] = aug[i][n]
                if abs(aug[i][i]) > 1e-10:
                    for j in range(i + 1, n):
                        x[i] -= aug[i][j] * x[j]
                    x[i] /= aug[i][i]
            
            return x
        else:
            # Overdetermined system - use least squares via normal equations
            # Compute A^T A
            ATA = []
            for i in range(n_vars):
                row = []
                for j in range(n_vars):
                    val = sum(A[k][i] * A[k][j] for k in range(n_eqs))
                    row.append(val)
                ATA.append(row)
            
            # Compute A^T b
            ATb = [sum(A[k][i] * b[k] for k in range(n_eqs)) for i in range(n_vars)]
            
            # Solve normal system ATA x = ATb
            aug = [ATA[i] + [ATb[i]] for i in range(n_vars)]
            
            # Gaussian elimination
            for col in range(n_vars):
                # Partial pivoting
                max_row = col
                for row in range(col + 1, n_vars):
                    if abs(aug[row][col]) > abs(aug[max_row][col]):
                        max_row = row
                aug[col], aug[max_row] = aug[max_row], aug[col]
                
                if abs(aug[col][col]) < 1e-10:
                    continue
                
                for row in range(col + 1, n_vars):
                    if abs(aug[col][col]) > 1e-10:
                        factor = aug[row][col] / aug[col][col]
                        for j in range(col, n_vars + 1):
                            aug[row][j] -= factor * aug[col][j]
            
            # Back substitution
            x = [0] * n_vars
            for i in range(n_vars - 1, -1, -1):
                x[i] = aug[i][n_vars]
                if abs(aug[i][i]) > 1e-10:
                    for j in range(i + 1, n_vars):
                        x[i] -= aug[i][j] * x[j]
                    x[i] /= aug[i][i]
            
            return x

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_var = variable_map.get(self.input_sockets[0].get('connection'), "x_values") if self.input_sockets[0].get('connection') else "x_values"
        y_var = variable_map.get(self.input_sockets[1].get('connection'), "y_values") if self.input_sockets[1].get('connection') else "y_values"
        degree_var = variable_map.get(self.input_sockets[2].get('connection'), "2") if self.input_sockets[2].get('connection') else "2"
        
        code = f"{indent}# Polynomial Fit using numpy.polyfit\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}coeffs = np.polyfit({x_var}, {y_var}, {degree_var})\n"
        
        variable_map[id(self)] = f"coeffs_{self.id}"
        return code


class KMeansNode(Node):
    """K-means clustering: partition data into k clusters"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="K-means Clustering")
        self.add_input("data", [ArrayType()])
        self.add_input("k", [IntType()])
        self.add_input("max_iter", [IntType()])
        self.add_output("labels", [ArrayType()])
        self.add_output("centroids", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, data, k, max_iter = self.get_inputs_safely(0, 1, 2, defaults=[None, 3, 100])
        if error:
            self.values["labels"] = error
            self.values["centroids"] = error
            return
        
        try:
            if not isinstance(data, (list, tuple)):
                raise ValueError("Data must be an array")
            
            if len(data) == 0:
                raise ValueError("Data cannot be empty")
            
            k = int(k)
            max_iter = int(max_iter)
            
            if k < 1 or k > len(data):
                raise ValueError(f"k must be between 1 and {len(data)}")
            
            if max_iter < 1:
                raise ValueError("max_iter must be at least 1")
            
            # Handle 1D vs multi-dimensional data
            if all(isinstance(p, (int, float)) for p in data):
                # 1D data: wrap in tuples
                points = [[float(p)] for p in data]
            else:
                # Multi-dimensional: expect lists/tuples
                points = [[float(v) for v in p] if isinstance(p, (list, tuple)) else [float(p)] for p in data]
            
            # Initialize centroids randomly
            import random
            centroids = [points[random.randint(0, len(points) - 1)][:] for _ in range(k)]
            
            labels = [0] * len(points)
            
            for iteration in range(max_iter):
                # Assign points to nearest centroid
                new_labels = []
                for point in points:
                    min_dist = float('inf')
                    best_cluster = 0
                    for c_idx, centroid in enumerate(centroids):
                        dist = sum((p - c)**2 for p, c in zip(point, centroid))**0.5
                        if dist < min_dist:
                            min_dist = dist
                            best_cluster = c_idx
                    new_labels.append(best_cluster)
                
                # Update centroids
                new_centroids = []
                for c_idx in range(k):
                    cluster_points = [points[i] for i in range(len(points)) if new_labels[i] == c_idx]
                    if cluster_points:
                        new_centroid = [sum(p[d] for p in cluster_points) / len(cluster_points) for d in range(len(points[0]))]
                        new_centroids.append(new_centroid)
                    else:
                        new_centroids.append(centroids[c_idx][:])
                
                # Check for convergence
                if self._centroids_converged(centroids, new_centroids):
                    centroids = new_centroids
                    labels = new_labels
                    break
                
                centroids = new_centroids
                labels = new_labels
            
            # Convert centroids back to appropriate format
            final_centroids = [c[0] if len(c) == 1 else c for c in centroids]
            
            self.set_output_safely("labels", labels, ArrayType())
            self.set_output_safely("centroids", final_centroids, ArrayType())
        except Exception as e:
            err = create_error_value(f"Error: {str(e)}")
            self.values["labels"] = err
            self.values["centroids"] = err

    def _centroids_converged(self, old_centroids, new_centroids, epsilon=1e-6):
        """Check if centroids have converged"""
        for old, new in zip(old_centroids, new_centroids):
            dist = sum((o - n)**2 for o, n in zip(old, new))**0.5
            if dist > epsilon:
                return False
        return True

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data") if self.input_sockets[0].get('connection') else "data"
        k_var = variable_map.get(self.input_sockets[1].get('connection'), "3") if self.input_sockets[1].get('connection') else "3"
        
        code = f"{indent}# K-means clustering using sklearn\n"
        code += f"{indent}from sklearn.cluster import KMeans\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}kmeans = KMeans(n_clusters={k_var})\n"
        code += f"{indent}labels = kmeans.fit_predict(np.array({data_var}).reshape(-1, 1))\n"
        code += f"{indent}centroids = kmeans.cluster_centers_.flatten().tolist()\n"
        
        variable_map[id(self)] = f"labels_{self.id}"
        return code


class PCANode(Node):
    """Principal Component Analysis for dimensionality reduction"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="PCA")
        self.add_input("data", [ArrayType()])
        self.add_input("n_components", [IntType()])
        self.add_output("transformed", [ArrayType()])
        self.add_output("explained_variance", [ArrayType()])
        self.add_output("components", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, data, n_components = self.get_inputs_safely(0, 1, defaults=[None, 2])
        if error:
            self.values["transformed"] = error
            self.values["explained_variance"] = error
            self.values["components"] = error
            return
        
        try:
            if not isinstance(data, (list, tuple)):
                raise ValueError("Data must be an array")
            
            if len(data) == 0:
                raise ValueError("Data cannot be empty")
            
            n_components = int(n_components)
            
            # Normalize data: convert to 2D matrix
            matrix = []
            if all(isinstance(row, (list, tuple)) for row in data):
                matrix = [[float(v) for v in row] for row in data]
            else:
                matrix = [[float(v)] for v in data]
            
            n_samples = len(matrix)
            n_features = len(matrix[0])
            
            if n_components < 1 or n_components > n_features:
                raise ValueError(f"n_components must be between 1 and {n_features}")
            
            # Center the data
            means = [sum(matrix[i][j] for i in range(n_samples)) / n_samples for j in range(n_features)]
            centered = [[matrix[i][j] - means[j] for j in range(n_features)] for i in range(n_samples)]
            
            # Compute covariance matrix
            cov_matrix = []
            for i in range(n_features):
                row = []
                for j in range(n_features):
                    cov = sum(centered[k][i] * centered[k][j] for k in range(n_samples)) / (n_samples - 1) if n_samples > 1 else 0
                    row.append(cov)
                cov_matrix.append(row)
            
            # Power iteration method for eigenvalues/eigenvectors (for largest components)
            components = []
            explained_variance = []
            
            for comp_idx in range(n_components):
                # Deflate: remove previous components
                current_cov = [row[:] for row in cov_matrix]
                for prev_vec, prev_var in zip(components, explained_variance):
                    for i in range(n_features):
                        for j in range(n_features):
                            current_cov[i][j] -= prev_var * prev_vec[i] * prev_vec[j]
                
                # Power iteration for dominant eigenvector
                v = [1.0] * n_features
                for _ in range(10):  # iterations
                    v_new = [sum(current_cov[i][j] * v[j] for j in range(n_features)) for i in range(n_features)]
                    norm = sum(x**2 for x in v_new)**0.5
                    if norm > 1e-10:
                        v = [x / norm for x in v_new]
                    else:
                        break
                
                # Compute variance explained
                variance = sum(current_cov[i][j] * v[i] * v[j] for i in range(n_features) for j in range(n_features))
                variance = max(variance, 0)
                
                components.append(v)
                explained_variance.append(variance)
            
            # Transform data
            transformed = []
            for row in centered:
                proj = [sum(row[j] * components[i][j] for j in range(n_features)) for i in range(len(components))]
                transformed.append(proj)
            
            self.set_output_safely("transformed", transformed, ArrayType())
            self.set_output_safely("explained_variance", explained_variance, ArrayType())
            self.set_output_safely("components", components, ArrayType())
        except Exception as e:
            err = create_error_value(f"Error: {str(e)}")
            self.values["transformed"] = err
            self.values["explained_variance"] = err
            self.values["components"] = err

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data") if self.input_sockets[0].get('connection') else "data"
        n_comp_var = variable_map.get(self.input_sockets[1].get('connection'), "2") if self.input_sockets[1].get('connection') else "2"
        
        code = f"{indent}# PCA using sklearn\n"
        code += f"{indent}from sklearn.decomposition import PCA\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}pca = PCA(n_components={n_comp_var})\n"
        code += f"{indent}transformed = pca.fit_transform(np.array({data_var}))\n"
        code += f"{indent}explained_variance = pca.explained_variance_ratio_.tolist()\n"
        
        variable_map[id(self)] = f"transformed_{self.id}"
        return code


class FFTNode(Node):
    """Fast Fourier Transform for signal processing"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="FFT")
        self.add_input("signal", [ArrayType()])
        self.add_output("magnitudes", [ArrayType()])
        self.add_output("frequencies", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, signal = self.get_inputs_safely(0)
        if error:
            self.values["magnitudes"] = error
            self.values["frequencies"] = error
            return
        
        try:
            if not isinstance(signal, (list, tuple)):
                raise ValueError("Signal must be an array")
            
            if len(signal) == 0:
                raise ValueError("Signal cannot be empty")
            
            # Convert to numeric
            sig = [float(v) for v in signal]
            n = len(sig)
            
            # Simple DFT (for small signals; real FFT would be better)
            # Cooley-Tukey FFT algorithm
            if n <= 1:
                self.set_output_safely("magnitudes", [abs(v) for v in sig], ArrayType())
                self.set_output_safely("frequencies", list(range(n)), ArrayType())
                return
            
            # Use recursive FFT
            fft_result = self._fft(sig)
            
            # Calculate magnitudes and frequencies
            magnitudes = [abs(complex(f[0], f[1])) for f in fft_result]
            frequencies = list(range(len(magnitudes)))
            
            self.set_output_safely("magnitudes", magnitudes, ArrayType())
            self.set_output_safely("frequencies", frequencies, ArrayType())
        except Exception as e:
            err = create_error_value(f"Error: {str(e)}")
            self.values["magnitudes"] = err
            self.values["frequencies"] = err

    def _fft(self, x):
        """Recursive Cooley-Tukey FFT"""
        n = len(x)
        if n <= 1:
            return [[v, 0] for v in x]
        
        # Divide
        even = self._fft([x[i] for i in range(0, n, 2)])
        odd = self._fft([x[i] for i in range(1, n, 2)])
        
        # Conquer
        T = []
        for k in range(n // 2):
            w = -2j * 3.14159265359 * k / n
            t_real = math.cos(-2 * 3.14159265359 * k / n)
            t_imag = math.sin(-2 * 3.14159265359 * k / n)
            
            # odd[k] * (cos + j*sin)
            odd_real = odd[k][0] * t_real - odd[k][1] * t_imag
            odd_imag = odd[k][0] * t_imag + odd[k][1] * t_real
            
            T.append([odd_real, odd_imag])
        
        # Combine
        result = []
        for k in range(n // 2):
            result.append([even[k][0] + T[k][0], even[k][1] + T[k][1]])
        for k in range(n // 2):
            result.append([even[k][0] - T[k][0], even[k][1] - T[k][1]])
        
        return result

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        signal_var = variable_map.get(self.input_sockets[0].get('connection'), "signal") if self.input_sockets[0].get('connection') else "signal"
        
        code = f"{indent}# FFT using numpy\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}fft_result = np.fft.fft({signal_var})\n"
        code += f"{indent}magnitudes = np.abs(fft_result).tolist()\n"
        code += f"{indent}frequencies = list(range(len(magnitudes)))\n"
        
        variable_map[id(self)] = f"magnitudes_{self.id}"
        return code


class LinearInterpolationNode(Node):
    """Linear interpolation: estimate value between known points"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="Linear Interpolation")
        self.add_input("x_points", [ArrayType()])
        self.add_input("y_points", [ArrayType()])
        self.add_input("x_eval", [IntType(), FloatType()])
        self.add_output("y_eval", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_points, y_points, x_eval = self.get_inputs_safely(0, 1, 2)
        if error:
            self.values["y_eval"] = error
            return
        
        try:
            if not isinstance(x_points, (list, tuple)) or not isinstance(y_points, (list, tuple)):
                raise ValueError("Points must be arrays")
            
            if len(x_points) != len(y_points):
                raise ValueError("X and Y points must have same length")
            
            if len(x_points) < 2:
                raise ValueError("Need at least 2 points for interpolation")
            
            x_pts = [float(v) for v in x_points]
            y_pts = [float(v) for v in y_points]
            x = float(x_eval)
            
            # Find surrounding points
            if x <= x_pts[0]:
                y = y_pts[0]
            elif x >= x_pts[-1]:
                y = y_pts[-1]
            else:
                # Find indices of bounding points
                for i in range(len(x_pts) - 1):
                    if x_pts[i] <= x <= x_pts[i + 1]:
                        x0, x1 = x_pts[i], x_pts[i + 1]
                        y0, y1 = y_pts[i], y_pts[i + 1]
                        
                        # Linear interpolation formula
                        y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                        break
            
            self.set_output_safely("y_eval", y, FloatType())
        except Exception as e:
            self.values["y_eval"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_pts_var = variable_map.get(self.input_sockets[0].get('connection'), "x_points") if self.input_sockets[0].get('connection') else "x_points"
        y_pts_var = variable_map.get(self.input_sockets[1].get('connection'), "y_points") if self.input_sockets[1].get('connection') else "y_points"
        x_eval_var = variable_map.get(self.input_sockets[2].get('connection'), "0") if self.input_sockets[2].get('connection') else "0"
        
        code = f"{indent}# Linear interpolation\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}y_eval = float(np.interp({x_eval_var}, {x_pts_var}, {y_pts_var}))\n"
        
        variable_map[id(self)] = f"y_eval_{self.id}"
        return code


class SplineInterpolationNode(Node):
    """Cubic spline interpolation: smooth curve fitting"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="Spline Interpolation")
        self.add_input("x_points", [ArrayType()])
        self.add_input("y_points", [ArrayType()])
        self.add_input("x_eval", [IntType(), FloatType()])
        self.add_output("y_eval", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_points, y_points, x_eval = self.get_inputs_safely(0, 1, 2)
        if error:
            self.values["y_eval"] = error
            return
        
        try:
            if not isinstance(x_points, (list, tuple)) or not isinstance(y_points, (list, tuple)):
                raise ValueError("Points must be arrays")
            
            if len(x_points) != len(y_points):
                raise ValueError("X and Y points must have same length")
            
            if len(x_points) < 2:
                raise ValueError("Need at least 2 points")
            
            x_pts = [float(v) for v in x_points]
            y_pts = [float(v) for v in y_points]
            x = float(x_eval)
            
            # For simplicity, use cubic interpolation between surrounding points
            if x <= x_pts[0]:
                y = y_pts[0]
            elif x >= x_pts[-1]:
                y = y_pts[-1]
            else:
                # Find bounding points
                for i in range(len(x_pts) - 1):
                    if x_pts[i] <= x <= x_pts[i + 1]:
                        x0, x1 = x_pts[i], x_pts[i + 1]
                        y0, y1 = y_pts[i], y_pts[i + 1]
                        
                        # Get slopes (approximate)
                        if i > 0:
                            m0 = (y_pts[i] - y_pts[i - 1]) / (x_pts[i] - x_pts[i - 1])
                        else:
                            m0 = (y1 - y0) / (x1 - x0)
                        
                        if i < len(x_pts) - 2:
                            m1 = (y_pts[i + 2] - y_pts[i + 1]) / (x_pts[i + 2] - x_pts[i + 1])
                        else:
                            m1 = (y1 - y0) / (x1 - x0)
                        
                        # Cubic Hermite interpolation
                        h = x1 - x0
                        t = (x - x0) / h
                        t2 = t * t
                        t3 = t2 * t
                        
                        h00 = 2 * t3 - 3 * t2 + 1
                        h10 = t3 - 2 * t2 + t
                        h01 = -2 * t3 + 3 * t2
                        h11 = t3 - t2
                        
                        y = h00 * y0 + h10 * h * m0 + h01 * y1 + h11 * h * m1
                        break
            
            self.set_output_safely("y_eval", y, FloatType())
        except Exception as e:
            self.values["y_eval"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_pts_var = variable_map.get(self.input_sockets[0].get('connection'), "x_points") if self.input_sockets[0].get('connection') else "x_points"
        y_pts_var = variable_map.get(self.input_sockets[1].get('connection'), "y_points") if self.input_sockets[1].get('connection') else "y_points"
        x_eval_var = variable_map.get(self.input_sockets[2].get('connection'), "0") if self.input_sockets[2].get('connection') else "0"
        
        code = f"{indent}# Cubic spline interpolation\n"
        code += f"{indent}from scipy.interpolate import interp1d\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}f = interp1d({x_pts_var}, {y_pts_var}, kind='cubic')\n"
        code += f"{indent}y_eval = float(f({x_eval_var}))\n"
        
        variable_map[id(self)] = f"y_eval_{self.id}"
        return code


class NearestNeighborInterpolationNode(Node):
    """Nearest neighbor interpolation: simplest form"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, title="Nearest Neighbor Interp")
        self.add_input("x_points", [ArrayType()])
        self.add_input("y_points", [ArrayType()])
        self.add_input("x_eval", [IntType(), FloatType()])
        self.add_output("y_eval", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_points, y_points, x_eval = self.get_inputs_safely(0, 1, 2)
        if error:
            self.values["y_eval"] = error
            return
        
        try:
            if not isinstance(x_points, (list, tuple)) or not isinstance(y_points, (list, tuple)):
                raise ValueError("Points must be arrays")
            
            if len(x_points) != len(y_points):
                raise ValueError("X and Y points must have same length")
            
            if len(x_points) < 1:
                raise ValueError("Need at least 1 point")
            
            x_pts = [float(v) for v in x_points]
            y_pts = [float(v) for v in y_points]
            x = float(x_eval)
            
            # Find nearest point
            min_dist = float('inf')
            nearest_y = y_pts[0]
            
            for i, xi in enumerate(x_pts):
                dist = abs(x - xi)
                if dist < min_dist:
                    min_dist = dist
                    nearest_y = y_pts[i]
            
            self.set_output_safely("y_eval", nearest_y, FloatType())
        except Exception as e:
            self.values["y_eval"] = create_error_value(f"Error: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_pts_var = variable_map.get(self.input_sockets[0].get('connection'), "x_points") if self.input_sockets[0].get('connection') else "x_points"
        y_pts_var = variable_map.get(self.input_sockets[1].get('connection'), "y_points") if self.input_sockets[1].get('connection') else "y_points"
        x_eval_var = variable_map.get(self.input_sockets[2].get('connection'), "0") if self.input_sockets[2].get('connection') else "0"
        
        code = f"{indent}# Nearest neighbor interpolation\n"
        code += f"{indent}import numpy as np\n"
        code += f"{indent}idx = np.argmin(np.abs(np.array({x_pts_var}) - {x_eval_var}))\n"
        code += f"{indent}y_eval = float({y_pts_var}[idx])\n"
        
        variable_map[id(self)] = f"y_eval_{self.id}"
        return code
