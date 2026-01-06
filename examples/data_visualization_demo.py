"""
Example usage of Data Visualization nodes in ViPr.

This script demonstrates how to create and use data visualization nodes
in the ViPr graph editor.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nodes.data_visualization_nodes import (
    HeatmapRendererNode, LineChartNode, BarChartNode, ScatterPlotNode,
    HistogramNode, SparklinesNode
)
from type_system import TypedValue, ArrayType, MatrixType, IntType, StringType


def example_sparklines():
    """Example: Create a sparkline from numeric data."""
    print("Example 1: Sparklines")
    print("-" * 40)
    
    node = SparklinesNode(100, 100)
    
    # Mock input data
    class MockDataNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, ArrayType())}
    
    data_source = MockDataNode([1, 2, 3, 2, 5, 4, 3, 4, 5])
    node.input_sockets[0]['connection'] = {
        'source_node': data_source,
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    sparkline = node.values["sparkline"].value
    print(f"Data: [1, 2, 3, 2, 5, 4, 3, 4, 5]")
    print(f"Sparkline: {sparkline}")
    print()


def example_histogram():
    """Example: Create a histogram from data."""
    print("Example 2: Histogram")
    print("-" * 40)
    
    node = HistogramNode(200, 100)
    
    class MockArrayNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, ArrayType())}
    
    class MockIntNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, IntType())}
    
    # Create a distribution of values
    data = [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 5]
    data_source = MockArrayNode(data)
    bins_source = MockIntNode(5)
    
    node.input_sockets[0]['connection'] = {
        'source_node': data_source,
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': bins_source,
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    
    bin_counts = node.values["bin_counts"].value
    print(f"Data: {data}")
    print(f"Bin counts: {bin_counts}")
    print(f"Total samples: {sum(bin_counts)}")
    print()


def example_chart_basic():
    """Example: Create different chart types."""
    print("Example 3: Chart Types")
    print("-" * 40)
    
    # Sample data
    sales_data = [100, 150, 120, 180, 210, 195, 230]
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, ArrayType())}
    
    # Line Chart
    line_node = LineChartNode(100, 200)
    line_source = MockNode(sales_data)
    line_node.input_sockets[0]['connection'] = {
        'source_node': line_source,
        'source_socket': {'name': 'value'}
    }
    line_node.compute()
    print(f"✓ Line Chart created: {type(line_node.values['image'].value).__name__}")
    
    # Bar Chart
    bar_node = BarChartNode(300, 200)
    bar_source = MockNode(sales_data)
    bar_node.input_sockets[0]['connection'] = {
        'source_node': bar_source,
        'source_socket': {'name': 'value'}
    }
    bar_node.compute()
    print(f"✓ Bar Chart created: {type(bar_node.values['image'].value).__name__}")
    print()


def example_scatter_plot():
    """Example: Create a scatter plot."""
    print("Example 4: Scatter Plot")
    print("-" * 40)
    
    x_data = [1, 2, 3, 4, 5, 6, 7, 8]
    y_data = [2, 4, 1, 5, 3, 6, 2, 4]
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, ArrayType())}
    
    node = ScatterPlotNode(100, 300)
    
    x_source = MockNode(x_data)
    y_source = MockNode(y_data)
    
    node.input_sockets[0]['connection'] = {
        'source_node': x_source,
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': y_source,
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    print(f"X data: {x_data}")
    print(f"Y data: {y_data}")
    print(f"✓ Scatter plot created: {type(node.values['image'].value).__name__}")
    print()


def example_heatmap():
    """Example: Create a heatmap from 2D data."""
    print("Example 5: Heatmap Renderer")
    print("-" * 40)
    
    # Sample 2D data (small matrix)
    matrix_data = [
        [1, 2, 3, 4, 5],
        [2, 3, 4, 5, 6],
        [3, 4, 5, 6, 7],
        [4, 5, 6, 7, 8],
        [5, 6, 7, 8, 9]
    ]
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": TypedValue(val, MatrixType())}
    
    node = HeatmapRendererNode(100, 400)
    
    data_source = MockNode(matrix_data)
    node.input_sockets[0]['connection'] = {
        'source_node': data_source,
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    print(f"Matrix shape: {len(matrix_data)} x {len(matrix_data[0])}")
    print(f"✓ Heatmap created: {type(node.values['image'].value).__name__}")
    print()


def main():
    """Run all examples."""
    print("=" * 40)
    print("Data Visualization Nodes Examples")
    print("=" * 40)
    print()
    
    try:
        example_sparklines()
        example_histogram()
        example_chart_basic()
        example_scatter_plot()
        example_heatmap()
        
        print("=" * 40)
        print("✓ All examples completed successfully!")
        print("=" * 40)
        
    except Exception as e:
        print(f"Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
