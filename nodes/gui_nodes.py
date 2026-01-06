try:
    import tkinter as tk  # noqa: F401
    TKINTER_AVAILABLE = True
except Exception:
    tk = None  # type: ignore
    TKINTER_AVAILABLE = False

from nodes.base import Node
from type_system import (
    AnyType,
    ArrayType,
    BoolType,
    DictType,
    IntType,
    StringType,
    TypedValue,
    create_error_value,
)

_TK_IMPORT_KEY = "__vipr_gui_tk_import__"
_TK_MESSAGEBOX_KEY = "__vipr_gui_messagebox_import__"


def _maybe_get_import_lines(indent_level, variable_map, include_messagebox=False):
    """Build tk import lines once per generated graph."""
    indent = "    " * indent_level
    lines = []
    if not variable_map.get(_TK_IMPORT_KEY):
        variable_map[_TK_IMPORT_KEY] = True
        lines.append(f"{indent}import tkinter as tk")
    if include_messagebox and not variable_map.get(_TK_MESSAGEBOX_KEY):
        variable_map[_TK_MESSAGEBOX_KEY] = True
        lines.append(f"{indent}from tkinter import messagebox")
    return lines


class GuiWindowNode(Node):
    """Define a top-level Tkinter window."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, title="GUI Window")
        self.add_input("title", [StringType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("resizable", [BoolType()])
        self.add_input("background", [StringType()])
        self.add_output("window", [DictType()])
        self.display_value = "App"
        self._update_socket_positions()

    def compute(self):
        error, title, width, height, resizable, background = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=["App", 640, 480, True, "#f0f0f0"]
        )
        if error:
            self.values["window"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available; install Tk support to run generated GUI code."
            self.values["window"] = create_error_value(message, self)
            return

        try:
            width_int = int(width)
            height_int = int(height)
        except Exception:
            self.values["window"] = create_error_value("Window size must be numeric", self)
            return

        window_spec = {
            "type": "window",
            "title": str(title),
            "size": (width_int, height_int),
            "resizable": bool(resizable),
            "background": str(background),
        }
        self.display_value = f"{window_spec['title']} ({width_int}x{height_int})"
        self.set_output_safely("window", window_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        title_var = variable_map.get(self.input_sockets[0].get("connected_to"), "\"App\"")
        width_var = variable_map.get(self.input_sockets[1].get("connected_to"), "640")
        height_var = variable_map.get(self.input_sockets[2].get("connected_to"), "480")
        resizable_var = variable_map.get(self.input_sockets[3].get("connected_to"), "True")
        background_var = variable_map.get(self.input_sockets[4].get("connected_to"), "\"#f0f0f0\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Create GUI window")
        code_lines.append(f"{indent}{output_var} = tk.Tk()")
        code_lines.append(f"{indent}{output_var}.title(str({title_var}))")
        code_lines.append(f"{indent}{output_var}.geometry(f\"{{{width_var}}}x{{{height_var}}}\")")
        code_lines.append(f"{indent}{output_var}.configure(bg=str({background_var}))")
        code_lines.append(f"{indent}{output_var}.resizable(bool({resizable_var}), bool({resizable_var}))")
        return "\n".join(code_lines)


class GuiLabelNode(Node):
    """Add a Tkinter label bound to a parent widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="GUI Label")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("text", [AnyType()])
        self.add_output("widget", [DictType()])
        self.display_value = ""
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, text_value = self.get_inputs_safely(0, 1, defaults=[None, ""])
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available; install Tk support to run generated GUI code."
            self.values["widget"] = create_error_value(message, self)
            return

        widget_spec = {
            "type": "label",
            "parent": parent_spec,
            "text": text_value,
        }
        self.display_value = str(text_value)
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        text_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI label")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{output_var} = tk.Label({parent_name}, text=str({text_var}))")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4, anchor='w')")
        return "\n".join(code_lines)


class GuiButtonNode(Node):
    """Add a Tkinter button that shows a message when clicked."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 110, title="GUI Button")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("text", [AnyType()])
        self.add_input("message", [AnyType()])
        self.add_input("close_after", [BoolType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Button"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, text_value, message_value, close_after = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, "Click", "", False]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available; install Tk support to run generated GUI code."
            self.values["widget"] = create_error_value(message, self)
            return

        widget_spec = {
            "type": "button",
            "parent": parent_spec,
            "text": text_value,
            "message": message_value,
            "close_after": bool(close_after),
        }
        self.display_value = str(text_value)
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        text_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Click\"")
        message_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"\"")
        close_var = variable_map.get(self.input_sockets[3].get("connected_to"), "False")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        callback_name = f"on_click_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map, include_messagebox=True)
        code_lines.append(f"{indent}# GUI button")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}def {callback_name}():")
        code_lines.append(f"{indent}    messagebox.showinfo('Info', str({message_var}))")
        code_lines.append(f"{indent}    if {parent_name} is not None and bool({close_var}):")
        code_lines.append(f"{indent}        {parent_name}.destroy()")
        code_lines.append(
            f"{indent}{output_var} = tk.Button({parent_name}, text=str({text_var}), command={callback_name})"
        )
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=6)")
        return "\n".join(code_lines)


class GuiMainLoopNode(Node):
    """Start the Tkinter event loop for the current GUI."""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 90, title="GUI Main Loop")
        self.add_input("window", [DictType(), AnyType()])
        self.add_output("status", [StringType()])
        self.display_value = ""
        self._update_socket_positions()

    def compute(self):
        error, window_spec = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["status"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available; install Tk support to run generated GUI code."
            self.values["status"] = create_error_value(message, self)
            return

        status = "Tkinter mainloop will start in generated code"
        self.set_output_safely("status", status, StringType())
        self.display_value = status

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        window_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Start GUI event loop")
        code_lines.append(
            f"{indent}{output_var} = {window_var} if {window_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(f"{indent}    {output_var}.mainloop()")
        return "\n".join(code_lines)


# ===== Phase 1: Input Widgets =====

class GuiEntryNode(Node):
    """Text input field widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI Entry")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("placeholder", [StringType()])
        self.add_input("initial_value", [AnyType()])
        self.add_input("width", [IntType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Text Input"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, placeholder, initial_value, width = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, "", "", 40]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        widget_spec = {
            "type": "entry",
            "parent": parent_spec,
            "placeholder": str(placeholder),
            "initial_value": str(initial_value),
            "width": int(width),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        placeholder_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")
        initial_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"\"")
        width_var = variable_map.get(self.input_sockets[3].get("connected_to"), "40")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI entry field")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{output_var} = tk.Entry({parent_name}, width=int({width_var}))")
        code_lines.append(f"{indent}{output_var}.insert(0, str({initial_var}))")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiTextNode(Node):
    """Multi-line text area widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, title="GUI Text")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("initial_text", [AnyType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("read_only", [BoolType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Text Area"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, initial_text, width, height, read_only = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[None, "", 40, 10, False]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        widget_spec = {
            "type": "text",
            "parent": parent_spec,
            "initial_text": str(initial_text),
            "width": int(width),
            "height": int(height),
            "read_only": bool(read_only),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        text_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")
        width_var = variable_map.get(self.input_sockets[2].get("connected_to"), "40")
        height_var = variable_map.get(self.input_sockets[3].get("connected_to"), "10")
        readonly_var = variable_map.get(self.input_sockets[4].get("connected_to"), "False")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI text area")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}{output_var} = tk.Text({parent_name}, width=int({width_var}), height=int({height_var}))"
        )
        code_lines.append(f"{indent}{output_var}.insert('1.0', str({text_var}))")
        code_lines.append(f"{indent}if bool({readonly_var}):")
        code_lines.append(f"{indent}    {output_var}.config(state='disabled')")
        code_lines.append(f"{indent}{output_var}.pack(fill='both', expand=True, padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiComboboxNode(Node):
    """Dropdown selector widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI Combobox")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("options", [AnyType()])
        self.add_input("initial_selection", [AnyType()])
        self.add_input("read_only", [BoolType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Dropdown"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, options, initial_selection, read_only = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, [], 0, True]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        # Ensure options is a list
        if not isinstance(options, list):
            options = [str(options)]

        widget_spec = {
            "type": "combobox",
            "parent": parent_spec,
            "options": options,
            "initial_selection": initial_selection,
            "read_only": bool(read_only),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        options_var = variable_map.get(self.input_sockets[1].get("connected_to"), "[]")
        initial_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")
        readonly_var = variable_map.get(self.input_sockets[3].get("connected_to"), "True")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import ttk")
        code_lines.append(f"{indent}# GUI combobox")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{output_var} = ttk.Combobox({parent_name}, values={options_var})")
        code_lines.append(f"{indent}{output_var}.current(int({initial_var}) if {initial_var} < len({options_var}) else 0)")
        code_lines.append(f"{indent}{output_var}.config(state='readonly' if bool({readonly_var}) else 'normal')")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiSpinboxNode(Node):
    """Numeric spinner widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, title="GUI Spinbox")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("min_value", [AnyType()])
        self.add_input("max_value", [AnyType()])
        self.add_input("initial_value", [AnyType()])
        self.add_input("step", [AnyType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Spinner"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, min_val, max_val, initial_val, step = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[None, 0, 100, 50, 1]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        try:
            min_v = float(min_val)
            max_v = float(max_val)
            init_v = float(initial_val)
            step_v = float(step)
        except (ValueError, TypeError):
            self.values["widget"] = create_error_value("Spinbox values must be numeric", self)
            return

        widget_spec = {
            "type": "spinbox",
            "parent": parent_spec,
            "min_value": min_v,
            "max_value": max_v,
            "initial_value": init_v,
            "step": step_v,
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        min_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0")
        max_var = variable_map.get(self.input_sockets[2].get("connected_to"), "100")
        initial_var = variable_map.get(self.input_sockets[3].get("connected_to"), "50")
        step_var = variable_map.get(self.input_sockets[4].get("connected_to"), "1")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI spinbox")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}{output_var} = tk.Spinbox({parent_name}, from_=float({min_var}), to=float({max_var}), increment=float({step_var}))"
        )
        code_lines.append(f"{indent}{output_var}.delete(0, 'end')")
        code_lines.append(f"{indent}{output_var}.insert(0, str({initial_var}))")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4)")
        return "\n".join(code_lines)


# ===== Phase 1: Simple Controls =====

class GuiCheckboxNode(Node):
    """Checkbox control widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 110, title="GUI Checkbox")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("text", [AnyType()])
        self.add_input("initial_value", [BoolType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Checkbox"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, text_value, initial_value = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "Option", False]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        widget_spec = {
            "type": "checkbox",
            "parent": parent_spec,
            "text": str(text_value),
            "initial_value": bool(initial_value),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        text_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Option\"")
        initial_var = variable_map.get(self.input_sockets[2].get("connected_to"), "False")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        var_name = f"var_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI checkbox")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{var_name} = tk.BooleanVar(value=bool({initial_var}))")
        code_lines.append(f"{indent}{output_var} = tk.Checkbutton({parent_name}, text=str({text_var}), variable={var_name})")
        code_lines.append(f"{indent}{output_var}.pack(anchor='w', padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiRadioButtonNode(Node):
    """Radio button group widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI RadioButton")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("options", [AnyType()])
        self.add_input("initial_selection", [AnyType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Radio Buttons"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, options, initial_selection = self.get_inputs_safely(
            0, 1, 2, defaults=[None, ["Option 1", "Option 2"], 0]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        if not isinstance(options, list):
            options = [str(options)]

        widget_spec = {
            "type": "radiobutton",
            "parent": parent_spec,
            "options": options,
            "initial_selection": initial_selection,
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        options_var = variable_map.get(self.input_sockets[1].get("connected_to"), "['Option 1', 'Option 2']")
        initial_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        var_name = f"var_{self.id}"
        frame_name = f"frame_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI radio buttons")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{var_name} = tk.StringVar()")
        code_lines.append(f"{indent}{frame_name} = tk.Frame({parent_name})")
        code_lines.append(f"{indent}{output_var} = []")
        code_lines.append(f"{indent}for i, opt in enumerate({options_var}):")
        code_lines.append(f"{indent}    rb = tk.Radiobutton({frame_name}, text=str(opt), variable={var_name}, value=str(opt))")
        code_lines.append(f"{indent}    rb.pack(anchor='w', padx=8, pady=2)")
        code_lines.append(f"{indent}    {output_var}.append(rb)")
        code_lines.append(f"{indent}{frame_name}.pack(anchor='w', padx=4, pady=4)")
        return "\n".join(code_lines)


class GuiSliderNode(Node):
    """Slider control widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 130, title="GUI Slider")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("min_value", [AnyType()])
        self.add_input("max_value", [AnyType()])
        self.add_input("initial_value", [AnyType()])
        self.add_input("orientation", [StringType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Slider"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, min_val, max_val, initial_val, orientation = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[None, 0, 100, 50, "horizontal"]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        try:
            min_v = float(min_val)
            max_v = float(max_val)
            init_v = float(initial_val)
        except (ValueError, TypeError):
            self.values["widget"] = create_error_value("Slider values must be numeric", self)
            return

        orient = str(orientation).lower()
        if orient not in ("horizontal", "vertical"):
            orient = "horizontal"

        widget_spec = {
            "type": "slider",
            "parent": parent_spec,
            "min_value": min_v,
            "max_value": max_v,
            "initial_value": init_v,
            "orientation": orient,
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        min_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0")
        max_var = variable_map.get(self.input_sockets[2].get("connected_to"), "100")
        initial_var = variable_map.get(self.input_sockets[3].get("connected_to"), "50")
        orient_var = variable_map.get(self.input_sockets[4].get("connected_to"), "\"horizontal\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI slider")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}{output_var} = tk.Scale({parent_name}, from_=float({min_var}), to=float({max_var}), orient=str({orient_var}).upper())"
        )
        code_lines.append(f"{indent}{output_var}.set(float({initial_var}))")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4)")
        return "\n".join(code_lines)


# ===== Phase 1: Container & Display =====

class GuiFrameNode(Node):
    """Container frame for grouping widgets."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 110, title="GUI Frame")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("background", [StringType()])
        self.add_input("border_width", [IntType()])
        self.add_output("frame", [DictType()])
        self.display_value = "Frame"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, background, border_width = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "#f0f0f0", 0]
        )
        if error:
            self.values["frame"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["frame"] = create_error_value("tkinter not available", self)
            return

        frame_spec = {
            "type": "frame",
            "parent": parent_spec,
            "background": str(background),
            "border_width": int(border_width),
        }
        self.set_output_safely("frame", frame_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        bg_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"#f0f0f0\"")
        border_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI frame container")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{output_var} = tk.Frame({parent_name}, bg=str({bg_var}), bd=int({border_var}))")
        code_lines.append(f"{indent}{output_var}.pack(fill='both', expand=True, padx=4, pady=4)")
        return "\n".join(code_lines)


class GuiProgressBarNode(Node):
    """Progress bar indicator widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI ProgressBar")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("max_value", [AnyType()])
        self.add_input("current_value", [AnyType()])
        self.add_input("length", [IntType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Progress"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, max_val, current_val, length = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, 100, 50, 200]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        try:
            max_v = float(max_val)
            current_v = float(current_val)
            length_v = int(length)
        except (ValueError, TypeError):
            self.values["widget"] = create_error_value("Progress values must be numeric", self)
            return

        widget_spec = {
            "type": "progressbar",
            "parent": parent_spec,
            "max_value": max_v,
            "current_value": current_v,
            "length": length_v,
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        max_var = variable_map.get(self.input_sockets[1].get("connected_to"), "100")
        current_var = variable_map.get(self.input_sockets[2].get("connected_to"), "50")
        length_var = variable_map.get(self.input_sockets[3].get("connected_to"), "200")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import ttk")
        code_lines.append(f"{indent}# GUI progress bar")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}{output_var} = ttk.Progressbar({parent_name}, length=int({length_var}), maximum=float({max_var}))"
        )
        code_lines.append(f"{indent}{output_var}['value'] = float({current_var})")
        code_lines.append(f"{indent}{output_var}.pack(fill='x', padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiMessageBoxNode(Node):
    """Simple message dialog box."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI MessageBox")
        self.add_input("title", [AnyType()])
        self.add_input("message", [AnyType()])
        self.add_input("box_type", [StringType()])
        self.add_output("widget", [DictType()])
        self.display_value = "MessageBox"
        self._update_socket_positions()

    def compute(self):
        error, title, message, box_type = self.get_inputs_safely(
            0, 1, 2, defaults=["Message", "", "info"]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        box_type_str = str(box_type).lower()
        if box_type_str not in ("info", "warning", "error", "question"):
            box_type_str = "info"

        widget_spec = {
            "type": "messagebox",
            "title": str(title),
            "message": str(message),
            "box_type": box_type_str,
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        title_var = variable_map.get(self.input_sockets[0].get("connected_to"), "\"Message\"")
        message_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")
        type_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"info\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map, include_messagebox=True)
        code_lines.append(f"{indent}# GUI message box")
        code_lines.append(f"{indent}box_type = str({type_var}).lower()")
        code_lines.append(f"{indent}if box_type == 'warning':")
        code_lines.append(f"{indent}    {output_var} = messagebox.showwarning(str({title_var}), str({message_var}))")
        code_lines.append(f"{indent}elif box_type == 'error':")
        code_lines.append(f"{indent}    {output_var} = messagebox.showerror(str({title_var}), str({message_var}))")
        code_lines.append(f"{indent}elif box_type == 'question':")
        code_lines.append(f"{indent}    {output_var} = messagebox.askokcancel(str({title_var}), str({message_var}))")
        code_lines.append(f"{indent}else:")
        code_lines.append(f"{indent}    {output_var} = messagebox.showinfo(str({title_var}), str({message_var}))")
        return "\n".join(code_lines)


# ===== Phase 1: Dialogs & Styling =====

class GuiFileDialogNode(Node):
    """File selection dialog."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 110, title="GUI FileDialog")
        self.add_input("mode", [StringType()])
        self.add_input("title", [StringType()])
        self.add_input("initial_dir", [StringType()])
        self.add_output("file_path", [StringType()])
        self.display_value = "FileDialog"
        self._update_socket_positions()

    def compute(self):
        error, mode, title, initial_dir = self.get_inputs_safely(
            0, 1, 2, defaults=["open", "Select File", "."]
        )
        if error:
            self.values["file_path"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["file_path"] = create_error_value("tkinter not available", self)
            return

        mode_str = str(mode).lower()
        if mode_str not in ("open", "save"):
            mode_str = "open"

        file_path = ""
        self.set_output_safely("file_path", file_path, StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        mode_var = variable_map.get(self.input_sockets[0].get("connected_to"), "\"open\"")
        title_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Select File\"")
        initial_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\".\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import filedialog")
        code_lines.append(f"{indent}# GUI file dialog")
        code_lines.append(f"{indent}mode = str({mode_var}).lower()")
        code_lines.append(f"{indent}if mode == 'save':")
        code_lines.append(
            f"{indent}    {output_var} = filedialog.asksaveasfilename(title=str({title_var}), initialdir=str({initial_var}))"
        )
        code_lines.append(f"{indent}else:")
        code_lines.append(
            f"{indent}    {output_var} = filedialog.askopenfilename(title=str({title_var}), initialdir=str({initial_var}))"
        )
        return "\n".join(code_lines)


class GuiStyleNode(Node):
    """Apply font and color styles to widgets."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, title="GUI Style")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_input("font_name", [StringType()])
        self.add_input("font_size", [IntType()])
        self.add_input("foreground", [StringType()])
        self.add_input("background", [StringType()])
        self.add_output("styled_widget", [DictType()])
        self.display_value = "Style"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec, font_name, font_size, foreground, background = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[{}, "Arial", 12, "#000000", "#ffffff"]
        )
        if error:
            self.values["styled_widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["styled_widget"] = create_error_value("tkinter not available", self)
            return

        # Create styled widget spec
        styled_spec = dict(widget_spec) if widget_spec else {}
        styled_spec["font"] = str(font_name)
        styled_spec["font_size"] = int(font_size)
        styled_spec["foreground"] = str(foreground)
        styled_spec["background"] = str(background)

        self.set_output_safely("styled_widget", styled_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        font_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Arial\"")
        size_var = variable_map.get(self.input_sockets[2].get("connected_to"), "12")
        fg_var = variable_map.get(self.input_sockets[3].get("connected_to"), "\"#000000\"")
        bg_var = variable_map.get(self.input_sockets[4].get("connected_to"), "\"#ffffff\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        font_obj = f"font_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import font as tkFont")
        code_lines.append(f"{indent}# Apply GUI styling")
        code_lines.append(f"{indent}{output_var} = {widget_var}")
        code_lines.append(f"{indent}{font_obj} = tkFont.Font(family=str({font_var}), size=int({size_var}))")
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(f"{indent}    try:")
        code_lines.append(f"{indent}        {output_var}.config(font={font_obj}, fg=str({fg_var}), bg=str({bg_var}))")
        code_lines.append(f"{indent}    except tk.TclError:")
        code_lines.append(f"{indent}        # Widget doesn't support all styling options, apply what works")
        code_lines.append(f"{indent}        try:")
        code_lines.append(f"{indent}            {output_var}.config(fg=str({fg_var}), bg=str({bg_var}))")
        code_lines.append(f"{indent}        except tk.TclError:")
        code_lines.append(f"{indent}            try:")
        code_lines.append(f"{indent}                {output_var}.config(bg=str({bg_var}))")
        code_lines.append(f"{indent}            except tk.TclError:")
        code_lines.append(f"{indent}                pass  # Widget doesn't support any of these options")
        return "\n".join(code_lines)


# ===== Phase 2: Layout Management =====

class GuiPackLayoutNode(Node):
    """Manage widget packing layout."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, title="GUI Pack Layout")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_input("side", [StringType()])
        self.add_input("fill", [StringType()])
        self.add_input("expand", [BoolType()])
        self.add_input("padx", [IntType()])
        self.add_input("pady", [IntType()])
        self.add_output("layout_result", [DictType()])
        self.display_value = "Pack Layout"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec, side, fill, expand, padx, pady = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, defaults=[{}, "top", "x", True, 0, 0]
        )
        if error:
            self.values["layout_result"] = error
            return

        side_str = str(side).lower()
        if side_str not in ("top", "bottom", "left", "right"):
            side_str = "top"
        fill_str = str(fill).lower()
        if fill_str not in ("x", "y", "both", "none"):
            fill_str = "x"

        layout_spec = {
            "type": "pack_layout",
            "widget": widget_spec,
            "side": side_str,
            "fill": fill_str,
            "expand": bool(expand),
            "padx": int(padx),
            "pady": int(pady),
        }
        self.set_output_safely("layout_result", layout_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        side_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"top\"")
        fill_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"x\"")
        expand_var = variable_map.get(self.input_sockets[3].get("connected_to"), "True")
        padx_var = variable_map.get(self.input_sockets[4].get("connected_to"), "0")
        pady_var = variable_map.get(self.input_sockets[5].get("connected_to"), "0")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Pack layout")
        code_lines.append(f"{indent}{output_var} = {widget_var}")
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(
            f"{indent}    {output_var}.pack(side=str({side_var}).lower(), fill=str({fill_var}).lower(), expand=bool({expand_var}), padx=int({padx_var}), pady=int({pady_var}))"
        )
        return "\n".join(code_lines)


class GuiGridLayoutNode(Node):
    """Manage widget grid layout."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 150, title="GUI Grid Layout")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_input("row", [IntType()])
        self.add_input("column", [IntType()])
        self.add_input("rowspan", [IntType()])
        self.add_input("columnspan", [IntType()])
        self.add_input("sticky", [StringType()])
        self.add_output("layout_result", [DictType()])
        self.display_value = "Grid Layout"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec, row, column, rowspan, columnspan, sticky = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, defaults=[{}, 0, 0, 1, 1, "nsew"]
        )
        if error:
            self.values["layout_result"] = error
            return

        layout_spec = {
            "type": "grid_layout",
            "widget": widget_spec,
            "row": int(row),
            "column": int(column),
            "rowspan": int(rowspan),
            "columnspan": int(columnspan),
            "sticky": str(sticky),
        }
        self.set_output_safely("layout_result", layout_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        row_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0")
        col_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")
        rowspan_var = variable_map.get(self.input_sockets[3].get("connected_to"), "1")
        colspan_var = variable_map.get(self.input_sockets[4].get("connected_to"), "1")
        sticky_var = variable_map.get(self.input_sockets[5].get("connected_to"), "\"nsew\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Grid layout")
        code_lines.append(f"{indent}{output_var} = {widget_var}")
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(
            f"{indent}    {output_var}.grid(row=int({row_var}), column=int({col_var}), rowspan=int({rowspan_var}), columnspan=int({colspan_var}), sticky=str({sticky_var}))"
        )
        return "\n".join(code_lines)


class GuiPlaceLayoutNode(Node):
    """Absolute positioning layout."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 150, title="GUI Place Layout")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_input("x", [IntType()])
        self.add_input("y", [IntType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("layout_result", [DictType()])
        self.display_value = "Place Layout"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec, x_pos, y_pos, width, height = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[{}, 0, 0, 100, 30]
        )
        if error:
            self.values["layout_result"] = error
            return

        layout_spec = {
            "type": "place_layout",
            "widget": widget_spec,
            "x": int(x_pos),
            "y": int(y_pos),
            "width": int(width),
            "height": int(height),
        }
        self.set_output_safely("layout_result", layout_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        x_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0")
        y_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")
        width_var = variable_map.get(self.input_sockets[3].get("connected_to"), "100")
        height_var = variable_map.get(self.input_sockets[4].get("connected_to"), "30")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Absolute positioning")
        code_lines.append(f"{indent}{output_var} = {widget_var}")
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(
            f"{indent}    {output_var}.place(x=int({x_var}), y=int({y_var}), width=int({width_var}), height=int({height_var}))"
        )
        return "\n".join(code_lines)


# ===== Phase 2: Data Display & Binding =====

class GuiListboxNode(Node):
    """Selectable list widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="GUI Listbox")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("items", [AnyType()])
        self.add_input("multi_select", [BoolType()])
        self.add_input("height", [IntType()])
        self.add_output("widget", [DictType()])
        self.display_value = "Listbox"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, items, multi_select, height = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, [], False, 10]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        if not isinstance(items, list):
            items = [str(items)]

        widget_spec = {
            "type": "listbox",
            "parent": parent_spec,
            "items": items,
            "multi_select": bool(multi_select),
            "height": int(height),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        items_var = variable_map.get(self.input_sockets[1].get("connected_to"), "[]")
        multi_var = variable_map.get(self.input_sockets[2].get("connected_to"), "False")
        height_var = variable_map.get(self.input_sockets[3].get("connected_to"), "10")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# GUI listbox")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}selectmode = tk.MULTIPLE if bool({multi_var}) else tk.SINGLE"
        )
        code_lines.append(
            f"{indent}{output_var} = tk.Listbox({parent_name}, height=int({height_var}), selectmode=selectmode)"
        )
        code_lines.append(f"{indent}for item in {items_var}:")
        code_lines.append(f"{indent}    {output_var}.insert(tk.END, str(item))")
        code_lines.append(f"{indent}{output_var}.pack(fill='both', expand=True, padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiDataTableNode(Node):
    """Tabular data display widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="GUI DataTable")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("data", [AnyType()])
        self.add_input("headers", [AnyType()])
        self.add_input("height", [IntType()])
        self.add_output("widget", [DictType()])
        self.display_value = "DataTable"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, data, headers, height = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, [], [], 10]
        )
        if error:
            self.values["widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["widget"] = create_error_value("tkinter not available", self)
            return

        if not isinstance(data, list):
            data = []
        if not isinstance(headers, list):
            headers = []

        widget_spec = {
            "type": "datatable",
            "parent": parent_spec,
            "data": data,
            "headers": headers,
            "height": int(height),
        }
        self.set_output_safely("widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        data_var = variable_map.get(self.input_sockets[1].get("connected_to"), "[]")
        headers_var = variable_map.get(self.input_sockets[2].get("connected_to"), "[]")
        height_var = variable_map.get(self.input_sockets[3].get("connected_to"), "10")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import ttk")
        code_lines.append(f"{indent}# GUI data table")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}headers_list = list({headers_var}) if {headers_var} else []")
        code_lines.append(
            f"{indent}{output_var} = ttk.Treeview({parent_name}, columns=tuple(headers_list), height=int({height_var}), show='headings')"
        )
        code_lines.append(f"{indent}for col in headers_list:")
        code_lines.append(f"{indent}    {output_var}.heading(col, text=str(col))")
        code_lines.append(f"{indent}    {output_var}.column(col, width=80)")
        code_lines.append(f"{indent}for row in {data_var}:")
        code_lines.append(f"{indent}    {output_var}.insert('', 'end', values=tuple(row))")
        code_lines.append(f"{indent}{output_var}.pack(fill='both', expand=True, padx=8, pady=4)")
        return "\n".join(code_lines)


class GuiBindVariableNode(Node):
    """Two-way data binding."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 110, title="GUI Bind Variable")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_input("initial_value", [AnyType()])
        self.add_output("bound_variable", [StringType()])
        self.display_value = "Data Binding"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec, initial_value = self.get_inputs_safely(
            0, 1, defaults=[{}, ""]
        )
        if error:
            self.values["bound_variable"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["bound_variable"] = create_error_value("tkinter not available", self)
            return

        bound_var = f"var_{self.id}"
        self.set_output_safely("bound_variable", bound_var, StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        initial_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        var_name = f"var_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Data binding")
        code_lines.append(f"{indent}{var_name} = tk.StringVar(value=str({initial_var}))")
        code_lines.append(f"{indent}if {widget_var} is not None:")
        code_lines.append(f"{indent}    try:")
        code_lines.append(f"{indent}        {widget_var}.config(textvariable={var_name})")
        code_lines.append(f"{indent}    except Exception:")
        code_lines.append(f"{indent}        pass")
        code_lines.append(f"{indent}{output_var} = {var_name}")
        return "\n".join(code_lines)


# ===== Phase 2: Form Management =====

class GuiFormNode(Node):
    """Create form from field specifications."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI Form")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("title", [StringType()])
        self.add_input("fields", [AnyType()])
        self.add_output("form_widget", [DictType()])
        self.display_value = "Form"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, title, fields = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "Form", []]
        )
        if error:
            self.values["form_widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["form_widget"] = create_error_value("tkinter not available", self)
            return

        if not isinstance(fields, list):
            fields = []

        form_spec = {
            "type": "form",
            "parent": parent_spec,
            "title": str(title),
            "fields": fields,
        }
        self.set_output_safely("form_widget", form_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        title_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Form\"")
        fields_var = variable_map.get(self.input_sockets[2].get("connected_to"), "[]")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        form_frame = f"form_frame_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Form creation")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{form_frame} = tk.Frame({parent_name})")
        code_lines.append(f"{indent}{form_frame}.pack(padx=8, pady=8)")
        code_lines.append(f"{indent}form_fields = {{}}")
        code_lines.append(f"{indent}for i, field in enumerate({fields_var}):")
        code_lines.append(f"{indent}    label = tk.Label({form_frame}, text=str(field.get('name', 'Field')))")
        code_lines.append(f"{indent}    label.grid(row=i, column=0, sticky='w', padx=4, pady=4)")
        code_lines.append(f"{indent}    entry = tk.Entry({form_frame}, width=30)")
        code_lines.append(f"{indent}    entry.grid(row=i, column=1, padx=4, pady=4)")
        code_lines.append(f"{indent}    form_fields[str(field.get('name', 'field'))] = entry")
        code_lines.append(f"{indent}{output_var} = {form_frame}")
        return "\n".join(code_lines)


class GuiNotebookNode(Node):
    """Tabbed interface widget."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI Notebook")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("tabs", [AnyType()])
        self.add_output("notebook_widget", [DictType()])
        self.display_value = "Notebook"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, tabs = self.get_inputs_safely(
            0, 1, defaults=[None, []]
        )
        if error:
            self.values["notebook_widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["notebook_widget"] = create_error_value("tkinter not available", self)
            return

        if not isinstance(tabs, list):
            tabs = []

        widget_spec = {
            "type": "notebook",
            "parent": parent_spec,
            "tabs": tabs,
        }
        self.set_output_safely("notebook_widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        tabs_var = variable_map.get(self.input_sockets[1].get("connected_to"), "[]")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter import ttk")
        code_lines.append(f"{indent}# Tabbed interface")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(f"{indent}{output_var} = ttk.Notebook({parent_name})")
        code_lines.append(f"{indent}for i, tab in enumerate({tabs_var}):")
        code_lines.append(f"{indent}    frame = tk.Frame({output_var})")
        code_lines.append(f"{indent}    {output_var}.add(frame, text=str(tab.get('name', f'Tab {{i}}')))")
        code_lines.append(f"{indent}{output_var}.pack(fill='both', expand=True, padx=4, pady=4)")
        return "\n".join(code_lines)


# ===== Phase 3: Canvas & Graphics =====

class GuiCanvasNode(Node):
    """Drawing surface for custom graphics."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="GUI Canvas")
        self.add_input("parent", [DictType(), AnyType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("background", [StringType()])
        self.add_output("canvas_widget", [DictType()])
        self.display_value = "Canvas"
        self._update_socket_positions()

    def compute(self):
        error, parent_spec, width, height, background = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, 400, 300, "white"]
        )
        if error:
            self.values["canvas_widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["canvas_widget"] = create_error_value("tkinter not available", self)
            return

        widget_spec = {
            "type": "canvas",
            "parent": parent_spec,
            "width": int(width),
            "height": int(height),
            "background": str(background),
        }
        self.set_output_safely("canvas_widget", widget_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        width_var = variable_map.get(self.input_sockets[1].get("connected_to"), "400")
        height_var = variable_map.get(self.input_sockets[2].get("connected_to"), "300")
        bg_var = variable_map.get(self.input_sockets[3].get("connected_to"), "\"white\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        parent_name = f"parent_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Canvas drawing surface")
        code_lines.append(
            f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
        )
        code_lines.append(
            f"{indent}{output_var} = tk.Canvas({parent_name}, width=int({width_var}), height=int({height_var}), bg=str({bg_var}))"
        )
        code_lines.append(f"{indent}{output_var}.pack(padx=8, pady=8)")
        return "\n".join(code_lines)


class GuiCanvasDrawNode(Node):
    """Draw shapes on canvas."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 150, title="GUI Canvas Draw")
        self.add_input("canvas", [DictType(), AnyType()])
        self.add_input("shape_type", [StringType()])
        self.add_input("coords", [AnyType()])
        self.add_input("fill_color", [StringType()])
        self.add_input("outline_color", [StringType()])
        self.add_output("canvas_result", [DictType()])
        self.display_value = "Draw Shape"
        self._update_socket_positions()

    def compute(self):
        error, canvas_spec, shape_type, coords, fill_color, outline_color = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[{}, "rect", [10, 10, 100, 100], "blue", "black"]
        )
        if error:
            self.values["canvas_result"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["canvas_result"] = create_error_value("tkinter not available", self)
            return

        shape_str = str(shape_type).lower()
        if shape_str not in ("line", "rect", "circle", "polygon", "text"):
            shape_str = "rect"

        result_spec = {
            "type": "canvas_draw",
            "canvas": canvas_spec,
            "shape_type": shape_str,
            "coords": coords if isinstance(coords, list) else [coords],
            "fill_color": str(fill_color),
            "outline_color": str(outline_color),
        }
        self.set_output_safely("canvas_result", result_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        canvas_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        shape_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"rect\"")
        coords_var = variable_map.get(self.input_sockets[2].get("connected_to"), "[10, 10, 100, 100]")
        fill_var = variable_map.get(self.input_sockets[3].get("connected_to"), "\"blue\"")
        outline_var = variable_map.get(self.input_sockets[4].get("connected_to"), "\"black\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Draw on canvas")
        code_lines.append(f"{indent}{output_var} = {canvas_var}")
        code_lines.append(f"{indent}if {output_var} is not None:")
        code_lines.append(f"{indent}    shape = str({shape_var}).lower()")
        code_lines.append(f"{indent}    coords = {coords_var} if isinstance({coords_var}, list) else [{coords_var}]")
        code_lines.append(f"{indent}    if shape == 'line':")
        code_lines.append(f"{indent}        {output_var}.create_line(*coords, fill=str({fill_var}), width=2)")
        code_lines.append(f"{indent}    elif shape == 'circle':")
        code_lines.append(f"{indent}        {output_var}.create_oval(*coords, fill=str({fill_var}), outline=str({outline_var}))")
        code_lines.append(f"{indent}    elif shape == 'polygon':")
        code_lines.append(f"{indent}        {output_var}.create_polygon(*coords, fill=str({fill_var}), outline=str({outline_var}))")
        code_lines.append(f"{indent}    else:")
        code_lines.append(f"{indent}        {output_var}.create_rectangle(*coords, fill=str({fill_var}), outline=str({outline_var}))")
        return "\n".join(code_lines)


class GuiCanvasImageNode(Node):
    """Display image on canvas."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="GUI Canvas Image")
        self.add_input("canvas", [DictType(), AnyType()])
        self.add_input("image_path", [StringType()])
        self.add_input("x", [IntType()])
        self.add_input("y", [IntType()])
        self.add_output("canvas_result", [DictType()])
        self.display_value = "Canvas Image"
        self._update_socket_positions()

    def compute(self):
        error, canvas_spec, image_path, x_pos, y_pos = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[{}, "", 0, 0]
        )
        if error:
            self.values["canvas_result"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["canvas_result"] = create_error_value("tkinter not available", self)
            return

        result_spec = {
            "type": "canvas_image",
            "canvas": canvas_spec,
            "image_path": str(image_path),
            "x": int(x_pos),
            "y": int(y_pos),
        }
        self.set_output_safely("canvas_result", result_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        canvas_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        path_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")
        x_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")
        y_var = variable_map.get(self.input_sockets[3].get("connected_to"), "0")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        img_var = f"img_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Display image on canvas")
        code_lines.append(f"{indent}{output_var} = {canvas_var}")
        code_lines.append(f"{indent}if {output_var} is not None and str({path_var}):")
        code_lines.append(f"{indent}    try:")
        code_lines.append(f"{indent}        from PIL import Image")
        code_lines.append(f"{indent}        {img_var} = Image.open(str({path_var}))")
        code_lines.append(f"{indent}        photo = tk.PhotoImage(file=str({path_var}))")
        code_lines.append(f"{indent}        {output_var}.create_image(int({x_var}), int({y_var}), image=photo)")
        code_lines.append(f"{indent}    except Exception as e:")
        code_lines.append(f"{indent}        pass")
        return "\n".join(code_lines)


# ===== Phase 3: Event Handling =====

class GuiKeyboardInputNode(Node):
    """Capture keyboard input events."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 110, title="GUI Keyboard Input")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_output("last_key", [StringType()])
        self.display_value = "Keyboard Input"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["last_key"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["last_key"] = create_error_value("tkinter not available", self)
            return

        self.set_output_safely("last_key", "", StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        key_var = f"key_pressed_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Keyboard input handler")
        code_lines.append(f"{indent}{key_var} = ''")
        code_lines.append(f"{indent}def on_key(event):")
        code_lines.append(f"{indent}    global {key_var}")
        code_lines.append(f"{indent}    {key_var} = event.char")
        code_lines.append(f"{indent}if {widget_var} is not None:")
        code_lines.append(f"{indent}    {widget_var}.bind('<Key>', on_key)")
        code_lines.append(f"{indent}{output_var} = {key_var}")
        return "\n".join(code_lines)


class GuiMouseInputNode(Node):
    """Capture mouse input events."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 110, title="GUI Mouse Input")
        self.add_input("widget", [DictType(), AnyType()])
        self.add_output("mouse_position", [AnyType()])
        self.display_value = "Mouse Input"
        self._update_socket_positions()

    def compute(self):
        error, widget_spec = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["mouse_position"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["mouse_position"] = create_error_value("tkinter not available", self)
            return

        self.set_output_safely("mouse_position", [0, 0], AnyType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        pos_var = f"mouse_pos_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Mouse input handler")
        code_lines.append(f"{indent}{pos_var} = [0, 0]")
        code_lines.append(f"{indent}def on_motion(event):")
        code_lines.append(f"{indent}    global {pos_var}")
        code_lines.append(f"{indent}    {pos_var} = [event.x, event.y]")
        code_lines.append(f"{indent}if {widget_var} is not None:")
        code_lines.append(f"{indent}    {widget_var}.bind('<Motion>', on_motion)")
        code_lines.append(f"{indent}{output_var} = {pos_var}")
        return "\n".join(code_lines)


class GuiTimerNode(Node):
    """Recurring timer callback."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 110, title="GUI Timer")
        self.add_input("window", [DictType(), AnyType()])
        self.add_input("interval_ms", [IntType()])
        self.add_output("timer_result", [StringType()])
        self.display_value = "Timer"
        self._update_socket_positions()

    def compute(self):
        error, window_spec, interval_ms = self.get_inputs_safely(
            0, 1, defaults=[{}, 1000]
        )
        if error:
            self.values["timer_result"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["timer_result"] = create_error_value("tkinter not available", self)
            return

        timer_id = f"timer_{self.id}"
        self.set_output_safely("timer_result", timer_id, StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        window_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        interval_var = variable_map.get(self.input_sockets[1].get("connected_to"), "1000")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        callback_var = f"timer_callback_{self.id}"
        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Timer setup")
        code_lines.append(f"{indent}def {callback_var}():")
        code_lines.append(f"{indent}    # Your timer code here")
        code_lines.append(f"{indent}    if {window_var} is not None:")
        code_lines.append(f"{indent}        {window_var}.after(int({interval_var}), {callback_var})")
        code_lines.append(f"{indent}if {window_var} is not None:")
        code_lines.append(f"{indent}    {window_var}.after(int({interval_var}), {callback_var})")
        code_lines.append(f"{indent}{output_var} = 'timer_active'")
        return "\n".join(code_lines)


# ===== Phase 3: Theming & Dialogs =====

class GuiThemeNode(Node):
    """Apply theme to application."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="GUI Theme")
        self.add_input("theme_name", [StringType()])
        self.add_input("accent_color", [StringType()])
        self.add_output("theme_spec", [DictType()])
        self.display_value = "Theme"
        self._update_socket_positions()

    def compute(self):
        error, theme_name, accent_color = self.get_inputs_safely(
            0, 1, defaults=["light", "#0078d4"]
        )
        if error:
            self.values["theme_spec"] = error
            return

        theme_str = str(theme_name).lower()
        if theme_str not in ("light", "dark", "system"):
            theme_str = "light"

        if theme_str == "light":
            colors = {
                "bg": "#ffffff",
                "fg": "#000000",
                "accent": str(accent_color),
                "secondary": "#f0f0f0",
            }
        elif theme_str == "dark":
            colors = {
                "bg": "#1e1e1e",
                "fg": "#ffffff",
                "accent": str(accent_color),
                "secondary": "#2d2d2d",
            }
        else:
            colors = {
                "bg": "#ffffff",
                "fg": "#000000",
                "accent": str(accent_color),
                "secondary": "#f0f0f0",
            }

        theme_spec = {
            "type": "theme",
            "theme_name": theme_str,
            "colors": colors,
        }
        self.set_output_safely("theme_spec", theme_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        theme_var = variable_map.get(self.input_sockets[0].get("connected_to"), "\"light\"")
        accent_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"#0078d4\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Apply theme")
        code_lines.append(f"{indent}theme = str({theme_var}).lower()")
        code_lines.append(f"{indent}if theme == 'dark':")
        code_lines.append(f"{indent}    bg_color, fg_color = '#1e1e1e', '#ffffff'")
        code_lines.append(f"{indent}else:")
        code_lines.append(f"{indent}    bg_color, fg_color = '#ffffff', '#000000'")
        code_lines.append(f"{indent}{output_var} = {{'bg': bg_color, 'fg': fg_color, 'accent': str({accent_var})}}")
        return "\n".join(code_lines)


class GuiColorDialogNode(Node):
    """Color picker dialog."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 110, title="GUI Color Dialog")
        self.add_input("initial_color", [StringType()])
        self.add_output("selected_color", [StringType()])
        self.display_value = "Color Picker"
        self._update_socket_positions()

    def compute(self):
        error, initial_color = self.get_inputs_safely(
            0, defaults=["#ffffff"]
        )
        if error:
            self.values["selected_color"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["selected_color"] = create_error_value("tkinter not available", self)
            return

        self.set_output_safely("selected_color", str(initial_color), StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        initial_var = variable_map.get(self.input_sockets[0].get("connected_to"), "\"#ffffff\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}from tkinter.colorchooser import askcolor")
        code_lines.append(f"{indent}# Color picker dialog")
        code_lines.append(f"{indent}color_result = askcolor(color=str({initial_var}))")
        code_lines.append(f"{indent}{output_var} = color_result[1] if color_result[1] else str({initial_var})")
        return "\n".join(code_lines)


# ==========================
# PHASE 1: QUICK WINS NODES
# ==========================


class GuiTooltipNode(Node):
    """Add hover tooltip to a widget with keyboard accessibility."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, title="GUI Tooltip")
        self.add_input("widget", [DictType()])
        self.add_input("tooltip_text", [StringType()])
        self.add_input("delay_ms", [IntType()])
        self.add_input("max_width", [IntType()])
        self.add_output("widget_with_tooltip", [DictType()])
        self.display_value = "Tooltip"
        self._update_socket_positions()

    def compute(self):
        error, widget, tooltip_text, delay_ms, max_width = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, "Tooltip", 500, 300]
        )
        if error:
            self.values["widget_with_tooltip"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available"
            self.values["widget_with_tooltip"] = create_error_value(message, self)
            return

        if widget is None:
            self.values["widget_with_tooltip"] = create_error_value("Widget required", self)
            return

        # Create tooltip spec
        tooltip_spec = {
            "type": "tooltip",
            "widget": widget,
            "text": str(tooltip_text),
            "delay_ms": int(delay_ms) if delay_ms else 500,
            "max_width": int(max_width) if max_width else 300,
        }
        self.display_value = f"Tooltip: {str(tooltip_text)[:20]}"
        self.set_output_safely("widget_with_tooltip", tooltip_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        text_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"Tooltip\"")
        delay_var = variable_map.get(self.input_sockets[2].get("connected_to"), "500")
        max_width_var = variable_map.get(self.input_sockets[3].get("connected_to"), "300")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Tooltip helper class")
        code_lines.append(f"{indent}class ToolTip:")
        code_lines.append(f"{indent}    def __init__(self, widget, text, delay=500, max_width=300):")
        code_lines.append(f"{indent}        self.widget = widget")
        code_lines.append(f"{indent}        self.text = text")
        code_lines.append(f"{indent}        self.delay = delay")
        code_lines.append(f"{indent}        self.max_width = max_width")
        code_lines.append(f"{indent}        self.tip_window = None")
        code_lines.append(f"{indent}        self.schedule_id = None")
        code_lines.append(f"{indent}        widget.bind('<Enter>', self.on_enter)")
        code_lines.append(f"{indent}        widget.bind('<Leave>', self.on_leave)")
        code_lines.append(f"{indent}        widget.bind('<F1>', lambda e: self.show_tip())")
        code_lines.append(f"{indent}    def on_enter(self, event=None):")
        code_lines.append(f"{indent}        self.schedule_id = self.widget.after(self.delay, self.show_tip)")
        code_lines.append(f"{indent}    def on_leave(self, event=None):")
        code_lines.append(f"{indent}        if self.schedule_id:")
        code_lines.append(f"{indent}            self.widget.after_cancel(self.schedule_id)")
        code_lines.append(f"{indent}        self.hide_tip()")
        code_lines.append(f"{indent}    def show_tip(self):")
        code_lines.append(f"{indent}        if self.tip_window:")
        code_lines.append(f"{indent}            return")
        code_lines.append(f"{indent}        x, y, _, _ = self.widget.bbox('insert') if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)")
        code_lines.append(f"{indent}        x += self.widget.winfo_rootx() + 25")
        code_lines.append(f"{indent}        y += self.widget.winfo_rooty() + 25")
        code_lines.append(f"{indent}        self.tip_window = tk.Toplevel(self.widget)")
        code_lines.append(f"{indent}        self.tip_window.wm_overrideredirect(True)")
        code_lines.append(f"{indent}        self.tip_window.wm_geometry(f'+{{x}}+{{y}}')")
        code_lines.append(f"{indent}        label = tk.Label(self.tip_window, text=self.text, background='#ffffe0',")
        code_lines.append(f"{indent}                         relief='solid', borderwidth=1, wraplength=self.max_width)")
        code_lines.append(f"{indent}        label.pack()")
        code_lines.append(f"{indent}    def hide_tip(self):")
        code_lines.append(f"{indent}        if self.tip_window:")
        code_lines.append(f"{indent}            self.tip_window.destroy()")
        code_lines.append(f"{indent}            self.tip_window = None")
        code_lines.append(f"{indent}# Create tooltip")
        code_lines.append(f"{indent}{output_var} = ToolTip({widget_var}, str({text_var}), {delay_var}, {max_width_var})")
        return "\n".join(code_lines)


class GuiMaskedInputNode(Node):
    """Input field with format masking (phone, date, SSN, credit card)."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 140, title="GUI Masked Input")
        self.add_input("parent", [DictType()])
        self.add_input("mask_type", [StringType()])  # phone, date, ssn, credit_card, zip, custom
        self.add_input("placeholder", [StringType()])
        self.add_input("initial_value", [StringType()])
        self.add_output("widget", [DictType()])
        self.add_output("formatted_value", [StringType()])
        self.add_output("raw_value", [StringType()])
        self.display_value = "Masked Input"
        self._update_socket_positions()

    def compute(self):
        error, parent, mask_type, placeholder, initial_value = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, "phone", "Enter value", ""]
        )
        if error:
            self.values["widget"] = error
            self.values["formatted_value"] = error
            self.values["raw_value"] = error
            return

        if not TKINTER_AVAILABLE:
            message = "tkinter not available"
            err = create_error_value(message, self)
            self.values["widget"] = err
            self.values["formatted_value"] = err
            self.values["raw_value"] = err
            return

        if parent is None:
            err = create_error_value("Parent widget required", self)
            self.values["widget"] = err
            self.values["formatted_value"] = err
            self.values["raw_value"] = err
            return

        # Mask patterns
        mask_patterns = {
            "phone": "(###) ###-####",
            "date": "##/##/####",
            "ssn": "###-##-####",
            "credit_card": "#### #### #### ####",
            "zip": "#####",
        }

        mask_pattern = mask_patterns.get(str(mask_type), mask_patterns["phone"])
        
        widget_spec = {
            "type": "masked_entry",
            "parent": parent,
            "mask_type": str(mask_type),
            "mask_pattern": mask_pattern,
            "placeholder": str(placeholder),
            "initial_value": str(initial_value),
        }
        self.display_value = f"{mask_type}"
        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("formatted_value", str(initial_value), StringType())
        self.set_output_safely("raw_value", str(initial_value).replace("-", "").replace("(", "").replace(")", "").replace(" ", ""), StringType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "window")
        mask_type_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"phone\"")
        placeholder_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"Enter value\"")
        initial_var = variable_map.get(self.input_sockets[3].get("connected_to"), "\"\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Masked input field")
        code_lines.append(f"{indent}mask_patterns = {{")
        code_lines.append(f"{indent}    'phone': '(###) ###-####',")
        code_lines.append(f"{indent}    'date': '##/##/####',")
        code_lines.append(f"{indent}    'ssn': '###-##-####',")
        code_lines.append(f"{indent}    'credit_card': '#### #### #### ####',")
        code_lines.append(f"{indent}    'zip': '#####',")
        code_lines.append(f"{indent}}}") 
        code_lines.append(f"{indent}{output_var} = tk.Entry({parent_var}, width=30)")
        code_lines.append(f"{indent}{output_var}.insert(0, str({placeholder_var}))")
        code_lines.append(f"{indent}{output_var}.config(foreground='gray')")
        code_lines.append(f"{indent}def apply_mask(event):")
        code_lines.append(f"{indent}    val = {output_var}.get().replace('-', '').replace('(', '').replace(')', '').replace(' ', '')")
        code_lines.append(f"{indent}    mask = mask_patterns.get(str({mask_type_var}), mask_patterns['phone'])")
        code_lines.append(f"{indent}    formatted = ''")
        code_lines.append(f"{indent}    idx = 0")
        code_lines.append(f"{indent}    for char in mask:")
        code_lines.append(f"{indent}        if char == '#' and idx < len(val):")
        code_lines.append(f"{indent}            formatted += val[idx]")
        code_lines.append(f"{indent}            idx += 1")
        code_lines.append(f"{indent}        elif char != '#':")
        code_lines.append(f"{indent}            formatted += char")
        code_lines.append(f"{indent}    {output_var}.delete(0, tk.END)")
        code_lines.append(f"{indent}    {output_var}.insert(0, formatted)")
        code_lines.append(f"{indent}    {output_var}.config(foreground='black')")
        code_lines.append(f"{indent}{output_var}.bind('<KeyRelease>', apply_mask)")
        return "\n".join(code_lines)


class GuiFormExportNode(Node):
    """Export form data to JSON, CSV, XML, YAML, or SQL."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, title="GUI Form Export")
        self.add_input("form_data", [DictType()])
        self.add_input("export_format", [StringType()])  # json, csv, xml, yaml, sql
        self.add_input("filename", [StringType()])
        self.add_output("exported_data", [StringType()])
        self.add_output("file_saved", [BoolType()])
        self.add_output("export_status", [StringType()])
        self.display_value = "Export"
        self._update_socket_positions()

    def compute(self):
        error, form_data, export_format, filename = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "json", ""]
        )
        if error:
            self.values["exported_data"] = error
            self.values["file_saved"] = error
            self.values["export_status"] = error
            return

        if form_data is None or not isinstance(form_data, dict):
            err = create_error_value("Form data must be a dictionary", self)
            self.values["exported_data"] = err
            self.values["file_saved"] = err
            self.values["export_status"] = err
            return

        import json
        format_str = str(export_format).lower()
        
        try:
            if format_str == "json":
                exported = json.dumps(form_data, indent=2)
            elif format_str == "csv":
                # Simple CSV export
                lines = ["key,value"]
                for k, v in form_data.items():
                    lines.append(f"{k},{v}")
                exported = "\n".join(lines)
            elif format_str == "xml":
                # Simple XML export
                xml_lines = ["<form>"]
                for k, v in form_data.items():
                    xml_lines.append(f"  <{k}>{v}</{k}>")
                xml_lines.append("</form>")
                exported = "\n".join(xml_lines)
            elif format_str == "yaml":
                # Simple YAML export
                yaml_lines = []
                for k, v in form_data.items():
                    yaml_lines.append(f"{k}: {v}")
                exported = "\n".join(yaml_lines)
            elif format_str == "sql":
                # SQL INSERT statement
                keys = list(form_data.keys())
                values = [str(form_data[k]) for k in keys]
                exported = f"INSERT INTO form ({', '.join(keys)}) VALUES ({', '.join([repr(v) for v in values])});"
            else:
                exported = json.dumps(form_data, indent=2)
            
            file_saved = False
            if filename and str(filename).strip():
                try:
                    with open(str(filename), 'w') as f:
                        f.write(exported)
                    file_saved = True
                    status = f"Exported to {filename}"
                except Exception as e:
                    status = f"Export error: {str(e)}"
            else:
                status = "Exported (not saved to file)"
            
            self.display_value = f"{format_str.upper()}"
            self.set_output_safely("exported_data", exported, StringType())
            self.set_output_safely("file_saved", file_saved, BoolType())
            self.set_output_safely("export_status", status, StringType())
            
        except Exception as e:
            err = create_error_value(f"Export error: {str(e)}", self)
            self.values["exported_data"] = err
            self.values["file_saved"] = err
            self.values["export_status"] = err

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        data_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        format_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"json\"")
        filename_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"\"")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = []
        code_lines.append(f"{indent}import json")
        code_lines.append(f"{indent}# Export form data")
        code_lines.append(f"{indent}form_data = {data_var}")
        code_lines.append(f"{indent}export_format = str({format_var}).lower()")
        code_lines.append(f"{indent}if export_format == 'json':")
        code_lines.append(f"{indent}    {output_var} = json.dumps(form_data, indent=2)")
        code_lines.append(f"{indent}elif export_format == 'csv':")
        code_lines.append(f"{indent}    lines = ['key,value']")
        code_lines.append(f"{indent}    for k, v in form_data.items():")
        code_lines.append(f"{indent}        lines.append(f'{{k}},{{v}}')")
        code_lines.append(f"{indent}    {output_var} = '\\n'.join(lines)")
        code_lines.append(f"{indent}elif export_format == 'xml':")
        code_lines.append(f"{indent}    xml_lines = ['<form>']")
        code_lines.append(f"{indent}    for k, v in form_data.items():")
        code_lines.append(f"{indent}        xml_lines.append(f'  <{{k}}>{{v}}</{{k}}>')")
        code_lines.append(f"{indent}    xml_lines.append('</form>')")
        code_lines.append(f"{indent}    {output_var} = '\\n'.join(xml_lines)")
        code_lines.append(f"{indent}elif export_format == 'sql':")
        code_lines.append(f"{indent}    keys = list(form_data.keys())")
        code_lines.append(f"{indent}    values = [str(form_data[k]) for k in keys]")
        code_lines.append(f"{indent}    {output_var} = f\"INSERT INTO form ({{', '.join(keys)}}) VALUES ({{', '.join([repr(v) for v in values])}});\"")
        code_lines.append(f"{indent}else:")
        code_lines.append(f"{indent}    {output_var} = json.dumps(form_data, indent=2)")
        code_lines.append(f"{indent}if str({filename_var}).strip():")
        code_lines.append(f"{indent}    with open(str({filename_var}), 'w') as f:")
        code_lines.append(f"{indent}        f.write({output_var})")
        return "\n".join(code_lines)


class GuiAccessibilityNode(Node):
    """Apply accessibility features to widgets (screen reader labels, keyboard hints, high contrast)."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 140, title="GUI Accessibility")
        self.add_input("widget", [DictType()])
        self.add_input("aria_label", [StringType()])
        self.add_input("keyboard_hint", [StringType()])
        self.add_input("high_contrast", [BoolType()])
        self.add_input("font_size_adjust", [IntType()])
        self.add_output("accessible_widget", [DictType()])
        self.display_value = "A11y"
        self._update_socket_positions()

    def compute(self):
        error, widget, aria_label, keyboard_hint, high_contrast, font_adjust = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[None, "", "Press F1 for help", False, 0]
        )
        if error:
            self.values["accessible_widget"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["accessible_widget"] = create_error_value("tkinter not available", self)
            return

        if widget is None:
            self.values["accessible_widget"] = create_error_value("Widget required", self)
            return

        a11y_spec = {
            "type": "accessible_widget",
            "widget": widget,
            "aria_label": str(aria_label),
            "keyboard_hint": str(keyboard_hint),
            "high_contrast": bool(high_contrast),
            "font_size_adjust": int(font_adjust) if font_adjust else 0,
        }
        self.display_value = "A11y Enhanced"
        self.set_output_safely("accessible_widget", a11y_spec, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        widget_var = variable_map.get(self.input_sockets[0].get("connected_to"), "widget")
        aria_var = variable_map.get(self.input_sockets[1].get("connected_to"), "\"\"")
        hint_var = variable_map.get(self.input_sockets[2].get("connected_to"), "\"Press F1 for help\"")
        contrast_var = variable_map.get(self.input_sockets[3].get("connected_to"), "False")
        font_var = variable_map.get(self.input_sockets[4].get("connected_to"), "0")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Apply accessibility features")
        code_lines.append(f"{indent}{output_var} = {widget_var}")
        code_lines.append(f"{indent}# Store ARIA label (for screen readers - custom implementation needed)")
        code_lines.append(f"{indent}if str({aria_var}):")
        code_lines.append(f"{indent}    {output_var}.aria_label = str({aria_var})")
        code_lines.append(f"{indent}# Keyboard hint")
        code_lines.append(f"{indent}if str({hint_var}):")
        code_lines.append(f"{indent}    {output_var}.bind('<F1>', lambda e: print(f'Help: {{str({hint_var})}}'))")
        code_lines.append(f"{indent}# High contrast mode")
        code_lines.append(f"{indent}if {contrast_var}:")
        code_lines.append(f"{indent}    try:")
        code_lines.append(f"{indent}        {output_var}.configure(bg='black', fg='white')")
        code_lines.append(f"{indent}    except:")
        code_lines.append(f"{indent}        pass")
        code_lines.append(f"{indent}# Font size adjustment")
        code_lines.append(f"{indent}if {font_var} != 0:")
        code_lines.append(f"{indent}    try:")
        code_lines.append(f"{indent}        current_font = {output_var}.cget('font')")
        code_lines.append(f"{indent}        if isinstance(current_font, str):")
        code_lines.append(f"{indent}            {output_var}.configure(font=(current_font, 12 + {font_var}))")
        code_lines.append(f"{indent}    except:")
        code_lines.append(f"{indent}        pass")
        return "\n".join(code_lines)


class GuiAutocompleteEntryNode(Node):
    """Text entry with autocomplete suggestions and fuzzy matching."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 140, title="GUI Autocomplete Entry")
        self.add_input("parent", [DictType()])
        self.add_input("suggestions", [AnyType()])  # Array of strings
        self.add_input("min_chars", [IntType()])
        self.add_input("case_sensitive", [BoolType()])
        self.add_output("widget", [DictType()])
        self.add_output("selected_value", [StringType()])
        self.add_output("matched_suggestions", [AnyType()])
        self.display_value = "Autocomplete"
        self._update_socket_positions()

    def compute(self):
        error, parent, suggestions, min_chars, case_sensitive = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[None, [], 1, False]
        )
        if error:
            self.values["widget"] = error
            self.values["selected_value"] = error
            self.values["matched_suggestions"] = error
            return

        if not TKINTER_AVAILABLE:
            err = create_error_value("tkinter not available", self)
            self.values["widget"] = err
            self.values["selected_value"] = err
            self.values["matched_suggestions"] = err
            return

        if parent is None:
            err = create_error_value("Parent widget required", self)
            self.values["widget"] = err
            self.values["selected_value"] = err
            self.values["matched_suggestions"] = err
            return

        # Convert suggestions to list if needed
        if not isinstance(suggestions, list):
            suggestions = []

        widget_spec = {
            "type": "autocomplete_entry",
            "parent": parent,
            "suggestions": suggestions,
            "min_chars": int(min_chars) if min_chars else 1,
            "case_sensitive": bool(case_sensitive),
        }
        self.display_value = "Autocomplete"
        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("selected_value", "", StringType())
        self.set_output_safely("matched_suggestions", [], AnyType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "window")
        suggestions_var = variable_map.get(self.input_sockets[1].get("connected_to"), "[]")
        min_chars_var = variable_map.get(self.input_sockets[2].get("connected_to"), "1")
        case_var = variable_map.get(self.input_sockets[3].get("connected_to"), "False")

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Autocomplete entry")
        code_lines.append(f"{indent}class AutocompleteEntry(tk.Entry):")
        code_lines.append(f"{indent}    def __init__(self, parent, suggestions, min_chars=1, case_sensitive=False):")
        code_lines.append(f"{indent}        super().__init__(parent, width=30)")
        code_lines.append(f"{indent}        self.suggestions = suggestions")
        code_lines.append(f"{indent}        self.min_chars = min_chars")
        code_lines.append(f"{indent}        self.case_sensitive = case_sensitive")
        code_lines.append(f"{indent}        self.listbox = None")
        code_lines.append(f"{indent}        self.bind('<KeyRelease>', self.on_key_release)")
        code_lines.append(f"{indent}        self.bind('<Down>', self.on_down)")
        code_lines.append(f"{indent}        self.bind('<Up>', self.on_up)")
        code_lines.append(f"{indent}        self.bind('<Return>', self.on_select)")
        code_lines.append(f"{indent}    def on_key_release(self, event):")
        code_lines.append(f"{indent}        if event.keysym in ('Down', 'Up', 'Return'):")
        code_lines.append(f"{indent}            return")
        code_lines.append(f"{indent}        value = self.get()")
        code_lines.append(f"{indent}        if len(value) < self.min_chars:")
        code_lines.append(f"{indent}            self.hide_suggestions()")
        code_lines.append(f"{indent}            return")
        code_lines.append(f"{indent}        matches = [s for s in self.suggestions if (value.lower() in s.lower() if not self.case_sensitive else value in s)]")
        code_lines.append(f"{indent}        if matches:")
        code_lines.append(f"{indent}            self.show_suggestions(matches)")
        code_lines.append(f"{indent}        else:")
        code_lines.append(f"{indent}            self.hide_suggestions()")
        code_lines.append(f"{indent}    def show_suggestions(self, matches):")
        code_lines.append(f"{indent}        if self.listbox:")
        code_lines.append(f"{indent}            self.listbox.destroy()")
        code_lines.append(f"{indent}        self.listbox = tk.Listbox(self.master, height=min(len(matches), 5))")
        code_lines.append(f"{indent}        for match in matches:")
        code_lines.append(f"{indent}            self.listbox.insert(tk.END, match)")
        code_lines.append(f"{indent}        self.listbox.place(x=self.winfo_x(), y=self.winfo_y() + self.winfo_height())")
        code_lines.append(f"{indent}    def hide_suggestions(self):")
        code_lines.append(f"{indent}        if self.listbox:")
        code_lines.append(f"{indent}            self.listbox.destroy()")
        code_lines.append(f"{indent}            self.listbox = None")
        code_lines.append(f"{indent}    def on_down(self, event):")
        code_lines.append(f"{indent}        if self.listbox:")
        code_lines.append(f"{indent}            try:")
        code_lines.append(f"{indent}                current = self.listbox.curselection()[0] if self.listbox.curselection() else -1")
        code_lines.append(f"{indent}                self.listbox.selection_clear(0, tk.END)")
        code_lines.append(f"{indent}                self.listbox.selection_set((current + 1) % self.listbox.size())")
        code_lines.append(f"{indent}            except:")
        code_lines.append(f"{indent}                pass")
        code_lines.append(f"{indent}    def on_up(self, event):")
        code_lines.append(f"{indent}        if self.listbox:")
        code_lines.append(f"{indent}            try:")
        code_lines.append(f"{indent}                current = self.listbox.curselection()[0] if self.listbox.curselection() else 0")
        code_lines.append(f"{indent}                self.listbox.selection_clear(0, tk.END)")
        code_lines.append(f"{indent}                self.listbox.selection_set((current - 1) % self.listbox.size())")
        code_lines.append(f"{indent}            except:")
        code_lines.append(f"{indent}                pass")
        code_lines.append(f"{indent}    def on_select(self, event):")
        code_lines.append(f"{indent}        if self.listbox and self.listbox.curselection():")
        code_lines.append(f"{indent}            self.delete(0, tk.END)")
        code_lines.append(f"{indent}            self.insert(0, self.listbox.get(self.listbox.curselection()[0]))")
        code_lines.append(f"{indent}            self.hide_suggestions()")
        code_lines.append(f"{indent}{output_var} = AutocompleteEntry({parent_var}, {suggestions_var}, {min_chars_var}, {case_var})")
        return "\n".join(code_lines)


class GuiFormValidatorAdvancedNode(Node):
    """Advanced form validator with cross-field validation, async checks, and custom rules."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 140, title="Form Validator Advanced")
        self.add_input("form_data", [DictType()])
        self.add_input("validation_rules", [DictType()])
        self.add_input("async_validators", [DictType()])
        self.add_output("validated_data", [DictType()])
        self.add_output("errors", [DictType()])
        self.add_output("is_valid", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, form_data, validation_rules = self.get_inputs_safely(0, 1, defaults=[{}, {}])
        if error:
            self.set_output_safely("validated_data", {}, DictType())
            self.set_output_safely("errors", {}, DictType())
            self.set_output_safely("is_valid", False, BoolType())
            return

        async_validators = self._get_input_value(2)
        async_validators = async_validators.value if async_validators and not async_validators.is_error() else {}

        errors = {}
        
        # Field-level validation
        for field, rules in validation_rules.items():
            if field == "cross_field":  # Skip cross_field, handled separately
                continue
            if field not in form_data:
                if rules.get("required", False):
                    errors[field] = f"{field} is required"
                continue
            
            value = form_data[field]
            
            # Type validation
            if "type" in rules:
                expected_type = rules["type"]
                if expected_type == "int" and not isinstance(value, int):
                    errors[field] = f"{field} must be an integer"
                elif expected_type == "float" and not isinstance(value, (int, float)):
                    errors[field] = f"{field} must be a number"
                elif expected_type == "string" and not isinstance(value, str):
                    errors[field] = f"{field} must be a string"
            
            # Min/max validation
            if "min" in rules and isinstance(value, (int, float)) and value < rules["min"]:
                errors[field] = f"{field} must be >= {rules['min']}"
            if "max" in rules and isinstance(value, (int, float)) and value > rules["max"]:
                errors[field] = f"{field} must be <= {rules['max']}"
            
            # Length validation
            if "minLength" in rules and isinstance(value, str) and len(value) < rules["minLength"]:
                errors[field] = f"{field} must be at least {rules['minLength']} characters"
            if "maxLength" in rules and isinstance(value, str) and len(value) > rules["maxLength"]:
                errors[field] = f"{field} must be at most {rules['maxLength']} characters"
            
            # Pattern validation
            if "pattern" in rules and isinstance(value, str):
                import re
                if not re.match(rules["pattern"], value):
                    errors[field] = f"{field} format is invalid"
            
            # Custom validator
            if "custom" in rules:
                custom_error = rules["custom"](value, form_data)
                if custom_error:
                    errors[field] = custom_error

        # Cross-field validation
        if "cross_field" in validation_rules:
            for rule in validation_rules["cross_field"]:
                field1, field2, comparison = rule["field1"], rule["field2"], rule["comparison"]
                if field1 in form_data and field2 in form_data:
                    val1, val2 = form_data[field1], form_data[field2]
                    if comparison == "equals" and val1 != val2:
                        errors[field2] = f"{field2} must match {field1}"
                    elif comparison == "greater" and val1 <= val2:
                        errors[field2] = f"{field2} must be greater than {field1}"
                    elif comparison == "less" and val1 >= val2:
                        errors[field2] = f"{field2} must be less than {field1}"

        is_valid = len(errors) == 0

        self.set_output_safely("validated_data", form_data if is_valid else {}, DictType())
        self.set_output_safely("errors", errors, DictType())
        self.set_output_safely("is_valid", is_valid, BoolType())
        
        self.display_value = f"Valid: {is_valid}, Errors: {len(errors)}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        data_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        rules_var = variable_map.get(self.input_sockets[1].get("connected_to"), "{}")
        
        output_data = self.get_code_variable_name() + "_data"
        output_errors = self.get_code_variable_name() + "_errors"
        output_valid = self.get_code_variable_name() + "_valid"
        variable_map[id(self)] = output_data
        
        code_lines = []
        code_lines.append(f"{indent}import re")
        code_lines.append(f"{indent}# Advanced form validation")
        code_lines.append(f"{indent}form_data = {data_var}")
        code_lines.append(f"{indent}validation_rules = {rules_var}")
        code_lines.append(f"{indent}{output_errors} = {{}}")
        code_lines.append(f"{indent}for field, rules in validation_rules.items():")
        code_lines.append(f"{indent}    if field == 'cross_field': continue")
        code_lines.append(f"{indent}    if field not in form_data:")
        code_lines.append(f"{indent}        if rules.get('required', False):")
        code_lines.append(f"{indent}            {output_errors}[field] = f'{{field}} is required'")
        code_lines.append(f"{indent}        continue")
        code_lines.append(f"{indent}    value = form_data[field]")
        code_lines.append(f"{indent}    if 'pattern' in rules and isinstance(value, str):")
        code_lines.append(f"{indent}        if not re.match(rules['pattern'], value):")
        code_lines.append(f"{indent}            {output_errors}[field] = f'{{field}} format is invalid'")
        code_lines.append(f"{indent}{output_valid} = len({output_errors}) == 0")
        code_lines.append(f"{indent}{output_data} = form_data if {output_valid} else {{}}")
        return "\n".join(code_lines)


class GuiFormStepperNode(Node):
    """Multi-step form wizard with progress indicator."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 140, title="Form Stepper")
        self.add_input("parent_widget", [DictType()])
        self.add_input("steps", [ArrayType()])  # List of step names
        self.add_input("current_step", [IntType()])
        self.add_input("show_progress", [BoolType()])
        self.add_output("widget", [DictType()])
        self.add_output("step_name", [StringType()])
        self.add_output("can_go_back", [BoolType()])
        self.add_output("can_go_next", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, steps, current_step = self.get_inputs_safely(0, 1, 2, defaults=[{}, [], 0])
        if error:
            self.set_output_safely("widget", {}, DictType())
            self.set_output_safely("step_name", "", StringType())
            self.set_output_safely("can_go_back", False, BoolType())
            self.set_output_safely("can_go_next", False, BoolType())
            return

        show_progress = self._get_input_value(3)
        show_progress = show_progress.value if show_progress and not show_progress.is_error() else True

        if not steps:
            steps = ["Step 1"]
        
        current_step = max(0, min(current_step, len(steps) - 1))
        step_name = steps[current_step] if current_step < len(steps) else ""
        
        can_go_back = current_step > 0
        can_go_next = current_step < len(steps) - 1

        widget_spec = {
            "type": "form_stepper",
            "parent": parent_widget,
            "steps": steps,
            "current_step": current_step,
            "show_progress": show_progress,
            "total_steps": len(steps),
        }

        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("step_name", step_name, StringType())
        self.set_output_safely("can_go_back", can_go_back, BoolType())
        self.set_output_safely("can_go_next", can_go_next, BoolType())
        
        self.display_value = f"Step {current_step + 1}/{len(steps)}: {step_name}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        steps_var = variable_map.get(self.input_sockets[1].get("connected_to"), "['Step 1']")
        current_var = variable_map.get(self.input_sockets[2].get("connected_to"), "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Form stepper widget")
        code_lines.append(f"{indent}{output_var} = tk.Frame({parent_var})")
        code_lines.append(f"{indent}steps = {steps_var}")
        code_lines.append(f"{indent}current_step = {current_var}")
        code_lines.append(f"{indent}# Progress indicator")
        code_lines.append(f"{indent}progress_frame = tk.Frame({output_var})")
        code_lines.append(f"{indent}progress_frame.pack(fill='x', padx=10, pady=5)")
        code_lines.append(f"{indent}for i, step in enumerate(steps):")
        code_lines.append(f"{indent}    color = 'green' if i < current_step else ('blue' if i == current_step else 'gray')")
        code_lines.append(f"{indent}    lbl = tk.Label(progress_frame, text=step, bg=color, fg='white', padx=5, pady=2)")
        code_lines.append(f"{indent}    lbl.pack(side='left', expand=True, fill='x', padx=2)")
        code_lines.append(f"{indent}# Navigation buttons")
        code_lines.append(f"{indent}nav_frame = tk.Frame({output_var})")
        code_lines.append(f"{indent}nav_frame.pack(fill='x', padx=10, pady=5)")
        code_lines.append(f"{indent}back_btn = tk.Button(nav_frame, text='← Back', state='normal' if current_step > 0 else 'disabled')")
        code_lines.append(f"{indent}back_btn.pack(side='left')")
        code_lines.append(f"{indent}next_btn = tk.Button(nav_frame, text='Next →', state='normal' if current_step < len(steps)-1 else 'disabled')")
        code_lines.append(f"{indent}next_btn.pack(side='right')")
        return "\n".join(code_lines)


class GuiFormHistoryNode(Node):
    """Form state history with undo/redo functionality."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 140, title="Form History")
        self.add_input("form_data", [DictType()])
        self.add_input("action", [StringType()])  # "push", "undo", "redo", "clear"
        self.add_input("max_history", [IntType()])
        self.add_output("current_state", [DictType()])
        self.add_output("can_undo", [BoolType()])
        self.add_output("can_redo", [BoolType()])
        self.add_output("history_size", [IntType()])
        self._update_socket_positions()
        
        # Internal state (would be persistent in real implementation)
        self.history_stack = []
        self.current_index = -1

    def compute(self):
        error, form_data, action = self.get_inputs_safely(0, 1, defaults=[{}, "push"])
        if error:
            self.set_output_safely("current_state", {}, DictType())
            self.set_output_safely("can_undo", False, BoolType())
            self.set_output_safely("can_redo", False, BoolType())
            self.set_output_safely("history_size", 0, IntType())
            return

        max_history = self._get_input_value(2)
        max_history = max_history.value if max_history and not max_history.is_error() else 50

        action = action.lower()
        
        if action == "push":
            # Add new state to history
            if self.current_index < len(self.history_stack) - 1:
                # Remove any states after current index (redo stack)
                self.history_stack = self.history_stack[:self.current_index + 1]
            
            self.history_stack.append(dict(form_data))
            self.current_index = len(self.history_stack) - 1
            
            # Limit history size
            if len(self.history_stack) > max_history:
                self.history_stack.pop(0)
                self.current_index -= 1
        
        elif action == "undo":
            if self.current_index > 0:
                self.current_index -= 1
        
        elif action == "redo":
            if self.current_index < len(self.history_stack) - 1:
                self.current_index += 1
        
        elif action == "clear":
            self.history_stack = []
            self.current_index = -1

        current_state = self.history_stack[self.current_index] if self.current_index >= 0 else {}
        can_undo = self.current_index > 0
        can_redo = self.current_index < len(self.history_stack) - 1
        
        self.set_output_safely("current_state", current_state, DictType())
        self.set_output_safely("can_undo", can_undo, BoolType())
        self.set_output_safely("can_redo", can_redo, BoolType())
        self.set_output_safely("history_size", len(self.history_stack), IntType())
        
        self.display_value = f"History: {self.current_index + 1}/{len(self.history_stack)}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        data_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        action_var = variable_map.get(self.input_sockets[1].get("connected_to"), "'push'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        code_lines = []
        code_lines.append(f"{indent}# Form history management")
        code_lines.append(f"{indent}if not hasattr({self.__class__.__name__}, '_history_stack'):")
        code_lines.append(f"{indent}    {self.__class__.__name__}._history_stack = []")
        code_lines.append(f"{indent}    {self.__class__.__name__}._current_index = -1")
        code_lines.append(f"{indent}action = str({action_var}).lower()")
        code_lines.append(f"{indent}if action == 'push':")
        code_lines.append(f"{indent}    {self.__class__.__name__}._history_stack = {self.__class__.__name__}._history_stack[:{self.__class__.__name__}._current_index + 1]")
        code_lines.append(f"{indent}    {self.__class__.__name__}._history_stack.append(dict({data_var}))")
        code_lines.append(f"{indent}    {self.__class__.__name__}._current_index = len({self.__class__.__name__}._history_stack) - 1")
        code_lines.append(f"{indent}elif action == 'undo' and {self.__class__.__name__}._current_index > 0:")
        code_lines.append(f"{indent}    {self.__class__.__name__}._current_index -= 1")
        code_lines.append(f"{indent}elif action == 'redo' and {self.__class__.__name__}._current_index < len({self.__class__.__name__}._history_stack) - 1:")
        code_lines.append(f"{indent}    {self.__class__.__name__}._current_index += 1")
        code_lines.append(f"{indent}{output_var} = {self.__class__.__name__}._history_stack[{self.__class__.__name__}._current_index] if {self.__class__.__name__}._current_index >= 0 else {{}}")
        return "\n".join(code_lines)


class GuiAutoFormNode(Node):
    """Automatically generate form from JSON schema."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="Auto Form")
        self.add_input("parent_widget", [DictType()])
        self.add_input("schema", [DictType()])  # JSON schema defining form structure
        self.add_input("initial_values", [DictType()])
        self.add_output("form_widget", [DictType()])
        self.add_output("form_data", [DictType()])
        self.add_output("field_widgets", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, schema = self.get_inputs_safely(0, 1, defaults=[{}, {}])
        if error:
            self.set_output_safely("form_widget", {}, DictType())
            self.set_output_safely("form_data", {}, DictType())
            self.set_output_safely("field_widgets", {}, DictType())
            return

        initial_values = self._get_input_value(2)
        initial_values = initial_values.value if initial_values and not initial_values.is_error() else {}

        form_data = {}
        field_widgets = {}
        
        # Parse schema and create widget specs
        for field_name, field_spec in schema.items():
            field_type = field_spec.get("type", "string")
            field_label = field_spec.get("label", field_name)
            default_value = initial_values.get(field_name, field_spec.get("default", ""))
            
            widget_type = "entry"  # Default
            widget_config = {"label": field_label}
            
            if field_type == "string":
                if "enum" in field_spec:
                    widget_type = "dropdown"
                    widget_config["options"] = field_spec["enum"]
                elif field_spec.get("multiline", False):
                    widget_type = "text"
                    widget_config["rows"] = field_spec.get("rows", 4)
                else:
                    widget_type = "entry"
            elif field_type == "integer" or field_type == "number":
                widget_type = "spinbox"
                widget_config["min"] = field_spec.get("minimum", 0)
                widget_config["max"] = field_spec.get("maximum", 100)
            elif field_type == "boolean":
                widget_type = "checkbox"
            elif field_type == "array":
                widget_type = "listbox"
                widget_config["items"] = field_spec.get("items", [])
            
            field_widgets[field_name] = {
                "type": widget_type,
                "config": widget_config,
                "value": default_value
            }
            form_data[field_name] = default_value

        form_spec = {
            "type": "auto_form",
            "parent": parent_widget,
            "schema": schema,
            "field_widgets": field_widgets,
        }

        self.set_output_safely("form_widget", form_spec, DictType())
        self.set_output_safely("form_data", form_data, DictType())
        self.set_output_safely("field_widgets", field_widgets, DictType())
        
        self.display_value = f"Auto-form: {len(field_widgets)} fields"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        schema_var = variable_map.get(self.input_sockets[1].get("connected_to"), "{}")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Auto-generate form from schema")
        code_lines.append(f"{indent}{output_var} = tk.Frame({parent_var})")
        code_lines.append(f"{indent}schema = {schema_var}")
        code_lines.append(f"{indent}form_widgets = {{}}")
        code_lines.append(f"{indent}for field_name, field_spec in schema.items():")
        code_lines.append(f"{indent}    field_type = field_spec.get('type', 'string')")
        code_lines.append(f"{indent}    label = tk.Label({output_var}, text=field_spec.get('label', field_name))")
        code_lines.append(f"{indent}    label.pack(anchor='w', padx=5, pady=2)")
        code_lines.append(f"{indent}    if field_type == 'boolean':")
        code_lines.append(f"{indent}        widget = tk.Checkbutton({output_var})")
        code_lines.append(f"{indent}    elif field_type in ['integer', 'number']:")
        code_lines.append(f"{indent}        widget = tk.Spinbox({output_var}, from_=field_spec.get('minimum', 0), to=field_spec.get('maximum', 100))")
        code_lines.append(f"{indent}    elif 'enum' in field_spec:")
        code_lines.append(f"{indent}        widget = tk.OptionMenu({output_var}, tk.StringVar(), *field_spec['enum'])")
        code_lines.append(f"{indent}    else:")
        code_lines.append(f"{indent}        widget = tk.Entry({output_var})")
        code_lines.append(f"{indent}    widget.pack(fill='x', padx=5, pady=2)")
        code_lines.append(f"{indent}    form_widgets[field_name] = widget")
        return "\n".join(code_lines)


class GuiTagInputNode(Node):
    """Multi-tag input widget with add/remove functionality."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, title="Tag Input")
        self.add_input("parent_widget", [DictType()])
        self.add_input("initial_tags", [ArrayType()])
        self.add_input("suggestions", [ArrayType()])
        self.add_input("max_tags", [IntType()])
        self.add_output("widget", [DictType()])
        self.add_output("tags", [ArrayType()])
        self.add_output("tag_count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.set_output_safely("widget", {}, DictType())
            self.set_output_safely("tags", [], ArrayType())
            self.set_output_safely("tag_count", 0, IntType())
            return

        initial_tags = self._get_input_value(1)
        initial_tags = initial_tags.value if initial_tags and not initial_tags.is_error() else []

        suggestions = self._get_input_value(2)
        suggestions = suggestions.value if suggestions and not suggestions.is_error() else []

        max_tags = self._get_input_value(3)
        max_tags = max_tags.value if max_tags and not max_tags.is_error() else 0  # 0 = unlimited

        widget_spec = {
            "type": "tag_input",
            "parent": parent_widget,
            "tags": list(initial_tags),
            "suggestions": list(suggestions),
            "max_tags": max_tags,
        }

        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("tags", list(initial_tags), ArrayType())
        self.set_output_safely("tag_count", len(initial_tags), IntType())
        
        self.display_value = f"Tags: {len(initial_tags)}" + (f"/{max_tags}" if max_tags > 0 else "")

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Tag input widget")
        code_lines.append(f"{indent}class TagInput(tk.Frame):")
        code_lines.append(f"{indent}    def __init__(self, parent):")
        code_lines.append(f"{indent}        super().__init__(parent)")
        code_lines.append(f"{indent}        self.tags = []")
        code_lines.append(f"{indent}        self.tag_frame = tk.Frame(self)")
        code_lines.append(f"{indent}        self.tag_frame.pack(fill='x')")
        code_lines.append(f"{indent}        self.entry = tk.Entry(self)")
        code_lines.append(f"{indent}        self.entry.pack(side='left', fill='x', expand=True)")
        code_lines.append(f"{indent}        self.entry.bind('<Return>', self.add_tag)")
        code_lines.append(f"{indent}        add_btn = tk.Button(self, text='+', command=self.add_tag)")
        code_lines.append(f"{indent}        add_btn.pack(side='left')")
        code_lines.append(f"{indent}    def add_tag(self, event=None):")
        code_lines.append(f"{indent}        tag = self.entry.get().strip()")
        code_lines.append(f"{indent}        if tag and tag not in self.tags:")
        code_lines.append(f"{indent}            self.tags.append(tag)")
        code_lines.append(f"{indent}            tag_label = tk.Label(self.tag_frame, text=tag, bg='lightblue', padx=5, pady=2)")
        code_lines.append(f"{indent}            tag_label.pack(side='left', padx=2)")
        code_lines.append(f"{indent}            remove_btn = tk.Button(self.tag_frame, text='×', command=lambda: self.remove_tag(tag, tag_label, remove_btn))")
        code_lines.append(f"{indent}            remove_btn.pack(side='left')")
        code_lines.append(f"{indent}            self.entry.delete(0, tk.END)")
        code_lines.append(f"{indent}    def remove_tag(self, tag, label, button):")
        code_lines.append(f"{indent}        self.tags.remove(tag)")
        code_lines.append(f"{indent}        label.destroy()")
        code_lines.append(f"{indent}        button.destroy()")
        code_lines.append(f"{indent}{output_var} = TagInput({parent_var})")
        return "\n".join(code_lines)


class GuiSearchBoxNode(Node):
    """Real-time search box with debouncing and result highlighting."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, title="Search Box")
        self.add_input("parent_widget", [DictType()])
        self.add_input("placeholder", [StringType()])
        self.add_input("debounce_ms", [IntType()])
        self.add_input("show_clear_btn", [BoolType()])
        self.add_output("widget", [DictType()])
        self.add_output("search_text", [StringType()])
        self.add_output("is_searching", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.set_output_safely("widget", {}, DictType())
            self.set_output_safely("search_text", "", StringType())
            self.set_output_safely("is_searching", False, BoolType())
            return

        placeholder = self._get_input_value(1)
        placeholder = placeholder.value if placeholder and not placeholder.is_error() else "Search..."

        debounce_ms = self._get_input_value(2)
        debounce_ms = debounce_ms.value if debounce_ms and not debounce_ms.is_error() else 300

        show_clear = self._get_input_value(3)
        show_clear = show_clear.value if show_clear and not show_clear.is_error() else True

        widget_spec = {
            "type": "search_box",
            "parent": parent_widget,
            "placeholder": placeholder,
            "debounce_ms": debounce_ms,
            "show_clear_btn": show_clear,
        }

        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("search_text", "", StringType())
        self.set_output_safely("is_searching", False, BoolType())
        
        self.display_value = f"Search: {debounce_ms}ms debounce"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        placeholder_var = variable_map.get(self.input_sockets[1].get("connected_to"), "'Search...'")
        debounce_var = variable_map.get(self.input_sockets[2].get("connected_to"), "300")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Search box with debouncing")
        code_lines.append(f"{indent}class SearchBox(tk.Frame):")
        code_lines.append(f"{indent}    def __init__(self, parent, placeholder='Search...', debounce_ms=300):")
        code_lines.append(f"{indent}        super().__init__(parent)")
        code_lines.append(f"{indent}        self.debounce_ms = debounce_ms")
        code_lines.append(f"{indent}        self.search_timer = None")
        code_lines.append(f"{indent}        self.search_var = tk.StringVar()")
        code_lines.append(f"{indent}        self.entry = tk.Entry(self, textvariable=self.search_var)")
        code_lines.append(f"{indent}        self.entry.pack(side='left', fill='x', expand=True)")
        code_lines.append(f"{indent}        self.entry.insert(0, placeholder)")
        code_lines.append(f"{indent}        self.entry.bind('<FocusIn>', lambda e: self.entry.delete(0, tk.END) if self.entry.get() == placeholder else None)")
        code_lines.append(f"{indent}        self.search_var.trace('w', self.on_text_change)")
        code_lines.append(f"{indent}        self.clear_btn = tk.Button(self, text='×', command=self.clear)")
        code_lines.append(f"{indent}        self.clear_btn.pack(side='left')")
        code_lines.append(f"{indent}    def on_text_change(self, *args):")
        code_lines.append(f"{indent}        if self.search_timer:")
        code_lines.append(f"{indent}            self.after_cancel(self.search_timer)")
        code_lines.append(f"{indent}        self.search_timer = self.after(self.debounce_ms, self.do_search)")
        code_lines.append(f"{indent}    def do_search(self):")
        code_lines.append(f"{indent}        # Perform search with self.search_var.get()")
        code_lines.append(f"{indent}        pass")
        code_lines.append(f"{indent}    def clear(self):")
        code_lines.append(f"{indent}        self.entry.delete(0, tk.END)")
        code_lines.append(f"{indent}{output_var} = SearchBox({parent_var}, {placeholder_var}, {debounce_var})")
        return "\n".join(code_lines)


class GuiResponsiveLayoutNode(Node):
    """Responsive layout that adapts to window size."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 130, title="Responsive Layout")
        self.add_input("parent_widget", [DictType()])
        self.add_input("breakpoints", [DictType()])  # {"small": 600, "medium": 900, "large": 1200}
        self.add_input("layouts", [DictType()])  # {"small": "vertical", "medium": "horizontal", "large": "grid"}
        self.add_output("widget", [DictType()])
        self.add_output("current_layout", [StringType()])
        self.add_output("current_breakpoint", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, breakpoints, layouts = self.get_inputs_safely(0, 1, 2, defaults=[{}, {}, {}])
        if error:
            self.set_output_safely("widget", {}, DictType())
            self.set_output_safely("current_layout", "", StringType())
            self.set_output_safely("current_breakpoint", "", StringType())
            return

        # Default breakpoints
        if not breakpoints:
            breakpoints = {"small": 600, "medium": 900, "large": 1200}
        
        # Default layouts
        if not layouts:
            layouts = {"small": "vertical", "medium": "horizontal", "large": "grid"}

        # Assume medium size for compute (runtime would check actual window size)
        current_width = 800
        current_breakpoint = "medium"
        for bp_name, bp_width in sorted(breakpoints.items(), key=lambda x: x[1]):
            if current_width >= bp_width:
                current_breakpoint = bp_name
        
        current_layout = layouts.get(current_breakpoint, "vertical")

        widget_spec = {
            "type": "responsive_layout",
            "parent": parent_widget,
            "breakpoints": breakpoints,
            "layouts": layouts,
            "current_breakpoint": current_breakpoint,
            "current_layout": current_layout,
        }

        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("current_layout", current_layout, StringType())
        self.set_output_safely("current_breakpoint", current_breakpoint, StringType())
        
        self.display_value = f"Layout: {current_layout}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Responsive layout widget")
        code_lines.append(f"{indent}class ResponsiveLayout(tk.Frame):")
        code_lines.append(f"{indent}    def __init__(self, parent, breakpoints, layouts):")
        code_lines.append(f"{indent}        super().__init__(parent)")
        code_lines.append(f"{indent}        self.breakpoints = breakpoints")
        code_lines.append(f"{indent}        self.layouts = layouts")
        code_lines.append(f"{indent}        self.bind('<Configure>', self.on_resize)")
        code_lines.append(f"{indent}    def on_resize(self, event):")
        code_lines.append(f"{indent}        width = self.winfo_width()")
        code_lines.append(f"{indent}        for bp_name, bp_width in sorted(self.breakpoints.items(), key=lambda x: x[1]):")
        code_lines.append(f"{indent}            if width >= bp_width:")
        code_lines.append(f"{indent}                layout = self.layouts.get(bp_name, 'vertical')")
        code_lines.append(f"{indent}                self.apply_layout(layout)")
        code_lines.append(f"{indent}    def apply_layout(self, layout):")
        code_lines.append(f"{indent}        # Apply layout configuration")
        code_lines.append(f"{indent}        pass")
        code_lines.append(f"{indent}{output_var} = ResponsiveLayout({parent_var}, {{'small': 600, 'medium': 900}}, {{'small': 'vertical', 'medium': 'horizontal'}})")
        return "\n".join(code_lines)


class GuiFlexBoxNode(Node):
    """Flexible box layout with grow/shrink support."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, title="FlexBox")
        self.add_input("parent_widget", [DictType()])
        self.add_input("direction", [StringType()])  # "horizontal" or "vertical"
        self.add_input("justify", [StringType()])  # "start", "center", "end", "space-between", "space-around"
        self.add_input("align", [StringType()])  # "start", "center", "end", "stretch"
        self.add_input("wrap", [BoolType()])
        self.add_output("container", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, direction, justify, align, wrap = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[{}, "horizontal", "start", "stretch", False]
        )
        if error:
            self.set_output_safely("container", {}, DictType())
            return

        container_spec = {
            "type": "flexbox",
            "parent": parent_widget,
            "direction": direction,
            "justify": justify,
            "align": align,
            "wrap": wrap,
        }

        self.set_output_safely("container", container_spec, DictType())
        self.display_value = f"FlexBox: {direction}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        direction_var = variable_map.get(self.input_sockets[1].get("connected_to"), "'horizontal'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# FlexBox layout")
        code_lines.append(f"{indent}{output_var} = tk.Frame({parent_var})")
        code_lines.append(f"{indent}# Direction: {direction_var}")
        code_lines.append(f"{indent}# Items will be packed with expand=True, fill='both' for flex behavior")
        return "\n".join(code_lines)


class GuiResponsiveTableNode(Node):
    """Table that adapts columns based on screen size."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 140, title="Responsive Table")
        self.add_input("parent_widget", [DictType()])
        self.add_input("data", [ArrayType()])
        self.add_input("columns", [ArrayType()])
        self.add_input("priority_columns", [ArrayType()])  # Always visible columns
        self.add_input("min_width", [IntType()])
        self.add_output("widget", [DictType()])
        self.add_output("visible_columns", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, data, columns, priority_columns, min_width = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[{}, [], [], [], 100]
        )
        if error:
            self.set_output_safely("widget", {}, DictType())
            self.set_output_safely("visible_columns", [], ArrayType())
            return

        # Determine visible columns based on priority
        visible_columns = list(priority_columns) if priority_columns else list(columns[:3])  # Default first 3

        widget_spec = {
            "type": "responsive_table",
            "parent": parent_widget,
            "data": list(data),
            "columns": list(columns),
            "priority_columns": list(priority_columns),
            "visible_columns": visible_columns,
            "min_width": min_width,
        }

        self.set_output_safely("widget", widget_spec, DictType())
        self.set_output_safely("visible_columns", visible_columns, ArrayType())
        
        self.display_value = f"Table: {len(columns)} cols"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Responsive table widget")
        code_lines.append(f"{indent}import tkinter.ttk as ttk")
        code_lines.append(f"{indent}{output_var} = ttk.Treeview({parent_var})")
        code_lines.append(f"{indent}# Configure columns based on window width")
        code_lines.append(f"{indent}# Priority columns always visible")
        return "\n".join(code_lines)


class GuiSplitPaneNode(Node):
    """Resizable split pane with adjustable divider."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 130, title="Split Pane")
        self.add_input("parent_widget", [DictType()])
        self.add_input("orientation", [StringType()])  # "horizontal" or "vertical"
        self.add_input("initial_ratio", [IntType()])  # 0-100 percentage
        self.add_input("min_size", [IntType()])
        self.add_output("pane1", [DictType()])
        self.add_output("pane2", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, orientation, initial_ratio, min_size = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[{}, "horizontal", 50, 100]
        )
        if error:
            self.set_output_safely("pane1", {}, DictType())
            self.set_output_safely("pane2", {}, DictType())
            return

        pane1_spec = {
            "type": "split_pane_panel",
            "parent": parent_widget,
            "index": 1,
            "orientation": orientation,
        }

        pane2_spec = {
            "type": "split_pane_panel",
            "parent": parent_widget,
            "index": 2,
            "orientation": orientation,
        }

        self.set_output_safely("pane1", pane1_spec, DictType())
        self.set_output_safely("pane2", pane2_spec, DictType())
        
        self.display_value = f"Split: {orientation}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        orient_var = variable_map.get(self.input_sockets[1].get("connected_to"), "'horizontal'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Split pane widget")
        code_lines.append(f"{indent}{output_var} = tk.PanedWindow({parent_var}, orient='horizontal' if {orient_var} == 'horizontal' else 'vertical')")
        code_lines.append(f"{indent}{output_var}_pane1 = tk.Frame({output_var})")
        code_lines.append(f"{indent}{output_var}_pane2 = tk.Frame({output_var})")
        code_lines.append(f"{indent}{output_var}.add({output_var}_pane1)")
        code_lines.append(f"{indent}{output_var}.add({output_var}_pane2)")
        return "\n".join(code_lines)


class GuiOverlayNode(Node):
    """Overlay/modal dialog with backdrop."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 130, title="Overlay")
        self.add_input("parent_widget", [DictType()])
        self.add_input("content", [DictType()])
        self.add_input("modal", [BoolType()])
        self.add_input("backdrop_opacity", [IntType()])  # 0-100
        self.add_output("overlay", [DictType()])
        self.add_output("is_visible", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, content, modal, backdrop_opacity = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[{}, {}, True, 50]
        )
        if error:
            self.set_output_safely("overlay", {}, DictType())
            self.set_output_safely("is_visible", False, BoolType())
            return

        overlay_spec = {
            "type": "overlay",
            "parent": parent_widget,
            "content": content,
            "modal": modal,
            "backdrop_opacity": backdrop_opacity,
            "is_visible": False,  # Hidden by default
        }

        self.set_output_safely("overlay", overlay_spec, DictType())
        self.set_output_safely("is_visible", False, BoolType())
        
        self.display_value = f"Overlay: {backdrop_opacity}% opacity"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Overlay/Modal widget")
        code_lines.append(f"{indent}{output_var} = tk.Toplevel({parent_var})")
        code_lines.append(f"{indent}{output_var}.withdraw()  # Hidden by default")
        code_lines.append(f"{indent}{output_var}.transient({parent_var})  # Modal")
        code_lines.append(f"{indent}# Backdrop with opacity")
        code_lines.append(f"{indent}{output_var}.attributes('-alpha', 0.5)")
        return "\n".join(code_lines)


class GuiAspectRatioNode(Node):
    """Maintains aspect ratio when resizing."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 110, title="Aspect Ratio")
        self.add_input("parent_widget", [DictType()])
        self.add_input("ratio_width", [IntType()])
        self.add_input("ratio_height", [IntType()])
        self.add_output("container", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, parent_widget, ratio_width, ratio_height = self.get_inputs_safely(
            0, 1, 2, defaults=[{}, 16, 9]
        )
        if error:
            self.set_output_safely("container", {}, DictType())
            return

        container_spec = {
            "type": "aspect_ratio",
            "parent": parent_widget,
            "ratio_width": ratio_width,
            "ratio_height": ratio_height,
            "aspect_ratio": ratio_width / ratio_height if ratio_height > 0 else 1.0,
        }

        self.set_output_safely("container", container_spec, DictType())
        self.display_value = f"Ratio: {ratio_width}:{ratio_height}"

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        parent_var = variable_map.get(self.input_sockets[0].get("connected_to"), "root")
        width_var = variable_map.get(self.input_sockets[1].get("connected_to"), "16")
        height_var = variable_map.get(self.input_sockets[2].get("connected_to"), "9")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        imports = _maybe_get_import_lines(indent_level, variable_map)
        code_lines = list(imports)
        code_lines.append(f"{indent}# Aspect ratio container")
        code_lines.append(f"{indent}class AspectRatioFrame(tk.Frame):")
        code_lines.append(f"{indent}    def __init__(self, parent, ratio_w, ratio_h):")
        code_lines.append(f"{indent}        super().__init__(parent)")
        code_lines.append(f"{indent}        self.ratio = ratio_w / ratio_h")
        code_lines.append(f"{indent}        self.bind('<Configure>', self.maintain_aspect)")
        code_lines.append(f"{indent}    def maintain_aspect(self, event):")
        code_lines.append(f"{indent}        width = event.width")
        code_lines.append(f"{indent}        height = int(width / self.ratio)")
        code_lines.append(f"{indent}        self.config(height=height)")
        code_lines.append(f"{indent}{output_var} = AspectRatioFrame({parent_var}, {width_var}, {height_var})")
        return "\n".join(code_lines)
