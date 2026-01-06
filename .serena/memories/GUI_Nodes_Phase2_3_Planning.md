# GUI Nodes Implementation Guide - Phase 2 & 3

## Quick Reference for Future Implementation

### Phase 2: Layout & Data Management (8 nodes) - 2-3 weeks

#### Layout Management Nodes
1. **GuiPackLayoutNode**
   - Manages packing geometry manager
   - Inputs: widget, side (top/bottom/left/right), fill, expand, padx, pady
   - Output: layout_result
   - Use: Most flexible, default layout manager
   - Code: `widget.pack(side=..., fill=..., expand=...)`

2. **GuiGridLayoutNode**
   - Grid-based positioning
   - Inputs: widget, row, column, rowspan, columnspan, sticky
   - Output: layout_result
   - Use: Table-like layouts, precise positioning
   - Code: `widget.grid(row=..., column=..., rowspan=..., columnspan=..., sticky=...)`

3. **GuiPlaceLayoutNode**
   - Absolute positioning
   - Inputs: widget, x, y, width, height, relx, rely
   - Output: layout_result
   - Use: Floating windows, overlays, custom positioning
   - Code: `widget.place(x=..., y=..., width=..., height=...)`

#### Data Display & Binding
4. **GuiListboxNode**
   - Multi-item selectable list
   - Inputs: parent, items (array), multi_select, initial_selections
   - Outputs: widget, selected_items
   - Use: Item selection, lists
   - Code: Use `tk.Listbox()`, handle selection with `curselection()`

5. **GuiDataTableNode** (Complex - 4 days)
   - Tabular data display
   - Inputs: parent, data (list of lists), column_headers, editable
   - Outputs: table_widget, selected_row
   - Use: Data display, spreadsheet-like UIs
   - Code: Use `ttk.Treeview()` with `tk.Scrollbar`

6. **GuiBindVariableNode**
   - Two-way data binding
   - Inputs: widget, variable_value, update_on_change
   - Outputs: bound_variable
   - Use: Form bindings, reactive updates
   - Pattern: Create `tk.StringVar()`, bind to widget, trace changes

#### Form Management (Hard)
7. **GuiFormNode** (4+ days)
   - Create form from template
   - Inputs: title, fields_array (list of field specs)
   - Outputs: form_widget
   - Use: Configuration UIs, data entry
   - Architecture: Generate widgets from field specs, manage layout

8. **GuiNotebookNode** (3+ days)
   - Tabbed interface
   - Inputs: parent, tabs (array of page configs)
   - Outputs: notebook_widget
   - Use: Multi-page interfaces
   - Code: Use `ttk.Notebook()` with add() for each tab

### Phase 3: Advanced Features (8 nodes) - 2-3 weeks

#### Canvas & Graphics
1. **GuiCanvasNode**
   - Drawing surface
   - Inputs: parent, width, height, background
   - Outputs: canvas_widget
   - Use: Custom graphics, charts
   - Code: `tk.Canvas(parent, width=..., height=..., bg=...)`

2. **GuiCanvasDrawNode**
   - Draw shapes on canvas
   - Inputs: canvas, shape_type (line/rect/circle/polygon), coords, fill_color, outline_color
   - Outputs: canvas, item_id
   - Use: Custom graphics, diagrams
   - Code: `canvas.create_line()`, `create_rectangle()`, `create_oval()`, `create_polygon()`

3. **GuiCanvasImageNode**
   - Display image on canvas
   - Inputs: canvas, image_data, x, y, anchor
   - Outputs: canvas, item_id
   - Use: Image-based UI
   - Code: Convert PIL Image → PhotoImage, `canvas.create_image()`

#### Event Handling
4. **GuiKeyboardInputNode**
   - Capture keyboard events
   - Inputs: parent, callback_on_key (optional)
   - Outputs: last_key_pressed, key_code, is_modifier
   - Use: Hotkeys, game controls
   - Pattern: `widget.bind('<Key>', callback)`, track key state

5. **GuiMouseInputNode**
   - Capture mouse events
   - Inputs: widget
   - Outputs: mouse_position, is_clicked, button
   - Use: Drawing tools, interactive graphics
   - Pattern: Bind `<Button-1>`, `<Motion>`, `<ButtonRelease>`

6. **GuiTimerNode**
   - Recurring timer/callback
   - Inputs: interval_ms, callback (optional)
   - Outputs: timer_id, elapsed_time
   - Use: Updates, animations, polling
   - Code: `root.after(ms, callback)`

#### Theming & Dialogs
7. **GuiThemeNode**
   - Apply predefined themes
   - Inputs: theme_name (light/dark/system), accent_color (optional)
   - Outputs: theme_spec
   - Use: Application-wide appearance
   - Pattern: Define color palettes, apply via style dictionaries

8. **GuiColorDialogNode**
   - Color picker dialog
   - Inputs: initial_color (hex string)
   - Outputs: selected_color (hex string)
   - Use: Color selection tools
   - Code: `filedialog.askcolor()`, convert to hex

## Implementation Checklist Template

```python
class GuiXxxxNode(Node):
    """One-line description."""

    def __init__(self, x, y):
        super().__init__(x, y, WIDTH, HEIGHT, title="GUI Xxxx")
        self.add_input("name1", [Type1()])
        # ... more inputs
        self.add_output("output", [OutputType()])
        self.display_value = "Display Name"
        self._update_socket_positions()

    def compute(self):
        error, val1, val2 = self.get_inputs_safely(
            0, 1, defaults=[default1, default2]
        )
        if error:
            self.values["output"] = error
            return

        if not TKINTER_AVAILABLE:
            self.values["output"] = create_error_value("tkinter not available", self)
            return

        # Implementation logic
        result = ...
        self.set_output_safely("output", result, OutputType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        var1 = variable_map.get(self.input_sockets[0].get("connected_to"), "default1")
        # ... get more vars

        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var

        code_lines = _maybe_get_import_lines(indent_level, variable_map)
        code_lines.append(f"{indent}# Implementation")
        # ... build code
        return "\n".join(code_lines)
```

## Common Patterns

### Parent Resolution
```python
parent_name = f"parent_{self.id}"
code_lines.append(
    f"{indent}{parent_name} = {parent_var} if {parent_var} is not None else (tk._default_root or tk.Tk())"
)
```

### Variable Creation
```python
var_name = f"var_{self.id}"
code_lines.append(f"{indent}{var_name} = tk.StringVar(value=...)")
```

### Loop Generation
```python
code_lines.append(f"{indent}for i, item in enumerate({items_var}):")
code_lines.append(f"{indent}    # loop body indented")
```

### Import Deduplication
```python
from tkinter import ttk  # already in _maybe_get_import_lines
code_lines.append(f"{indent}from tkinter import filedialog")  # for new imports
```

## Registry Updates

When adding new nodes, update:

1. **nodes/gui_nodes.py** - Add imports and node classes
2. **nodes/registry.py** - Three places:
   - Import statement (top)
   - NODE_REGISTRY dict (alphabetical)
   - CATEGORIZED_NODE_REGISTRY["GUI"] dict

Example:
```python
# 1. Import
from nodes.gui_nodes import (
    GuiXxxxNode, GuiYyyyNode,
)

# 2. NODE_REGISTRY
"GUI Xxxx": lambda pos: GuiXxxxNode(pos[0], pos[1]),
"GUI Yyyy": lambda pos: GuiYyyyNode(pos[0], pos[1]),

# 3. CATEGORIZED_NODE_REGISTRY
"GUI": {
    "GUI Xxxx": NODE_REGISTRY["GUI Xxxx"],
    "GUI Yyyy": NODE_REGISTRY["GUI Yyyy"],
}
```

## Testing Strategy

1. **Unit Tests** - Test individual node compute() logic
2. **Integration Tests** - Test node chaining (parent→child)
3. **Code Generation** - Verify generated Python is valid
4. **Registry Tests** - Verify nodes appear in NODE_REGISTRY

Example test:
```python
def test_gui_xxxxx_node():
    node = GuiXxxxNode(0, 0)
    # Set test inputs
    node.input_sockets[0]['connection'] = {
        'source_node': MockNode(test_value),
        'source_socket': {'name': 'value'}
    }
    node.compute()
    assert node.values["output"] is not None
    # Test code generation
    code = node.generate_code(0, {})
    assert "import tkinter" in code
```

## Estimated Effort

| Node | Complexity | Days | Notes |
|------|-----------|------|-------|
| GuiPackLayoutNode | Easy | 1.5 | Straightforward |
| GuiGridLayoutNode | Easy | 1.5 | Similar to pack |
| GuiPlaceLayoutNode | Easy | 1 | Simple positioning |
| GuiListboxNode | Easy | 1.5 | Basic list display |
| GuiBindVariableNode | Medium | 2 | Requires trace callbacks |
| GuiDataTableNode | Hard | 4 | ttk.Treeview complexity |
| GuiFormNode | Hard | 4+ | Field spec parsing |
| GuiNotebookNode | Hard | 3 | Tab management |
| **Total Phase 2** | Mixed | **19 days** | Can parallelize |
| | | | |
| GuiCanvasNode | Easy | 1 | Basic setup |
| GuiCanvasDrawNode | Medium | 2 | Shape drawing logic |
| GuiCanvasImageNode | Medium | 2 | PIL integration |
| GuiKeyboardInputNode | Medium | 2 | Event binding |
| GuiMouseInputNode | Medium | 2 | Event tracking |
| GuiTimerNode | Easy | 1 | after() loop |
| GuiThemeNode | Easy | 1 | Style dictionaries |
| GuiColorDialogNode | Easy | 1 | Dialog wrapper |
| **Total Phase 3** | Mixed | **12 days** | Can parallelize |

## Dependency Notes

- **Phase 2**: No new external dependencies
- **Phase 3**: Requires PIL/Pillow for canvas image support (optional)

## Final Count
- Phase 1: 12 nodes ✅ COMPLETE
- Phase 2: 8 nodes (pending)
- Phase 3: 8 nodes (pending)
- **Total GUI nodes at full completion: 38**
