"""Tests for data visualization nodes."""

import pytest
from nodes.data_visualization_nodes import (
    HeatmapRendererNode, LineChartNode, BarChartNode, ScatterPlotNode,
    HistogramNode, SparklinesNode
)
from type_system import ArrayType, MatrixType, IntType, FloatType, StringType, ImageType


class TestSparklinesNode:
    """Test sparklines node."""
    
    def test_sparklines_basic(self):
        """Test basic sparkline generation."""
        node = SparklinesNode(0, 0)
        
        # Set input
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        mock_source = MockNode([1, 2, 3, 4, 5])
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["sparkline"].value
        assert isinstance(result, str)
        assert len(result) == 5
        assert all(c in "▁▂▃▄▅▆▇█" for c in result)
    
    def test_sparklines_constant_values(self):
        """Test sparkline with constant values."""
        node = SparklinesNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        mock_source = MockNode([5, 5, 5, 5, 5])
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["sparkline"].value
        assert all(c == "▄" for c in result)
    
    def test_sparklines_empty(self):
        """Test sparkline with empty array."""
        node = SparklinesNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        mock_source = MockNode([])
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["sparkline"].value
        assert result == "▁"


class TestHistogramNode:
    """Test histogram node."""
    
    def test_histogram_basic(self):
        """Test basic histogram generation."""
        node = HistogramNode(0, 0)
        
        class MockNodeArray:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        class MockNodeInt:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, IntType())}
        
        # Create connections for inputs
        data_source = MockNodeArray([1, 1, 2, 2, 2, 3, 4, 5, 5])
        bins_source = MockNodeInt(5)
        
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        # Set bins manually
        node.input_sockets[1]['connection'] = {
            'source_node': bins_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Check bin counts and edges are set
        assert 'bin_counts' in node.values
        assert 'bin_edges' in node.values
        
        bin_counts = node.values["bin_counts"].value
        assert isinstance(bin_counts, list)
        assert len(bin_counts) == 5
        assert sum(bin_counts) == 9  # Total count should match input length
    
    def test_histogram_image_output(self):
        """Test histogram image generation."""
        pytest.importorskip("PIL")
        
        node = HistogramNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        data_source = MockNode([1, 2, 3, 4, 5])
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Check that image is generated
        assert 'image' in node.values
        image = node.values["image"].value
        # Should be a PIL Image or error dict
        assert image is not None


class TestLineChartNode:
    """Test line chart node."""
    
    def test_line_chart_basic(self):
        """Test basic line chart generation."""
        pytest.importorskip("PIL")
        
        node = LineChartNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        data_source = MockNode([1, 2, 3, 4, 5])
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert 'image' in node.values
        image = node.values["image"].value
        assert image is not None
    
    def test_line_chart_empty_data(self):
        """Test line chart with empty data."""
        pytest.importorskip("PIL")
        
        node = LineChartNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        data_source = MockNode([])
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Should produce an error
        image_val = node.values["image"]
        assert image_val.is_error()


class TestBarChartNode:
    """Test bar chart node."""
    
    def test_bar_chart_basic(self):
        """Test basic bar chart generation."""
        pytest.importorskip("PIL")
        
        node = BarChartNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        data_source = MockNode([10, 20, 15, 25, 30])
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert 'image' in node.values
        image = node.values["image"].value
        assert image is not None


class TestScatterPlotNode:
    """Test scatter plot node."""
    
    def test_scatter_plot_basic(self):
        """Test basic scatter plot generation."""
        pytest.importorskip("PIL")
        
        node = ScatterPlotNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        x_source = MockNode([1, 2, 3, 4, 5])
        y_source = MockNode([2, 4, 1, 5, 3])
        
        node.input_sockets[0]['connection'] = {
            'source_node': x_source,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': y_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert 'image' in node.values
        image = node.values["image"].value
        assert image is not None
    
    def test_scatter_plot_mismatched_lengths(self):
        """Test scatter plot with mismatched x,y lengths."""
        pytest.importorskip("PIL")
        
        node = ScatterPlotNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        x_source = MockNode([1, 2, 3])
        y_source = MockNode([2, 4])
        
        node.input_sockets[0]['connection'] = {
            'source_node': x_source,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': y_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Should produce an error
        image_val = node.values["image"]
        assert image_val.is_error()


class TestHeatmapRendererNode:
    """Test heatmap renderer node."""
    
    def test_heatmap_basic(self):
        """Test basic heatmap generation."""
        pytest.importorskip("PIL")
        
        node = HeatmapRendererNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, MatrixType())}
        
        matrix_data = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        data_source = MockNode(matrix_data)
        
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert 'image' in node.values
        image = node.values["image"].value
        assert image is not None
    
    def test_heatmap_single_row(self):
        """Test heatmap with single row (1D array)."""
        pytest.importorskip("PIL")
        
        node = HeatmapRendererNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, ArrayType())}
        
        data_source = MockNode([1, 2, 3, 4, 5])
        
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert 'image' in node.values
        image = node.values["image"].value
        assert image is not None
    
    def test_heatmap_empty(self):
        """Test heatmap with empty matrix."""
        pytest.importorskip("PIL")
        
        node = HeatmapRendererNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                from type_system import TypedValue
                self.values = {"value": TypedValue(val, MatrixType())}
        
        data_source = MockNode([])
        
        node.input_sockets[0]['connection'] = {
            'source_node': data_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Should produce an error
        image_val = node.values["image"]
        assert image_val.is_error()


class TestCodeGeneration:
    """Test code generation for visualization nodes."""
    
    def test_sparklines_codegen(self):
        """Test sparklines code generation."""
        node = SparklinesNode(0, 0)
        code = node.generate_code(indent_level=0, variable_map={})
        assert isinstance(code, str)
        assert "sparkline" in code.lower()
    
    def test_histogram_codegen(self):
        """Test histogram code generation."""
        node = HistogramNode(0, 0)
        code = node.generate_code(indent_level=0, variable_map={})
        assert isinstance(code, str)
        assert "histogram" in code.lower()
    
    def test_chart_codegen(self):
        """Test chart code generation."""
        line_node = LineChartNode(0, 0)
        code = line_node.generate_code(indent_level=0, variable_map={})
        assert isinstance(code, str)
        assert "chart" in code.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
