"""
Tests for GUI Forms Excellence nodes (Phase 2).
"""
import pytest
from nodes.gui_nodes import (
    GuiFormValidatorAdvancedNode,
    GuiFormStepperNode,
    GuiFormHistoryNode,
    GuiAutoFormNode,
    GuiTagInputNode,
    GuiSearchBoxNode,
)
from type_system import TypedValue, DictType, StringType, IntType, BoolType, ArrayType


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


class TestGuiFormValidatorAdvancedNode:
    """Tests for GuiFormValidatorAdvancedNode."""

    def test_required_field_validation(self):
        """Test required field validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"username": "john"}
        rules = {
            "username": {"required": True},
            "email": {"required": True}
        }
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert not errors.is_error()
        assert "email" in errors.value
        assert "required" in errors.value["email"].lower()
        
        is_valid = node.values["is_valid"]
        assert is_valid.value is False

    def test_type_validation(self):
        """Test type validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"age": "not_a_number"}
        rules = {"age": {"type": "int"}}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert "age" in errors.value

    def test_min_max_validation(self):
        """Test min/max validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"age": 15}
        rules = {"age": {"min": 18, "max": 100}}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert "age" in errors.value

    def test_length_validation(self):
        """Test string length validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"username": "ab"}
        rules = {"username": {"minLength": 3, "maxLength": 20}}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert "username" in errors.value

    def test_pattern_validation(self):
        """Test regex pattern validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"email": "invalid_email"}
        rules = {"email": {"pattern": r"^[\w\.-]+@[\w\.-]+\.\w+$"}}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert "email" in errors.value

    def test_cross_field_validation(self):
        """Test cross-field validation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"password": "secret", "confirm_password": "different"}
        rules = {
            "password": {},
            "confirm_password": {},
            "cross_field": [
                {"field1": "password", "field2": "confirm_password", "comparison": "equals"}
            ]
        }
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        errors = node.values["errors"]
        assert "confirm_password" in errors.value

    def test_valid_form(self):
        """Test completely valid form."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        form_data = {"username": "john123", "age": 25}
        rules = {
            "username": {"required": True, "minLength": 3},
            "age": {"required": True, "type": "int", "min": 18}
        }
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, rules)
        node.compute()
        
        is_valid = node.values["is_valid"]
        assert is_valid.value is True
        
        validated_data = node.values["validated_data"]
        assert validated_data.value == form_data

    def test_code_generation(self):
        """Test code generation."""
        node = GuiFormValidatorAdvancedNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import re" in code
        assert "validation_rules" in code
        assert "for field, rules in" in code


class TestGuiFormStepperNode:
    """Tests for GuiFormStepperNode."""

    def test_stepper_creation(self):
        """Test stepper creation."""
        node = GuiFormStepperNode(0, 0)
        parent = create_mock_parent()
        steps = ["Personal Info", "Address", "Payment", "Review"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, steps)
        set_test_input(node, 2, 0)
        node.compute()
        
        widget = node.values["widget"]
        assert not widget.is_error()
        assert widget.value["type"] == "form_stepper"
        assert widget.value["total_steps"] == 4

    def test_first_step(self):
        """Test first step state."""
        node = GuiFormStepperNode(0, 0)
        parent = create_mock_parent()
        steps = ["Step 1", "Step 2", "Step 3"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, steps)
        set_test_input(node, 2, 0)
        node.compute()
        
        can_go_back = node.values["can_go_back"]
        assert can_go_back.value is False
        
        can_go_next = node.values["can_go_next"]
        assert can_go_next.value is True
        
        step_name = node.values["step_name"]
        assert step_name.value == "Step 1"

    def test_middle_step(self):
        """Test middle step state."""
        node = GuiFormStepperNode(0, 0)
        parent = create_mock_parent()
        steps = ["Step 1", "Step 2", "Step 3"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, steps)
        set_test_input(node, 2, 1)
        node.compute()
        
        can_go_back = node.values["can_go_back"]
        assert can_go_back.value is True
        
        can_go_next = node.values["can_go_next"]
        assert can_go_next.value is True

    def test_last_step(self):
        """Test last step state."""
        node = GuiFormStepperNode(0, 0)
        parent = create_mock_parent()
        steps = ["Step 1", "Step 2", "Step 3"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, steps)
        set_test_input(node, 2, 2)
        node.compute()
        
        can_go_back = node.values["can_go_back"]
        assert can_go_back.value is True
        
        can_go_next = node.values["can_go_next"]
        assert can_go_next.value is False
        
        step_name = node.values["step_name"]
        assert step_name.value == "Step 3"

    def test_code_generation(self):
        """Test code generation."""
        node = GuiFormStepperNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "tk.Frame" in code
        assert "progress_frame" in code
        assert "nav_frame" in code
        assert "back_btn" in code or "Back" in code


class TestGuiFormHistoryNode:
    """Tests for GuiFormHistoryNode."""

    def test_push_state(self):
        """Test pushing state to history."""
        node = GuiFormHistoryNode(0, 0)
        form_data = {"name": "John", "age": 30}
        
        set_test_input(node, 0, form_data)
        set_test_input(node, 1, "push")
        node.compute()
        
        current_state = node.values["current_state"]
        assert not current_state.is_error()
        assert current_state.value == form_data
        
        history_size = node.values["history_size"]
        assert history_size.value == 1

    def test_undo(self):
        """Test undo functionality."""
        node = GuiFormHistoryNode(0, 0)
        
        # Push first state
        set_test_input(node, 0, {"name": "John"})
        set_test_input(node, 1, "push")
        node.compute()
        
        # Push second state
        set_test_input(node, 0, {"name": "Jane"})
        set_test_input(node, 1, "push")
        node.compute()
        
        # Undo
        set_test_input(node, 1, "undo")
        node.compute()
        
        current_state = node.values["current_state"]
        assert current_state.value["name"] == "John"
        
        can_undo = node.values["can_undo"]
        assert can_undo.value is False

    def test_redo(self):
        """Test redo functionality."""
        node = GuiFormHistoryNode(0, 0)
        
        # Push states
        set_test_input(node, 0, {"value": 1})
        set_test_input(node, 1, "push")
        node.compute()
        
        set_test_input(node, 0, {"value": 2})
        set_test_input(node, 1, "push")
        node.compute()
        
        # Undo
        set_test_input(node, 1, "undo")
        node.compute()
        
        can_redo = node.values["can_redo"]
        assert can_redo.value is True
        
        # Redo
        set_test_input(node, 1, "redo")
        node.compute()
        
        current_state = node.values["current_state"]
        assert current_state.value["value"] == 2

    def test_clear_history(self):
        """Test clearing history."""
        node = GuiFormHistoryNode(0, 0)
        
        # Add some history
        set_test_input(node, 0, {"data": "test"})
        set_test_input(node, 1, "push")
        node.compute()
        
        # Clear
        set_test_input(node, 1, "clear")
        node.compute()
        
        history_size = node.values["history_size"]
        assert history_size.value == 0

    def test_code_generation(self):
        """Test code generation."""
        node = GuiFormHistoryNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "_history_stack" in code
        assert "push" in code
        assert "undo" in code


class TestGuiAutoFormNode:
    """Tests for GuiAutoFormNode."""

    def test_simple_schema(self):
        """Test auto-form with simple schema."""
        node = GuiAutoFormNode(0, 0)
        parent = create_mock_parent()
        schema = {
            "name": {"type": "string", "label": "Full Name"},
            "age": {"type": "integer", "label": "Age", "minimum": 0, "maximum": 120},
        }
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, schema)
        node.compute()
        
        form_widget = node.values["form_widget"]
        assert not form_widget.is_error()
        assert form_widget.value["type"] == "auto_form"
        
        field_widgets = node.values["field_widgets"]
        assert "name" in field_widgets.value
        assert "age" in field_widgets.value

    def test_field_type_mapping(self):
        """Test field type to widget mapping."""
        node = GuiAutoFormNode(0, 0)
        parent = create_mock_parent()
        schema = {
            "email": {"type": "string"},
            "count": {"type": "integer"},
            "active": {"type": "boolean"},
        }
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, schema)
        node.compute()
        
        field_widgets = node.values["field_widgets"]
        assert field_widgets.value["email"]["type"] == "entry"
        assert field_widgets.value["count"]["type"] == "spinbox"
        assert field_widgets.value["active"]["type"] == "checkbox"

    def test_enum_dropdown(self):
        """Test enum fields create dropdowns."""
        node = GuiAutoFormNode(0, 0)
        parent = create_mock_parent()
        schema = {
            "country": {"type": "string", "enum": ["USA", "Canada", "UK"]}
        }
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, schema)
        node.compute()
        
        field_widgets = node.values["field_widgets"]
        assert field_widgets.value["country"]["type"] == "dropdown"
        assert field_widgets.value["country"]["config"]["options"] == ["USA", "Canada", "UK"]

    def test_initial_values(self):
        """Test initial values population."""
        node = GuiAutoFormNode(0, 0)
        parent = create_mock_parent()
        schema = {"name": {"type": "string"}}
        initial = {"name": "John Doe"}
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, schema)
        set_test_input(node, 2, initial)
        node.compute()
        
        form_data = node.values["form_data"]
        assert form_data.value["name"] == "John Doe"

    def test_code_generation(self):
        """Test code generation."""
        node = GuiAutoFormNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "tk.Frame" in code
        assert "schema" in code
        assert "for field_name, field_spec in schema.items()" in code


class TestGuiTagInputNode:
    """Tests for GuiTagInputNode."""

    def test_tag_input_creation(self):
        """Test tag input creation."""
        node = GuiTagInputNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        node.compute()
        
        widget = node.values["widget"]
        assert not widget.is_error()
        assert widget.value["type"] == "tag_input"

    def test_initial_tags(self):
        """Test initial tags."""
        node = GuiTagInputNode(0, 0)
        parent = create_mock_parent()
        initial_tags = ["python", "javascript", "rust"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, initial_tags)
        node.compute()
        
        tags = node.values["tags"]
        assert not tags.is_error()
        assert tags.value == initial_tags
        
        tag_count = node.values["tag_count"]
        assert tag_count.value == 3

    def test_max_tags(self):
        """Test max tags limit."""
        node = GuiTagInputNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        set_test_input(node, 3, 5)  # max_tags = 5
        node.compute()
        
        widget = node.values["widget"]
        assert widget.value["max_tags"] == 5

    def test_suggestions(self):
        """Test tag suggestions."""
        node = GuiTagInputNode(0, 0)
        parent = create_mock_parent()
        suggestions = ["python", "java", "go", "rust"]
        
        set_test_input(node, 0, parent)
        set_test_input(node, 2, suggestions)
        node.compute()
        
        widget = node.values["widget"]
        assert widget.value["suggestions"] == suggestions

    def test_code_generation(self):
        """Test code generation."""
        node = GuiTagInputNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "class TagInput" in code
        assert "add_tag" in code
        assert "remove_tag" in code


class TestGuiSearchBoxNode:
    """Tests for GuiSearchBoxNode."""

    def test_search_box_creation(self):
        """Test search box creation."""
        node = GuiSearchBoxNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        node.compute()
        
        widget = node.values["widget"]
        assert not widget.is_error()
        assert widget.value["type"] == "search_box"

    def test_placeholder(self):
        """Test custom placeholder."""
        node = GuiSearchBoxNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        set_test_input(node, 1, "Find products...")
        node.compute()
        
        widget = node.values["widget"]
        assert widget.value["placeholder"] == "Find products..."

    def test_debounce_setting(self):
        """Test debounce timing."""
        node = GuiSearchBoxNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        set_test_input(node, 2, 500)  # 500ms debounce
        node.compute()
        
        widget = node.values["widget"]
        assert widget.value["debounce_ms"] == 500

    def test_clear_button(self):
        """Test clear button visibility."""
        node = GuiSearchBoxNode(0, 0)
        parent = create_mock_parent()
        
        set_test_input(node, 0, parent)
        set_test_input(node, 3, False)  # Hide clear button
        node.compute()
        
        widget = node.values["widget"]
        assert widget.value["show_clear_btn"] is False

    def test_code_generation(self):
        """Test code generation."""
        node = GuiSearchBoxNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "class SearchBox" in code
        assert "debounce" in code
        assert "search_timer" in code
        assert "clear" in code


# Integration tests
class TestFormsExcellenceIntegration:
    """Integration tests for Forms Excellence nodes."""

    def test_validator_with_stepper(self):
        """Test form validator integrated with stepper."""
        # Create stepper
        stepper = GuiFormStepperNode(0, 0)
        parent = create_mock_parent()
        steps = ["Step 1", "Step 2"]
        set_test_input(stepper, 0, parent)
        set_test_input(stepper, 1, steps)
        set_test_input(stepper, 2, 0)
        stepper.compute()
        
        # Create validator for current step
        validator = GuiFormValidatorAdvancedNode(100, 0)
        form_data = {"name": "John"}
        rules = {"name": {"required": True, "minLength": 3}}
        set_test_input(validator, 0, form_data)
        set_test_input(validator, 1, rules)
        validator.compute()
        
        # Should be valid
        assert validator.values["is_valid"].value is True
        assert stepper.values["can_go_next"].value is True

    def test_auto_form_with_history(self):
        """Test auto-form with history tracking."""
        # Create auto-form
        auto_form = GuiAutoFormNode(0, 0)
        parent = create_mock_parent()
        schema = {"name": {"type": "string"}}
        set_test_input(auto_form, 0, parent)
        set_test_input(auto_form, 1, schema)
        auto_form.compute()
        
        form_data = auto_form.values["form_data"].value
        
        # Track in history
        history = GuiFormHistoryNode(200, 0)
        set_test_input(history, 0, form_data)
        set_test_input(history, 1, "push")
        history.compute()
        
        assert history.values["history_size"].value == 1

    def test_search_with_tags(self):
        """Test search box with tag input."""
        # Create search box
        search = GuiSearchBoxNode(0, 0)
        parent = create_mock_parent()
        set_test_input(search, 0, parent)
        search.compute()
        
        # Create tag input for search filters
        tags = GuiTagInputNode(100, 0)
        set_test_input(tags, 0, parent)
        set_test_input(tags, 1, ["filter1", "filter2"])
        tags.compute()
        
        assert tags.values["tag_count"].value == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
