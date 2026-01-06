"""
Tests for Statistical Nodes (Category 1)

Tests statistical and data analysis nodes including:
- Median, Mode
- Standard Deviation, Variance
- Percentile, Quantile
- Moving Average
- Z-Score
- Correlation
- Histogram
"""
import pytest
import math
from nodes.statistical_nodes import (
    MedianNode, ModeNode, StandardDeviationNode, VarianceNode,
    PercentileNode, QuantileNode, MovingAverageNode, ZScoreNode,
    CorrelationNode, HistogramNode
)
from type_system import IntType, FloatType, ArrayType, TypedValue, create_error_value


def setup_input_node(target_node, input_index, value, value_type):
    """Helper to set up an input connection from a source node"""
    from nodes.input_nodes import IntegerNode, ArrayNode
    
    # Create a source node that outputs the value
    if isinstance(value, (list, tuple)):
        source_node = ArrayNode(0, 0, value=list(value))
        output_key = 'out'
    else:
        source_node = IntegerNode(0, 0, value=value)
        output_key = 'out'
    
    source_node.values[output_key] = TypedValue(value, value_type)
    
    # Create connection
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0],
        'target_node': target_node,
        'target_socket': target_node.input_sockets[input_index]
    }
    
    # Link the connection
    target_node.input_sockets[input_index]['connection'] = connection
    source_node.output_sockets[0]['connection'] = connection
    
    return source_node


class TestMedianNode:
    """Test Median Node"""
    
    def test_median_integer_array(self):
        """Test median of integer array"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        node.compute()
        
        assert node.values["median"].value == 3
        assert isinstance(node.values["median"].type, IntType)
    
    def test_median_float_array(self):
        """Test median of float array"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [1.5, 2.5, 3.5], ArrayType())
        node.compute()

        assert node.values["median"].value == 2.5
        assert isinstance(node.values["median"].type, FloatType)

    def test_median_even_length_array(self):
        """Test median of even-length array"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4], ArrayType())
        node.compute()

        assert node.values["median"].value == 2.5
        assert isinstance(node.values["median"].type, FloatType)

    def test_median_single_element(self):
        """Test median of single element"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [42], ArrayType())
        node.compute()

        assert node.values["median"].value == 42
        assert isinstance(node.values["median"].type, IntType)

    def test_median_empty_array(self):
        """Test median of empty array"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [], ArrayType())
        node.compute()

        assert node.values["median"].is_error()

    def test_median_invalid_input(self):
        """Test median with None input"""
        node = MedianNode(0, 0)
        node.compute()

        assert node.values["median"].is_error()


class TestModeNode:
    """Test Mode Node"""
    
    def test_mode_integer_array(self):
        """Test mode of integer array"""
        node = ModeNode(0, 0)
        setup_input_node(node, 0, [1, 2, 2, 3, 3, 3], ArrayType())
        node.compute()

        assert node.values["mode"].value == 3
        assert isinstance(node.values["mode"].type, IntType)

    def test_mode_float_array(self):
        """Test mode of float array"""
        node = ModeNode(0, 0)
        setup_input_node(node, 0, [1.5, 2.5, 2.5], ArrayType())
        node.compute()

        assert node.values["mode"].value == 2.5
        assert isinstance(node.values["mode"].type, FloatType)

    def test_mode_no_unique_mode(self):
        """Test mode when no unique mode (Python 3.8+ returns first)"""
        node = ModeNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        node.compute()

        # In Python 3.8+, mode() picks the first value if no unique mode
        # Just verify it doesn't error and returns a value
        assert not node.values["mode"].is_error()
        assert node.values["mode"].value in [1, 2, 3]

    def test_mode_empty_array(self):
        """Test mode of empty array"""
        node = ModeNode(0, 0)
        setup_input_node(node, 0, [], ArrayType())
        node.compute()

        assert node.values["mode"].is_error()


class TestStandardDeviationNode:
    """Test Standard Deviation Node"""
    
    def test_stdev_population(self):
        """Test population standard deviation"""
        node = StandardDeviationNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 0, IntType())  # 0 for population
        node.compute()

        assert not node.values["stddev"].is_error()
        assert isinstance(node.values["stddev"].type, FloatType)
        # Population stdev of [1,2,3,4,5] is sqrt(2.0) ≈ 1.414
        assert abs(node.values["stddev"].value - math.sqrt(2.0)) < 0.01

    def test_stdev_sample(self):
        """Test sample standard deviation"""
        node = StandardDeviationNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 1, IntType())  # 1 for sample
        node.compute()

        assert not node.values["stddev"].is_error()
        assert isinstance(node.values["stddev"].type, FloatType)
        # Sample stdev of [1,2,3,4,5] is sqrt(2.5) ≈ 1.581
        assert abs(node.values["stddev"].value - math.sqrt(2.5)) < 0.01

    def test_stdev_single_element(self):
        """Test std dev with insufficient data"""
        node = StandardDeviationNode(0, 0)
        setup_input_node(node, 0, [1], ArrayType())
        setup_input_node(node, 1, 0, IntType())
        node.compute()

        assert node.values["stddev"].is_error()


class TestVarianceNode:
    """Test Variance Node"""
    
    def test_variance_population(self):
        """Test population variance"""
        node = VarianceNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 0, IntType())  # 0 for population
        node.compute()

        assert not node.values["variance"].is_error()
        assert isinstance(node.values["variance"].type, FloatType)
        # Population variance of [1,2,3,4,5] is 2.0
        assert abs(node.values["variance"].value - 2.0) < 0.01

    def test_variance_sample(self):
        """Test sample variance"""
        node = VarianceNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 1, IntType())  # 1 for sample
        node.compute()

        assert not node.values["variance"].is_error()
        assert isinstance(node.values["variance"].type, FloatType)
        # Sample variance of [1,2,3,4,5] is 2.5
        assert abs(node.values["variance"].value - 2.5) < 0.01


class TestPercentileNode:
    """Test Percentile Node"""
    
    def test_percentile_25th(self):
        """Test 25th percentile"""
        node = PercentileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 25, IntType())
        node.compute()

        assert not node.values["result"].is_error()
        # 25th percentile should be between 1 and 2
        assert 1 <= node.values["result"].value <= 2

    def test_percentile_50th(self):
        """Test 50th percentile (median)"""
        node = PercentileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 50, IntType())
        node.compute()

        assert not node.values["result"].is_error()
        assert node.values["result"].value == 3  # median

    def test_percentile_100th(self):
        """Test 100th percentile (maximum)"""
        node = PercentileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 100, IntType())
        node.compute()

        assert not node.values["result"].is_error()
        assert node.values["result"].value == 5  # max

    def test_percentile_invalid_range(self):
        """Test percentile with invalid range"""
        node = PercentileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 150, IntType())  # > 100
        node.compute()

        assert node.values["result"].is_error()


class TestQuantileNode:
    """Test Quantile Node"""
    
    def test_quantile_basic(self):
        """Test quartile calculation"""
        node = QuantileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ArrayType())
        node.compute()

        assert not node.values["Q1"].is_error()
        assert not node.values["Q2"].is_error()
        assert not node.values["Q3"].is_error()
        
        # Q1 should be around 3, Q2 (median) 5.5, Q3 around 8
        assert 2 <= node.values["Q1"].value <= 4
        assert 5 <= node.values["Q2"].value <= 6
        assert 7 <= node.values["Q3"].value <= 9

    def test_quantile_output_types(self):
        """Test quantile output types are float"""
        node = QuantileNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        node.compute()

        assert isinstance(node.values["Q1"].type, (IntType, FloatType))
        assert isinstance(node.values["Q2"].type, (IntType, FloatType))
        assert isinstance(node.values["Q3"].type, (IntType, FloatType))


class TestMovingAverageNode:
    """Test Moving Average Node"""
    
    def test_moving_average_basic(self):
        """Test basic moving average"""
        node = MovingAverageNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, 2, IntType())
        node.compute()

        assert not node.values["result"].is_error()
        result = node.values["result"].value
        assert isinstance(result, (list, tuple))
        # Moving average with window 2 on 5 elements gives 4 results (len - window + 1)
        assert len(result) == 4
        # Moving average with window 2: [1.5, 2.5, 3.5, 4.5]
        assert result[0] == 1.5
        assert result[1] == 2.5
        assert result[2] == 3.5
        assert result[3] == 4.5

    def test_moving_average_window_1(self):
        """Test moving average with window size 1"""
        node = MovingAverageNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 1, IntType())
        node.compute()

        assert not node.values["result"].is_error()
        result = node.values["result"].value
        assert result == [1, 2, 3]  # No averaging, just the same values

    def test_moving_average_invalid_window(self):
        """Test moving average with invalid window"""
        node = MovingAverageNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 0, IntType())  # Invalid window
        node.compute()

        assert node.values["result"].is_error()


class TestZScoreNode:
    """Test Z-Score Node"""
    
    def test_zscore_basic(self):
        """Test basic Z-score calculation"""
        node = ZScoreNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        node.compute()

        assert not node.values["z_scores"].is_error()
        z_scores = node.values["z_scores"].value
        
        # Z-scores should sum to approximately 0
        assert abs(sum(z_scores)) < 0.01
        # Z-scores should have some positive and negative values
        assert any(z > 0 for z in z_scores)
        assert any(z < 0 for z in z_scores)

    def test_zscore_output_type(self):
        """Test Z-score output is a list"""
        node = ZScoreNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        node.compute()

        assert isinstance(node.values["z_scores"].type, ArrayType)

    def test_zscore_insufficient_data(self):
        """Test Z-score with insufficient data"""
        node = ZScoreNode(0, 0)
        setup_input_node(node, 0, [1], ArrayType())
        node.compute()

        assert node.values["z_scores"].is_error()


class TestCorrelationNode:
    """Test Correlation Node"""
    
    def test_correlation_perfect_positive(self):
        """Test perfect positive correlation"""
        node = CorrelationNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, [1, 2, 3, 4, 5], ArrayType())
        node.compute()

        assert not node.values["correlation"].is_error()
        assert abs(node.values["correlation"].value - 1.0) < 0.01

    def test_correlation_perfect_negative(self):
        """Test perfect negative correlation"""
        node = CorrelationNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3, 4, 5], ArrayType())
        setup_input_node(node, 1, [5, 4, 3, 2, 1], ArrayType())
        node.compute()

        assert not node.values["correlation"].is_error()
        assert abs(node.values["correlation"].value - (-1.0)) < 0.01

    def test_correlation_different_lengths(self):
        """Test correlation with different length arrays"""
        node = CorrelationNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, [1, 2, 3, 4, 5], ArrayType())
        node.compute()

        assert node.values["correlation"].is_error()


class TestHistogramNode:
    """Test Histogram Node"""
    
    def test_histogram_basic(self):
        """Test basic histogram"""
        node = HistogramNode(0, 0)
        setup_input_node(node, 0, [1, 1, 2, 2, 2, 3, 4, 5, 5], ArrayType())
        setup_input_node(node, 1, 5, IntType())
        node.compute()

        assert not node.values["histogram"].is_error()
        hist = node.values["histogram"].value
        assert isinstance(hist, (list, tuple))
        # Histogram should have 5 bins
        assert len(hist) == 5

    def test_histogram_single_bin(self):
        """Test histogram with single bin"""
        node = HistogramNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 1, IntType())
        node.compute()

        assert not node.values["histogram"].is_error()
        hist = node.values["histogram"].value
        assert len(hist) == 1
        assert hist[0] == 3  # All values in one bin

    def test_histogram_identical_values(self):
        """Test histogram with all identical values"""
        node = HistogramNode(0, 0)
        setup_input_node(node, 0, [5, 5, 5, 5], ArrayType())
        setup_input_node(node, 1, 3, IntType())
        node.compute()

        assert not node.values["histogram"].is_error()

    def test_histogram_empty_array(self):
        """Test histogram with empty array"""
        node = HistogramNode(0, 0)
        setup_input_node(node, 0, [], ArrayType())
        setup_input_node(node, 1, 5, IntType())
        node.compute()

        assert node.values["histogram"].is_error()

    def test_histogram_invalid_bins(self):
        """Test histogram with invalid bin count"""
        node = HistogramNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 0, IntType())  # Invalid
        node.compute()

        assert node.values["histogram"].is_error()


class TestStatisticalNodesIntegration:
    """Test integration of statistical nodes"""
    
    def test_chained_statistical_operations(self):
        """Test chaining multiple statistical operations"""
        # Create array
        data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

        # Calculate median
        median_node = MedianNode(0, 0)
        setup_input_node(median_node, 0, data, ArrayType())
        median_node.compute()
        median = median_node.values["median"].value
        assert median == 5.5

        # Calculate standard deviation
        stdev_node = StandardDeviationNode(0, 0)
        setup_input_node(stdev_node, 0, data, ArrayType())
        setup_input_node(stdev_node, 1, 0, IntType())  # population
        stdev_node.compute()
        stdev = stdev_node.values["stddev"].value
        assert stdev > 0

        # Verify both operations work on same data
        assert not median_node.values["median"].is_error()
        assert not stdev_node.values["stddev"].is_error()


class TestCodeGeneration:
    """Test code generation for statistical nodes"""
    
    def test_median_code_generation(self):
        """Test that median generates valid code"""
        node = MedianNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        
        code = node.generate_code(0, {})
        
        assert "import statistics" in code
        assert "statistics.median" in code

    def test_moving_average_code_generation(self):
        """Test that moving average generates valid code"""
        node = MovingAverageNode(0, 0)
        setup_input_node(node, 0, [1, 2, 3], ArrayType())
        setup_input_node(node, 1, 2, IntType())
        
        code = node.generate_code(0, {})
        
        assert code is not None
        assert isinstance(code, str)
        assert len(code) > 0
