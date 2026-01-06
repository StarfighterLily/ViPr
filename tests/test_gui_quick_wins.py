"""
Tests for GUI Quick Wins nodes (Phase 1).
"""
import pytest
from nodes.gui_nodes import (
    GuiTooltipNode,
    GuiMaskedInputNode,
    GuiFormExportNode,
    GuiAccessibilityNode,
    GuiAutocompleteEntryNode,
    TKINTER_AVAILABLE,
)
from type_system import TypedValue, DictType, StringType, BoolType, AnyType


# Helper to create mock parent widget
def create_mock_parent():
    return {"type": "window", "title": "Test Window"}


# Helper to set input value for testing
def set_test_input(node, input_index, value):
    """Mock a connected input for testing."""
    if not isinstance(value, TypedValue):
        from type_system import infer_type
        value = TypedValue(value, infer_type(value))
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestGuiTooltipNode:
    """Tests for GuiTooltipNode."""

    def test_tooltip_creation(self):
        """Test basic tooltip creation."""
        node = GuiTooltipNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, "This is a helpful tooltip")
        set_test_input(node, 2, 1000)  # 1 second delay
        set_test_input(node, 3, 400)   # max width
        
        node.compute()
        
        result = node.values["widget_with_tooltip"]
        assert not result.is_error()
        spec = result.value
        assert spec["type"] == "tooltip"
        assert spec["text"] == "This is a helpful tooltip"
        assert spec["delay_ms"] == 1000
        assert spec["max_width"] == 400

    def test_tooltip_default_values(self):
        """Test tooltip with default values."""
        node = GuiTooltipNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        
        node.compute()
        
        result = node.values["widget_with_tooltip"]
        assert not result.is_error()
        spec = result.value
        assert spec["delay_ms"] == 500  # default
        assert spec["max_width"] == 300  # default

    def test_tooltip_code_generation(self):
        """Test code generation for tooltip."""
        node = GuiTooltipNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import tkinter as tk" in code
        assert "class ToolTip:" in code
        assert "bind('<Enter>'" in code
        assert "bind('<Leave>'" in code
        assert "bind('<F1>'" in code
        assert "show_tip" in code
        assert "hide_tip" in code


class TestGuiMaskedInputNode:
    """Tests for GuiMaskedInputNode."""

    def test_phone_mask(self):
        """Test phone number masking."""
        node = GuiMaskedInputNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, "phone")
        set_test_input(node, 2, "Enter phone")
        set_test_input(node, 3, "5551234567")
        
        node.compute()
        
        result = node.values["widget"]
        assert not result.is_error()
        spec = result.value
        assert spec["mask_type"] == "phone"
        assert spec["mask_pattern"] == "(###) ###-####"
        
        raw_value = node.values["raw_value"]
        assert not raw_value.is_error()
        assert raw_value.value == "5551234567"  # No formatting

    def test_date_mask(self):
        """Test date masking."""
        node = GuiMaskedInputNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, "date")
        
        node.compute()
        
        result = node.values["widget"]
        spec = result.value
        assert spec["mask_pattern"] == "##/##/####"

    def test_ssn_mask(self):
        """Test SSN masking."""
        node = GuiMaskedInputNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, "ssn")
        
        node.compute()
        
        result = node.values["widget"]
        spec = result.value
        assert spec["mask_pattern"] == "###-##-####"

    def test_credit_card_mask(self):
        """Test credit card masking."""
        node = GuiMaskedInputNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, "credit_card")
        
        node.compute()
        
        result = node.values["widget"]
        spec = result.value
        assert spec["mask_pattern"] == "#### #### #### ####"

    def test_masked_input_code_generation(self):
        """Test code generation for masked input."""
        node = GuiMaskedInputNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "mask_patterns" in code
        assert "'phone': '(###) ###-####'" in code
        assert "'date': '##/##/####'" in code
        assert "def apply_mask" in code
        assert "bind('<KeyRelease>'" in code


class TestGuiFormExportNode:
    """Tests for GuiFormExportNode."""

    def test_json_export(self):
        """Test JSON export."""
        node = GuiFormExportNode(0, 0)
        form_data = {"name": "John", "email": "john@test.com", "age": 30}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "json")
        set_test_input(node, 2, "")  # No file save
        
        node.compute()
        
        result = node.values["exported_data"]
        assert not result.is_error()
        assert '"name": "John"' in result.value
        assert '"email": "john@test.com"' in result.value

    def test_csv_export(self):
        """Test CSV export."""
        node = GuiFormExportNode(0, 0)
        form_data = {"name": "John", "email": "john@test.com"}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "csv")
        
        node.compute()
        
        result = node.values["exported_data"]
        assert not result.is_error()
        assert "key,value" in result.value
        assert "name,John" in result.value or "email,john@test.com" in result.value

    def test_xml_export(self):
        """Test XML export."""
        node = GuiFormExportNode(0, 0)
        form_data = {"name": "John", "age": "30"}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "xml")
        
        node.compute()
        
        result = node.values["exported_data"]
        assert not result.is_error()
        assert "<form>" in result.value
        assert "</form>" in result.value
        assert "<name>John</name>" in result.value

    def test_yaml_export(self):
        """Test YAML export."""
        node = GuiFormExportNode(0, 0)
        form_data = {"name": "John", "age": "30"}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "yaml")
        
        node.compute()
        
        result = node.values["exported_data"]
        assert not result.is_error()
        assert "name: John" in result.value
        assert "age: 30" in result.value

    def test_sql_export(self):
        """Test SQL export."""
        node = GuiFormExportNode(0, 0)
        form_data = {"name": "John", "email": "john@test.com"}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "sql")
        
        node.compute()
        
        result = node.values["exported_data"]
        assert not result.is_error()
        assert "INSERT INTO form" in result.value
        assert "name" in result.value
        assert "email" in result.value

    def test_export_code_generation(self):
        """Test code generation for form export."""
        node = GuiFormExportNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import json" in code
        assert "if export_format == 'json':" in code
        assert "elif export_format == 'csv':" in code
        assert "elif export_format == 'xml':" in code
        assert "elif export_format == 'sql':" in code


class TestGuiAccessibilityNode:
    """Tests for GuiAccessibilityNode."""

    def test_accessibility_basic(self):
        """Test basic accessibility features."""
        node = GuiAccessibilityNode(0, 0)
        widget = create_mock_parent()
        
        set_test_input(node, 0, widget)
        set_test_input(node, 1, "Submit button")
        set_test_input(node, 2, "Press Enter to submit")
        set_test_input(node, 3, False)
        set_test_input(node, 4, 0)
        
        node.compute()
        
        result = node.values["accessible_widget"]
        assert not result.is_error()
        spec = result.value
        assert spec["aria_label"] == "Submit button"
        assert spec["keyboard_hint"] == "Press Enter to submit"

    def test_high_contrast_mode(self):
        """Test high contrast accessibility."""
        node = GuiAccessibilityNode(0, 0)
        widget = create_mock_parent()
        
        set_test_input(node, 0, widget)
        set_test_input(node, 3, True)  # high_contrast
        
        node.compute()
        
        result = node.values["accessible_widget"]
        spec = result.value
        assert spec["high_contrast"] is True

    def test_font_size_adjustment(self):
        """Test font size adjustment."""
        node = GuiAccessibilityNode(0, 0)
        widget = create_mock_parent()
        
        set_test_input(node, 0, widget)
        set_test_input(node, 4, 4)  # +4 font size
        
        node.compute()
        
        result = node.values["accessible_widget"]
        spec = result.value
        assert spec["font_size_adjust"] == 4

    def test_accessibility_code_generation(self):
        """Test code generation for accessibility."""
        node = GuiAccessibilityNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "aria_label" in code
        assert "bind('<F1>'" in code
        assert "if" in code and "contrast" in code.lower()


class TestGuiAutocompleteEntryNode:
    """Tests for GuiAutocompleteEntryNode."""

    def test_autocomplete_creation(self):
        """Test autocomplete entry creation."""
        node = GuiAutocompleteEntryNode(0, 0)
        parent_widget = create_mock_parent()
        suggestions = ["apple", "apricot", "avocado", "banana", "berry"]
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, suggestions)
        set_test_input(node, 2, 2)  # min chars
        set_test_input(node, 3, False)  # case insensitive
        
        node.compute()
        
        result = node.values["widget"]
        assert not result.is_error()
        spec = result.value
        assert spec["type"] == "autocomplete_entry"
        assert spec["suggestions"] == suggestions
        assert spec["min_chars"] == 2

    def test_autocomplete_case_sensitivity(self):
        """Test case-sensitive autocomplete."""
        node = GuiAutocompleteEntryNode(0, 0)
        parent_widget = create_mock_parent()
        
        set_test_input(node, 0, parent_widget)
        set_test_input(node, 1, ["Apple", "APPLE", "apple"])
        set_test_input(node, 3, True)  # case sensitive
        
        node.compute()
        
        result = node.values["widget"]
        spec = result.value
        assert spec["case_sensitive"] is True

    def test_autocomplete_code_generation(self):
        """Test code generation for autocomplete."""
        node = GuiAutocompleteEntryNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "class AutocompleteEntry" in code
        assert "def on_key_release" in code
        assert "def show_suggestions" in code
        assert "def hide_suggestions" in code
        assert "bind('<KeyRelease>'" in code
        assert "bind('<Down>'" in code
        assert "bind('<Up>'" in code
        assert "bind('<Return>'" in code


# Integration tests
class TestQuickWinsIntegration:
    """Integration tests for Quick Wins nodes working together."""

    def test_masked_input_with_form_export(self):
        """Test masked input data exported to form."""
        # Create masked input
        masked_node = GuiMaskedInputNode(0, 0)
        parent = create_mock_parent()
        set_test_input(masked_node, 0, parent)
        set_test_input(masked_node, 1, "phone")
        set_test_input(masked_node, 3, "5551234567")
        masked_node.compute()
        
        # Export the data
        export_node = GuiFormExportNode(100, 0)
        form_data = {"phone": masked_node.values["raw_value"].value}
        set_test_input(export_node, 0, form_data)
        set_test_input(export_node, 1, "json")
        export_node.compute()
        
        result = export_node.values["exported_data"]
        assert not result.is_error()
        assert "5551234567" in result.value

    def test_autocomplete_with_accessibility(self):
        """Test autocomplete with accessibility features."""
        # Create autocomplete
        autocomplete_node = GuiAutocompleteEntryNode(0, 0)
        parent = create_mock_parent()
        set_test_input(autocomplete_node, 0, parent)
        set_test_input(autocomplete_node, 1, ["option1", "option2"])
        autocomplete_node.compute()
        
        widget_spec = autocomplete_node.values["widget"].value
        
        # Apply accessibility
        a11y_node = GuiAccessibilityNode(100, 0)
        set_test_input(a11y_node, 0, widget_spec)
        set_test_input(a11y_node, 1, "Search field with autocomplete")
        a11y_node.compute()
        
        result = a11y_node.values["accessible_widget"]
        assert not result.is_error()
        assert result.value["aria_label"] == "Search field with autocomplete"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
