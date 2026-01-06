"""
Tests for GUI nodes (Phase 3: Responsive Design).
"""

import pytest
from nodes.gui_nodes import (
    GuiResponsiveLayoutNode,
    GuiFlexBoxNode,
    GuiResponsiveTableNode,
    GuiSplitPaneNode,
    GuiOverlayNode,
    GuiAspectRatioNode,
)
from type_system import TypedValue, DictType, StringType, IntType, BoolType, ArrayType


def set_test_input(node, input_index, value):
    """Helper to mock a connected input for testing."""
    if not isinstance(value, TypedValue):
        # Infer type based on value
            if isinstance(value, bool):  # Check bool before int (bool is subclass of int)
                value = TypedValue(value, BoolType())
            elif isinstance(value, dict):
                value = TypedValue(value, DictType())
            elif isinstance(value, str):
                value = TypedValue(value, StringType())
            elif isinstance(value, int):
                value = TypedValue(value, IntType())
            elif isinstance(value, list):
                value = TypedValue(value, ArrayType())
            else:
                value = TypedValue(value, DictType())
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestGuiResponsiveLayoutNode:
    """Tests for GuiResponsiveLayoutNode."""

    def test_responsive_layout_creation(self):
        """Test basic responsive layout creation."""
        node = GuiResponsiveLayoutNode(0, 0)
        parent = {"type": "frame", "name": "root"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        widget = node.values.get("widget")
        assert widget is not None
        assert not widget.is_error()
        assert widget.value["type"] == "responsive_layout"

    def test_responsive_layout_with_breakpoints(self):
        """Test responsive layout with custom breakpoints."""
        node = GuiResponsiveLayoutNode(0, 0)
        parent = {"type": "frame"}
        breakpoints = {"small": 480, "medium": 768, "large": 1024}
        layouts = {"small": "stack", "medium": "flex", "large": "grid"}
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, breakpoints)
        set_test_input(node, 2, layouts)
        
        node.compute()
        
        widget = node.values.get("widget")
        assert not widget.is_error()
        assert widget.value["breakpoints"] == breakpoints
        assert widget.value["layouts"] == layouts
        assert widget.value["current_breakpoint"] in breakpoints.keys()
        assert widget.value["current_layout"] in layouts.values()

    def test_responsive_layout_default_breakpoints(self):
        """Test responsive layout with default breakpoints."""
        node = GuiResponsiveLayoutNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        widget = node.values.get("widget")
        assert not widget.is_error()
        # Should have default breakpoints
        assert "small" in widget.value["breakpoints"]
        assert "medium" in widget.value["breakpoints"]
        assert "large" in widget.value["breakpoints"]

    def test_responsive_layout_current_breakpoint(self):
        """Test responsive layout determines current breakpoint."""
        node = GuiResponsiveLayoutNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        current_breakpoint = node.values.get("current_breakpoint")
        assert not current_breakpoint.is_error()
        assert current_breakpoint.value in ["small", "medium", "large"]

    def test_responsive_layout_code_generation(self):
        """Test code generation for responsive layout."""
        node = GuiResponsiveLayoutNode(0, 0)
        code = node.generate_code(0, {})
        assert "ResponsiveLayout" in code
        assert "breakpoints" in code
        assert "layouts" in code
        assert "on_resize" in code


class TestGuiFlexBoxNode:
    """Tests for GuiFlexBoxNode."""

    def test_flexbox_creation(self):
        """Test basic flexbox creation."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        container = node.values.get("container")
        assert container is not None
        assert not container.is_error()
        assert container.value["type"] == "flexbox"

    def test_flexbox_horizontal_direction(self):
        """Test flexbox with horizontal direction."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, "horizontal")
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["direction"] == "horizontal"

    def test_flexbox_vertical_direction(self):
        """Test flexbox with vertical direction."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, "vertical")
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["direction"] == "vertical"

    def test_flexbox_justify_options(self):
        """Test flexbox justify content options."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        
        for justify in ["start", "center", "end", "space-between", "space-around"]:
            set_test_input(node, 0, parent)
            set_test_input(node, 2, justify)
            node.compute()
            
            container = node.values.get("container")
            assert not container.is_error()
            assert container.value["justify"] == justify

    def test_flexbox_align_options(self):
        """Test flexbox align items options."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        
        for align in ["start", "center", "end", "stretch"]:
            set_test_input(node, 0, parent)
            set_test_input(node, 3, align)
            node.compute()
            
            container = node.values.get("container")
            assert not container.is_error()
            assert container.value["align"] == align

    def test_flexbox_wrap_enabled(self):
        """Test flexbox with wrap enabled."""
        node = GuiFlexBoxNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 4, True)
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["wrap"] is True

    def test_flexbox_code_generation(self):
        """Test code generation for flexbox."""
        node = GuiFlexBoxNode(0, 0)
        code = node.generate_code(0, {})
        assert "FlexBox" in code or "Frame" in code
        assert "horizontal" in code


class TestGuiResponsiveTableNode:
    """Tests for GuiResponsiveTableNode."""

    def test_responsive_table_creation(self):
        """Test basic responsive table creation."""
        node = GuiResponsiveTableNode(0, 0)
        parent = {"type": "frame"}
        data = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
        columns = ["id", "name"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, data)
        set_test_input(node, 2, columns)
        
        node.compute()
        
        widget = node.values.get("widget")
        assert widget is not None
        assert not widget.is_error()
        assert widget.value["type"] == "responsive_table"
        assert widget.value["data"] == data
        assert widget.value["columns"] == columns

    def test_responsive_table_priority_columns(self):
        """Test responsive table with priority columns."""
        node = GuiResponsiveTableNode(0, 0)
        parent = {"type": "frame"}
        data = [{"id": 1, "name": "Alice", "email": "alice@example.com"}]
        columns = ["id", "name", "email", "phone"]
        priority_columns = ["name", "email"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, data)
        set_test_input(node, 2, columns)
        set_test_input(node, 3, priority_columns)
        
        node.compute()
        
        widget = node.values.get("widget")
        visible_columns = node.values.get("visible_columns")
        
        assert not widget.is_error()
        assert not visible_columns.is_error()
        assert visible_columns.value == priority_columns

    def test_responsive_table_default_visible_columns(self):
        """Test responsive table default visible columns."""
        node = GuiResponsiveTableNode(0, 0)
        parent = {"type": "frame"}
        columns = ["id", "name", "email", "phone", "address"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 2, columns)
        
        node.compute()
        
        visible_columns = node.values.get("visible_columns")
        assert not visible_columns.is_error()
        # Should default to first 3 columns
        assert len(visible_columns.value) == 3
        assert visible_columns.value == columns[:3]

    def test_responsive_table_min_width(self):
        """Test responsive table with minimum width."""
        node = GuiResponsiveTableNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 4, 150)
        
        node.compute()
        
        widget = node.values.get("widget")
        assert not widget.is_error()
        assert widget.value["min_width"] == 150

    def test_responsive_table_code_generation(self):
        """Test code generation for responsive table."""
        node = GuiResponsiveTableNode(0, 0)
        code = node.generate_code(0, {})
        assert "table" in code.lower() or "treeview" in code.lower()
        assert "columns" in code.lower()


class TestGuiSplitPaneNode:
    """Tests for GuiSplitPaneNode."""

    def test_split_pane_creation(self):
        """Test basic split pane creation."""
        node = GuiSplitPaneNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        pane1 = node.values.get("pane1")
        pane2 = node.values.get("pane2")
        
        assert pane1 is not None
        assert pane2 is not None
        assert not pane1.is_error()
        assert not pane2.is_error()
        assert pane1.value["type"] == "split_pane_panel"
        assert pane2.value["type"] == "split_pane_panel"
        assert pane1.value["index"] == 1
        assert pane2.value["index"] == 2

    def test_split_pane_horizontal_orientation(self):
        """Test split pane with horizontal orientation."""
        node = GuiSplitPaneNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, "horizontal")
        
        node.compute()
        
        pane1 = node.values.get("pane1")
        assert not pane1.is_error()
        assert pane1.value["orientation"] == "horizontal"

    def test_split_pane_vertical_orientation(self):
        """Test split pane with vertical orientation."""
        node = GuiSplitPaneNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, "vertical")
        
        node.compute()
        
        pane1 = node.values.get("pane1")
        assert not pane1.is_error()
        assert pane1.value["orientation"] == "vertical"

    def test_split_pane_initial_ratio(self):
        """Test split pane with initial ratio."""
        node = GuiSplitPaneNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 2, 70)  # 70/30 split
        
        node.compute()
        
        # Ratio is used during initialization but not stored in pane specs
        pane1 = node.values.get("pane1")
        assert not pane1.is_error()

    def test_split_pane_min_size(self):
        """Test split pane with minimum size."""
        node = GuiSplitPaneNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 3, 200)
        
        node.compute()
        
        pane1 = node.values.get("pane1")
        assert not pane1.is_error()

    def test_split_pane_code_generation(self):
        """Test code generation for split pane."""
        node = GuiSplitPaneNode(0, 0)
        code = node.generate_code(0, {})
        assert "PanedWindow" in code or "split" in code.lower()
        assert "pane1" in code.lower() and "pane2" in code.lower()


class TestGuiOverlayNode:
    """Tests for GuiOverlayNode."""

    def test_overlay_creation(self):
        """Test basic overlay creation."""
        node = GuiOverlayNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        overlay = node.values.get("overlay")
        is_visible = node.values.get("is_visible")
        
        assert overlay is not None
        assert not overlay.is_error()
        assert overlay.value["type"] == "overlay"
        assert not is_visible.is_error()
        assert is_visible.value is False  # Hidden by default

    def test_overlay_with_content(self):
        """Test overlay with content."""
        node = GuiOverlayNode(0, 0)
        parent = {"type": "frame"}
        content = {"type": "label", "text": "Dialog Content"}
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, content)
        
        node.compute()
        
        overlay = node.values.get("overlay")
        assert not overlay.is_error()
        assert overlay.value["content"] == content

    def test_overlay_modal_enabled(self):
        """Test overlay with modal enabled."""
        node = GuiOverlayNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 2, True)
        
        node.compute()
        
        overlay = node.values.get("overlay")
        assert not overlay.is_error()
        assert overlay.value["modal"] is True

    def test_overlay_modal_disabled(self):
        """Test overlay with modal disabled."""
        node = GuiOverlayNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 2, False)
        
        node.compute()
        
        overlay = node.values.get("overlay")
        assert not overlay.is_error()
        assert overlay.value["modal"] is False

    def test_overlay_backdrop_opacity(self):
        """Test overlay backdrop opacity."""
        node = GuiOverlayNode(0, 0)
        parent = {"type": "frame"}
        
        for opacity in [0, 25, 50, 75, 100]:
            set_test_input(node, 0, parent)
            set_test_input(node, 3, opacity)
            node.compute()
            
            overlay = node.values.get("overlay")
            assert not overlay.is_error()
            assert overlay.value["backdrop_opacity"] == opacity

    def test_overlay_code_generation(self):
        """Test code generation for overlay."""
        node = GuiOverlayNode(0, 0)
        code = node.generate_code(0, {})
        assert "Toplevel" in code or "overlay" in code.lower()
        assert "modal" in code.lower() or "transient" in code


class TestGuiAspectRatioNode:
    """Tests for GuiAspectRatioNode."""

    def test_aspect_ratio_creation(self):
        """Test basic aspect ratio container creation."""
        node = GuiAspectRatioNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        
        node.compute()
        
        container = node.values.get("container")
        assert container is not None
        assert not container.is_error()
        assert container.value["type"] == "aspect_ratio"

    def test_aspect_ratio_16_9(self):
        """Test 16:9 aspect ratio."""
        node = GuiAspectRatioNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, 16)
        set_test_input(node, 2, 9)
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["ratio_width"] == 16
        assert container.value["ratio_height"] == 9
        assert abs(container.value["aspect_ratio"] - 16/9) < 0.001

    def test_aspect_ratio_4_3(self):
        """Test 4:3 aspect ratio."""
        node = GuiAspectRatioNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, 4)
        set_test_input(node, 2, 3)
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["ratio_width"] == 4
        assert container.value["ratio_height"] == 3
        assert abs(container.value["aspect_ratio"] - 4/3) < 0.001

    def test_aspect_ratio_1_1_square(self):
        """Test 1:1 square aspect ratio."""
        node = GuiAspectRatioNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, 1)
        set_test_input(node, 2, 1)
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        assert container.value["aspect_ratio"] == 1.0

    def test_aspect_ratio_zero_height_protection(self):
        """Test aspect ratio handles zero height."""
        node = GuiAspectRatioNode(0, 0)
        parent = {"type": "frame"}
        set_test_input(node, 0, parent)
        set_test_input(node, 1, 16)
        set_test_input(node, 2, 0)
        
        node.compute()
        
        container = node.values.get("container")
        assert not container.is_error()
        # Should default to 1.0 to prevent division by zero
        assert container.value["aspect_ratio"] == 1.0

    def test_aspect_ratio_code_generation(self):
        """Test code generation for aspect ratio."""
        node = GuiAspectRatioNode(0, 0)
        code = node.generate_code(0, {})
        assert "AspectRatio" in code or "aspect" in code.lower()
        assert "ratio" in code.lower()
        assert "maintain" in code.lower() or "Configure" in code


# Integration tests
class TestResponsiveDesignIntegration:
    """Integration tests for responsive design nodes."""

    def test_flexbox_in_responsive_layout(self):
        """Test flexbox container within responsive layout."""
        layout_node = GuiResponsiveLayoutNode(0, 0)
        flexbox_node = GuiFlexBoxNode(0, 0)
        
        parent = {"type": "frame"}
        set_test_input(layout_node, 0, parent)
        layout_node.compute()
        
        layout_widget = layout_node.values.get("widget")
        set_test_input(flexbox_node, 0, layout_widget.value)
        flexbox_node.compute()
        
        container = flexbox_node.values.get("container")
        assert not container.is_error()
        assert container.value["type"] == "flexbox"

    def test_responsive_table_in_split_pane(self):
        """Test responsive table in split pane."""
        split_node = GuiSplitPaneNode(0, 0)
        table_node = GuiResponsiveTableNode(0, 0)
        
        parent = {"type": "frame"}
        set_test_input(split_node, 0, parent)
        split_node.compute()
        
        pane1 = split_node.values.get("pane1")
        data = [{"id": 1, "name": "Alice"}]
        columns = ["id", "name"]
        
        set_test_input(table_node, 0, pane1.value)
        set_test_input(table_node, 1, data)
        set_test_input(table_node, 2, columns)
        table_node.compute()
        
        widget = table_node.values.get("widget")
        assert not widget.is_error()
        assert widget.value["type"] == "responsive_table"

    def test_overlay_with_aspect_ratio_content(self):
        """Test overlay containing aspect ratio container."""
        overlay_node = GuiOverlayNode(0, 0)
        aspect_node = GuiAspectRatioNode(0, 0)
        
        parent = {"type": "frame"}
        set_test_input(overlay_node, 0, parent)
        overlay_node.compute()
        
        overlay = overlay_node.values.get("overlay")
        set_test_input(aspect_node, 0, overlay.value)
        set_test_input(aspect_node, 1, 16)
        set_test_input(aspect_node, 2, 9)
        aspect_node.compute()
        
        container = aspect_node.values.get("container")
        assert not container.is_error()
        assert container.value["ratio_width"] == 16
        assert container.value["ratio_height"] == 9

    def test_complex_responsive_hierarchy(self):
        """Test complex hierarchy of responsive nodes."""
        # Layout → Split Pane → (FlexBox in Pane1, Table in Pane2)
        layout = GuiResponsiveLayoutNode(0, 0)
        split = GuiSplitPaneNode(0, 0)
        flexbox = GuiFlexBoxNode(0, 0)
        table = GuiResponsiveTableNode(0, 0)
        
        parent = {"type": "frame"}
        set_test_input(layout, 0, parent)
        layout.compute()
        
        layout_widget = layout.values.get("widget")
        set_test_input(split, 0, layout_widget.value)
        split.compute()
        
        pane1 = split.values.get("pane1")
        pane2 = split.values.get("pane2")
        
        set_test_input(flexbox, 0, pane1.value)
        flexbox.compute()
        
        set_test_input(table, 0, pane2.value)
        set_test_input(table, 1, [{"id": 1}])
        set_test_input(table, 2, ["id"])
        table.compute()
        
        flexbox_container = flexbox.values.get("container")
        table_widget = table.values.get("widget")
        
        assert not flexbox_container.is_error()
        assert not table_widget.is_error()
        assert flexbox_container.value["type"] == "flexbox"
        assert table_widget.value["type"] == "responsive_table"
