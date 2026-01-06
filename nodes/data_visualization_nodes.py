"""Data visualization nodes for ViPr.

Includes heatmap rendering, chart generation (line, bar, scatter), histogram generation,
and sparkline creation.
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, ArrayType, MatrixType, ImageType,
    BoolType, create_error_value, ErrorType
)
import math

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class HeatmapRendererNode(Node):
    """Convert 2D numeric array (matrix) to heatmap image with colormap selection."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 150, 120, "Heatmap Renderer")
        self.add_input("matrix", [MatrixType(), ArrayType()])
        self.add_input("colormap", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
    
    def compute(self):
        if not PIL_AVAILABLE:
            error_msg = "PIL/Pillow not installed. Install with: pip install Pillow"
            self.set_output_safely("image", {"error": error_msg}, ErrorType())
            return
        
        error, matrix, colormap, width, height = self.get_inputs_safely(
            0, 1, 2, 3, 
            defaults=[[], "viridis", 400, 300]
        )
        if error:
            self.values["image"] = error
            return
        
        # Validate inputs
        if not matrix or (isinstance(matrix, list) and len(matrix) == 0):
            self.set_output_safely("image", {"error": "Empty matrix"}, ErrorType())
            return
        
        # Handle 1D array as single row
        if isinstance(matrix[0], (int, float)):
            matrix = [matrix]
        
        rows = len(matrix)
        cols = max(len(row) if isinstance(row, list) else 1 for row in matrix)
        
        if rows == 0 or cols == 0:
            self.set_output_safely("image", {"error": "Invalid matrix dimensions"}, ErrorType())
            return
        
        # Flatten and find min/max
        flat_values = []
        for row in matrix:
            if isinstance(row, list):
                flat_values.extend([v for v in row if isinstance(v, (int, float))])
            elif isinstance(row, (int, float)):
                flat_values.append(row)
        
        if not flat_values:
            self.set_output_safely("image", {"error": "No numeric values in matrix"}, ErrorType())
            return
        
        min_val = min(flat_values)
        max_val = max(flat_values)
        
        # Normalize values to 0-255 for colormapping
        if min_val == max_val:
            normalized = [[128 for _ in row] if isinstance(row, list) else 128 for row in matrix]
        else:
            normalized = []
            for row in matrix:
                if isinstance(row, list):
                    norm_row = [
                        int(255 * (v - min_val) / (max_val - min_val)) 
                        if isinstance(v, (int, float)) else 0
                        for v in row
                    ]
                else:
                    norm_row = [int(255 * (row - min_val) / (max_val - min_val))]
                normalized.append(norm_row)
        
        # Simple colormap (viridis approximation)
        def get_color(val, colormap_name="viridis"):
            """Convert normalized value (0-255) to RGB color."""
            val = max(0, min(255, val))
            
            if colormap_name == "viridis":
                # Viridis: dark purple -> green -> yellow
                if val < 64:
                    r = int(68 * (1 - val/64))
                    g = int(1 + 75 * (val/64))
                    b = int(84 + 113 * (1 - val/64))
                elif val < 128:
                    r = int(69 * (1 - (val-64)/64))
                    g = int(76 + 55 * ((val-64)/64))
                    b = int(197 - 113 * ((val-64)/64))
                elif val < 192:
                    r = int(72 + 98 * ((val-128)/64))
                    g = int(131 + 77 * ((val-128)/64))
                    b = int(84 - 84 * ((val-128)/64))
                else:
                    r = int(170 + 85 * ((val-192)/64))
                    g = int(208 + 47 * ((val-192)/64))
                    b = int(0)
                return (r, g, b)
            elif colormap_name == "grayscale":
                return (val, val, val)
            elif colormap_name == "hot":
                # Black -> red -> yellow -> white
                if val < 85:
                    return (val * 3, 0, 0)
                elif val < 170:
                    return (255, (val - 85) * 3, 0)
                else:
                    return (255, 255, (val - 170) * 3)
            else:
                # Default to grayscale
                return (val, val, val)
        
        # Create image
        img = Image.new('RGB', (width, height), color='white')
        pixels = img.load()
        
        cell_width = width / cols
        cell_height = height / rows
        
        for i, row in enumerate(normalized):
            for j, norm_val in enumerate(row):
                color = get_color(norm_val, colormap)
                x1, y1 = int(j * cell_width), int(i * cell_height)
                x2, y2 = int((j + 1) * cell_width), int((i + 1) * cell_height)
                for x in range(x1, x2):
                    for y in range(y1, y2):
                        if x < width and y < height:
                            pixels[x, y] = color
        
        self.set_output_safely("image", img, ImageType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        matrix_var = variable_map.get(self.input_sockets[0].get('connection'), "matrix")
        colormap_var = variable_map.get(self.input_sockets[1].get('connection'), '"viridis"')
        width_var = variable_map.get(self.input_sockets[2].get('connection'), "400")
        height_var = variable_map.get(self.input_sockets[3].get('connection'), "300")
        
        output_var = f"heatmap_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""{indent}# Create heatmap from matrix
{indent}from PIL import Image
{indent}def _create_heatmap({matrix_var}, {colormap_var}, {width_var}, {height_var}):
{indent}    # (Simplified code generation - full implementation in node)
{indent}    return Image.new('RGB', ({width_var}, {height_var}), 'white')
{indent}{output_var} = _create_heatmap({matrix_var}, {colormap_var}, {width_var}, {height_var})
"""
        return code


class LineChartNode(Node):
    """Create a line chart from numeric array data."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 140, 110, "Line Chart")
        self.add_input("data", [ArrayType()])
        self.add_input("title", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
    
    def compute(self):
        if not PIL_AVAILABLE:
            error_msg = "PIL/Pillow not installed. Install with: pip install Pillow"
            self.set_output_safely("image", {"error": error_msg}, ErrorType())
            return
        
        error, data, title, width, height = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[[], "Line Chart", 400, 300]
        )
        if error:
            self.values["image"] = error
            return
        
        if not data or len(data) == 0:
            self.set_output_safely("image", {"error": "Empty data array"}, ErrorType())
            return
        
        # Filter numeric values
        numeric_data = [v for v in data if isinstance(v, (int, float))]
        if not numeric_data:
            self.set_output_safely("image", {"error": "No numeric values in data"}, ErrorType())
            return
        
        # Create image
        padding = 40
        plot_width = width - 2 * padding
        plot_height = height - 2 * padding
        
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw axes
        draw.line([(padding, height - padding), (width - padding, height - padding)], fill='black', width=2)
        draw.line([(padding, padding), (padding, height - padding)], fill='black', width=2)
        
        # Draw title
        if hasattr(ImageFont, 'load_default'):
            font = ImageFont.load_default()
            draw.text((width // 2 - 30, 10), title, fill='black', font=font)
        else:
            draw.text((width // 2 - 30, 10), title, fill='black')
        
        # Calculate scale
        min_val = min(numeric_data)
        max_val = max(numeric_data)
        if min_val == max_val:
            max_val = min_val + 1
        
        data_range = max_val - min_val
        
        # Plot points and lines
        points = []
        for i, val in enumerate(numeric_data):
            x = padding + (i / (len(numeric_data) - 1)) * plot_width if len(numeric_data) > 1 else padding + plot_width // 2
            y = height - padding - ((val - min_val) / data_range) * plot_height
            points.append((x, y))
        
        # Draw lines between points
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill='blue', width=2)
        
        # Draw points
        point_radius = 3
        for x, y in points:
            draw.ellipse([x - point_radius, y - point_radius, x + point_radius, y + point_radius], 
                        fill='blue')
        
        self.set_output_safely("image", img, ImageType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data")
        title_var = variable_map.get(self.input_sockets[1].get('connection'), '"Line Chart"')
        width_var = variable_map.get(self.input_sockets[2].get('connection'), "400")
        height_var = variable_map.get(self.input_sockets[3].get('connection'), "300")
        
        output_var = f"line_chart_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""{indent}# Create line chart
{indent}from PIL import Image, ImageDraw
{indent}def _create_line_chart({data_var}, {title_var}, {width_var}, {height_var}):
{indent}    # (Simplified code generation - full implementation in node)
{indent}    return Image.new('RGB', ({width_var}, {height_var}), 'white')
{indent}{output_var} = _create_line_chart({data_var}, {title_var}, {width_var}, {height_var})
"""
        return code


class BarChartNode(Node):
    """Create a bar chart from numeric array data."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 140, 110, "Bar Chart")
        self.add_input("data", [ArrayType()])
        self.add_input("title", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
    
    def compute(self):
        if not PIL_AVAILABLE:
            error_msg = "PIL/Pillow not installed. Install with: pip install Pillow"
            self.set_output_safely("image", {"error": error_msg}, ErrorType())
            return
        
        error, data, title, width, height = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[[], "Bar Chart", 400, 300]
        )
        if error:
            self.values["image"] = error
            return
        
        if not data or len(data) == 0:
            self.set_output_safely("image", {"error": "Empty data array"}, ErrorType())
            return
        
        # Filter numeric values
        numeric_data = [v for v in data if isinstance(v, (int, float))]
        if not numeric_data:
            self.set_output_safely("image", {"error": "No numeric values in data"}, ErrorType())
            return
        
        # Create image
        padding = 40
        plot_width = width - 2 * padding
        plot_height = height - 2 * padding
        
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw axes
        draw.line([(padding, height - padding), (width - padding, height - padding)], fill='black', width=2)
        draw.line([(padding, padding), (padding, height - padding)], fill='black', width=2)
        
        # Draw title
        if hasattr(ImageFont, 'load_default'):
            font = ImageFont.load_default()
            draw.text((width // 2 - 30, 10), title, fill='black', font=font)
        else:
            draw.text((width // 2 - 30, 10), title, fill='black')
        
        # Calculate scale
        min_val = min(numeric_data)
        max_val = max(numeric_data)
        if min_val == max_val:
            max_val = min_val + 1
        
        data_range = max_val - min_val
        num_bars = len(numeric_data)
        bar_width = plot_width / num_bars if num_bars > 0 else 0
        
        # Draw bars
        for i, val in enumerate(numeric_data):
            x1 = padding + i * bar_width + bar_width * 0.1
            x2 = padding + (i + 1) * bar_width - bar_width * 0.1
            bar_height = ((val - min_val) / data_range) * plot_height
            y1 = height - padding - bar_height
            y2 = height - padding
            
            draw.rectangle([x1, y1, x2, y2], fill='steelblue', outline='black')
        
        self.set_output_safely("image", img, ImageType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data")
        title_var = variable_map.get(self.input_sockets[1].get('connection'), '"Bar Chart"')
        width_var = variable_map.get(self.input_sockets[2].get('connection'), "400")
        height_var = variable_map.get(self.input_sockets[3].get('connection'), "300")
        
        output_var = f"bar_chart_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""{indent}# Create bar chart
{indent}from PIL import Image, ImageDraw
{indent}def _create_bar_chart({data_var}, {title_var}, {width_var}, {height_var}):
{indent}    # (Simplified code generation - full implementation in node)
{indent}    return Image.new('RGB', ({width_var}, {height_var}), 'white')
{indent}{output_var} = _create_bar_chart({data_var}, {title_var}, {width_var}, {height_var})
"""
        return code


class ScatterPlotNode(Node):
    """Create a scatter plot from x,y coordinate pairs."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 150, 130, "Scatter Plot")
        self.add_input("x_data", [ArrayType()])
        self.add_input("y_data", [ArrayType()])
        self.add_input("title", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
    
    def compute(self):
        if not PIL_AVAILABLE:
            error_msg = "PIL/Pillow not installed. Install with: pip install Pillow"
            self.set_output_safely("image", {"error": error_msg}, ErrorType())
            return
        
        error, x_data, y_data, title, width, height = self.get_inputs_safely(
            0, 1, 2, 3, 4,
            defaults=[[], [], "Scatter Plot", 400, 300]
        )
        if error:
            self.values["image"] = error
            return
        
        # Filter numeric values
        x_numeric = [v for v in x_data if isinstance(v, (int, float))]
        y_numeric = [v for v in y_data if isinstance(v, (int, float))]
        
        if not x_numeric or not y_numeric or len(x_numeric) != len(y_numeric):
            self.set_output_safely("image", {"error": "Invalid x,y data"}, ErrorType())
            return
        
        # Create image
        padding = 40
        plot_width = width - 2 * padding
        plot_height = height - 2 * padding
        
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw axes
        draw.line([(padding, height - padding), (width - padding, height - padding)], fill='black', width=2)
        draw.line([(padding, padding), (padding, height - padding)], fill='black', width=2)
        
        # Draw title
        if hasattr(ImageFont, 'load_default'):
            font = ImageFont.load_default()
            draw.text((width // 2 - 30, 10), title, fill='black', font=font)
        else:
            draw.text((width // 2 - 30, 10), title, fill='black')
        
        # Calculate scales
        x_min, x_max = min(x_numeric), max(x_numeric)
        y_min, y_max = min(y_numeric), max(y_numeric)
        
        if x_min == x_max:
            x_max = x_min + 1
        if y_min == y_max:
            y_max = y_min + 1
        
        x_range = x_max - x_min
        y_range = y_max - y_min
        
        # Plot points
        point_radius = 4
        for x_val, y_val in zip(x_numeric, y_numeric):
            x = padding + ((x_val - x_min) / x_range) * plot_width
            y = height - padding - ((y_val - y_min) / y_range) * plot_height
            draw.ellipse([x - point_radius, y - point_radius, x + point_radius, y + point_radius],
                        fill='red')
        
        self.set_output_safely("image", img, ImageType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        x_var = variable_map.get(self.input_sockets[0].get('connection'), "x_data")
        y_var = variable_map.get(self.input_sockets[1].get('connection'), "y_data")
        title_var = variable_map.get(self.input_sockets[2].get('connection'), '"Scatter Plot"')
        width_var = variable_map.get(self.input_sockets[3].get('connection'), "400")
        height_var = variable_map.get(self.input_sockets[4].get('connection'), "300")
        
        output_var = f"scatter_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""{indent}# Create scatter plot
{indent}from PIL import Image, ImageDraw
{indent}def _create_scatter({x_var}, {y_var}, {title_var}, {width_var}, {height_var}):
{indent}    # (Simplified code generation - full implementation in node)
{indent}    return Image.new('RGB', ({width_var}, {height_var}), 'white')
{indent}{output_var} = _create_scatter({x_var}, {y_var}, {title_var}, {width_var}, {height_var})
"""
        return code


class HistogramNode(Node):
    """Create histogram from numeric data with configurable bin count."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 140, 130, "Histogram")
        self.add_input("data", [ArrayType()])
        self.add_input("bins", [IntType()])
        self.add_input("title", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("bin_counts", [ArrayType()])
        self.add_output("bin_edges", [ArrayType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
    
    def compute(self):
        if not PIL_AVAILABLE:
            error_msg = "PIL/Pillow not installed. Install with: pip install Pillow"
            self.set_output_safely("image", {"error": error_msg}, ErrorType())
            return
        
        error, data, bins, title, width, height = self.get_inputs_safely(
            0, 1, 2, 3, 4,
            defaults=[[], 10, "Histogram", 400, 300]
        )
        if error:
            self.values["bin_counts"] = error
            return
        
        # Filter numeric values
        numeric_data = [v for v in data if isinstance(v, (int, float))]
        if not numeric_data:
            self.set_output_safely("bin_counts", {"error": "No numeric values in data"}, ErrorType())
            return
        
        bins = max(1, int(bins))
        
        # Calculate bin edges
        min_val = min(numeric_data)
        max_val = max(numeric_data)
        
        if min_val == max_val:
            bin_edges = [min_val - 0.5, min_val + 0.5]
            bin_counts = [len(numeric_data)]
        else:
            bin_width = (max_val - min_val) / bins
            bin_edges = [min_val + i * bin_width for i in range(bins + 1)]
            
            # Count values in each bin
            bin_counts = [0] * bins
            for val in numeric_data:
                bin_idx = min(int((val - min_val) / bin_width), bins - 1)
                bin_counts[bin_idx] += 1
        
        # Set outputs
        self.set_output_safely("bin_counts", bin_counts, ArrayType())
        self.set_output_safely("bin_edges", bin_edges, ArrayType())
        
        # Create visualization
        padding = 40
        plot_width = width - 2 * padding
        plot_height = height - 2 * padding
        
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw axes
        draw.line([(padding, height - padding), (width - padding, height - padding)], fill='black', width=2)
        draw.line([(padding, padding), (padding, height - padding)], fill='black', width=2)
        
        # Draw title
        if hasattr(ImageFont, 'load_default'):
            font = ImageFont.load_default()
            draw.text((width // 2 - 30, 10), title, fill='black', font=font)
        else:
            draw.text((width // 2 - 30, 10), title, fill='black')
        
        # Draw bars
        max_count = max(bin_counts) if bin_counts else 1
        num_bins = len(bin_counts)
        bar_width = plot_width / num_bins if num_bins > 0 else 0
        
        for i, count in enumerate(bin_counts):
            x1 = padding + i * bar_width
            x2 = padding + (i + 1) * bar_width - 1
            bar_height = (count / max_count) * plot_height if max_count > 0 else 0
            y1 = height - padding - bar_height
            y2 = height - padding
            
            draw.rectangle([x1, y1, x2, y2], fill='green', outline='black')
        
        self.set_output_safely("image", img, ImageType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data")
        bins_var = variable_map.get(self.input_sockets[1].get('connection'), "10")
        
        counts_var = f"hist_counts_{id(self)}"
        edges_var = f"hist_edges_{id(self)}"
        image_var = f"hist_image_{id(self)}"
        
        variable_map[id(self)] = counts_var  # Primary output
        
        code = f"""{indent}# Create histogram
{indent}def _create_histogram({data_var}, {bins_var}):
{indent}    numeric = [v for v in {data_var} if isinstance(v, (int, float))]
{indent}    if not numeric:
{indent}        return [], []
{indent}    min_v, max_v = min(numeric), max(numeric)
{indent}    if min_v == max_v:
{indent}        return [len(numeric)], [min_v - 0.5, min_v + 0.5]
{indent}    bin_width = (max_v - min_v) / {bins_var}
{indent}    edges = [min_v + i * bin_width for i in range({bins_var} + 1)]
{indent}    counts = [0] * {bins_var}
{indent}    for val in numeric:
{indent}        idx = min(int((val - min_v) / bin_width), {bins_var} - 1)
{indent}        counts[idx] += 1
{indent}    return counts, edges
{indent}{counts_var}, {edges_var} = _create_histogram({data_var}, {bins_var})
"""
        return code


class SparklinesNode(Node):
    """Create ASCII sparklines from numeric data."""
    
    def __init__(self, x=0, y=0):
        super().__init__(x, y, 130, 80, "Sparklines")
        self.add_input("data", [ArrayType()])
        self.add_output("sparkline", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["sparkline"] = error
            return
        
        # Filter numeric values
        numeric_data = [v for v in data if isinstance(v, (int, float))]
        if not numeric_data:
            self.set_output_safely("sparkline", "▁", StringType())
            return
        
        # Normalize to 0-7 range (8 sparkline characters)
        min_val = min(numeric_data)
        max_val = max(numeric_data)
        
        if min_val == max_val:
            sparkline = "".join(["▄"] * len(numeric_data))
        else:
            # Sparkline characters: ▁▂▃▄▅▆▇█
            sparkchars = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
            data_range = max_val - min_val
            
            sparkline = ""
            for val in numeric_data:
                normalized = (val - min_val) / data_range
                idx = min(int(normalized * 8), 7)
                sparkline += sparkchars[idx]
        
        self.set_output_safely("sparkline", sparkline, StringType())
    
    def generate_code(self, indent_level=0, variable_map=None):
        if variable_map is None:
            variable_map = {}
        indent = "    " * indent_level
        
        data_var = variable_map.get(self.input_sockets[0].get('connection'), "data")
        output_var = f"sparkline_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"""{indent}# Create sparklines
{indent}def _create_sparkline({data_var}):
{indent}    numeric = [v for v in {data_var} if isinstance(v, (int, float))]
{indent}    if not numeric:
{indent}        return "▁"
{indent}    sparkchars = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
{indent}    min_v, max_v = min(numeric), max(numeric)
{indent}    if min_v == max_v:
{indent}        return "".join(["▄"] * len(numeric))
{indent}    data_range = max_v - min_v
{indent}    result = ""
{indent}    for val in numeric:
{indent}        norm = (val - min_v) / data_range
{indent}        idx = min(int(norm * 8), 7)
{indent}        result += sparkchars[idx]
{indent}    return result
{indent}{output_var} = _create_sparkline({data_var})
"""
        return code
