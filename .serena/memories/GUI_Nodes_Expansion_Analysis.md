# ViPr GUI Nodes Expansion Analysis - December 2025

## Current State of GUI Nodes

### Existing Nodes (4 total)
Located in `nodes/gui_nodes.py` - Basic tkinter wrapper nodes:

1. **GuiWindowNode** - Creates top-level tkinter window
   - Inputs: title, width, height, resizable, background
   - Output: window dict spec
   - Code Generation: ✅ Supported

2. **GuiLabelNode** - Adds label widget to parent
   - Inputs: parent, text
   - Output: widget dict spec
   - Code Generation: ✅ Supported

3. **GuiButtonNode** - Adds button with message box callback
   - Inputs: parent, text, message, close_after
   - Output: widget dict spec
   - Code Generation: ✅ Supported

4. **GuiMainLoopNode** - Starts tkinter event loop
   - Inputs: window
   - Output: status string
   - Code Generation: ✅ Supported

### Architecture Pattern
- Each node wraps tkinter functionality
- Uses `DictType()` for widget specs (serializable container)
- Graceful degradation when tkinter unavailable
- All nodes support code generation to standalone Python
- Helper function `_maybe_get_import_lines()` manages import deduplication

---

## Areas for Expansion

### CATEGORY 1: Core GUI Widgets (High Priority)
**Why:** Foundation for real GUI applications; frequently needed in user workflows

#### 1.1 Input Widgets
- **GuiEntryNode** - Text input field
  - Inputs: parent, placeholder_text, initial_value, width, validate_fn (optional)
  - Outputs: widget, current_value (updates on change)
  - Use case: Form inputs, data entry
  - Difficulty: Easy

- **GuiTextNode** - Multi-line text area
  - Inputs: parent, initial_text, width, height, read_only
  - Outputs: widget, current_text
  - Use case: Code/text editors, document viewers
  - Difficulty: Easy

- **GuiSpinboxNode** - Numeric spinner
  - Inputs: parent, min_value, max_value, initial_value, step
  - Outputs: widget, current_value
  - Use case: Numeric input ranges
  - Difficulty: Easy

- **GuiComboboxNode** - Dropdown selector
  - Inputs: parent, options (array), initial_selection, read_only
  - Outputs: widget, selected_value, selected_index
  - Use case: Option selection, categorical input
  - Difficulty: Easy

#### 1.2 Container Widgets
- **GuiFrameNode** - Container for widget grouping
  - Inputs: parent, background, relief (flat/raised/sunken), border_width
  - Outputs: frame_container
  - Use case: Organizing UI layout, creating subsections
  - Difficulty: Easy

- **GuiCanvasNode** - Drawing surface
  - Inputs: parent, width, height, background
  - Outputs: canvas_widget
  - Use case: Custom graphics, charts, diagrams
  - Difficulty: Medium (needs canvas drawing operations)

#### 1.3 Display Widgets
- **GuiProgressBarNode** - Progress indicator
  - Inputs: parent, length, max_value, current_value, mode (determinate/indeterminate)
  - Outputs: widget, progress_pct
  - Use case: Long-running operations, file uploads
  - Difficulty: Easy

- **GuiStatusBarNode** - Status display at bottom
  - Inputs: parent, text, status_type (info/warning/error)
  - Outputs: widget
  - Use case: Application status, user feedback
  - Difficulty: Easy

- **GuiMessageBoxNode** - Dialog boxes
  - Inputs: title, message, type (info/warning/error/question)
  - Outputs: user_response (OK/Cancel/Yes/No)
  - Use case: User confirmation, error reporting
  - Difficulty: Easy

#### 1.4 Layout Management
- **GuiPackLayoutNode** - Packing layout manager
  - Inputs: widget, side (top/bottom/left/right), fill, expand, padx, pady
  - Outputs: layout_result
  - Use case: Widget positioning
  - Difficulty: Medium

- **GuiGridLayoutNode** - Grid-based layout
  - Inputs: widget, row, column, rowspan, columnspan, sticky
  - Outputs: layout_result
  - Use case: Table-like layouts, precise positioning
  - Difficulty: Medium

- **GuiPlaceLayoutNode** - Absolute positioning
  - Inputs: widget, x, y, width, height, relx, rely
  - Outputs: layout_result
  - Use case: Fixed positioning, overlays
  - Difficulty: Easy

---

### CATEGORY 2: Advanced GUI Features (Medium Priority)
**Why:** Enables more sophisticated applications; bridges simple forms to complex UIs

#### 2.1 User Input & Events
- **GuiKeyboardInputNode** - Capture keyboard events
  - Inputs: parent, callback_on_key (optional)
  - Outputs: last_key_pressed, key_code, is_modifier
  - Use case: Hotkeys, game controls, text input validation
  - Difficulty: Medium

- **GuiMouseInputNode** - Capture mouse events
  - Inputs: widget
  - Outputs: mouse_position, is_clicked, button
  - Use case: Drawing tools, interactive graphics
  - Difficulty: Medium

- **GuiTimerNode** - Recurring timer/callback
  - Inputs: interval_ms, callback (optional)
  - Outputs: timer_id, elapsed_time
  - Use case: Updates, animations, status polling
  - Difficulty: Medium

#### 2.2 Styling & Theming
- **GuiStyleNode** - Apply font/color styles
  - Inputs: widget, font_name, font_size, foreground, background, font_weight (bold/normal)
  - Outputs: styled_widget
  - Use case: Consistent UI appearance, branding
  - Difficulty: Easy

- **GuiThemeNode** - Apply predefined themes
  - Inputs: theme_name (light/dark/system), accent_color (optional)
  - Outputs: theme_spec
  - Use case: Application-wide appearance
  - Difficulty: Easy

#### 2.3 Data Binding
- **GuiBindVariableNode** - Bind widget to variable
  - Inputs: widget, variable_value, update_on_change
  - Outputs: bound_variable
  - Use case: Form bindings, two-way data flow
  - Difficulty: Medium

- **GuiDataTableNode** - Display tabular data
  - Inputs: parent, data (list of lists), column_headers, editable
  - Outputs: table_widget, selected_row
  - Use case: Data display, spreadsheet-like UIs
  - Difficulty: Hard (requires Treeview)

#### 2.4 File & Dialogs
- **GuiFileDialogNode** - File open/save dialogs
  - Inputs: mode (open/save), file_types (array), initial_dir
  - Outputs: selected_file_path
  - Use case: File selection, document management
  - Difficulty: Easy

- **GuiColorDialogNode** - Color picker
  - Inputs: initial_color (hex string)
  - Outputs: selected_color (hex string)
  - Use case: Color selection tools
  - Difficulty: Easy

- **GuiInputDialogNode** - Simple text input dialog
  - Inputs: prompt, title, initial_value
  - Outputs: user_input (or null if cancelled)
  - Use case: Quick user input, form dialogs
  - Difficulty: Easy

---

### CATEGORY 3: Form & Data Management (Medium Priority)
**Why:** Most common use case for GUI applications

#### 3.1 Form Construction
- **GuiFormNode** - Create form template
  - Inputs: title, fields_array (list of field specs)
  - Outputs: form_widget
  - Use case: Configuration UIs, data entry forms
  - Difficulty: Hard

- **GuiFormFieldNode** - Define individual form field
  - Inputs: name, field_type (text/number/checkbox/select), required, default_value
  - Outputs: field_spec
  - Use case: Building form fields programmatically
  - Difficulty: Medium

- **GuiFormValidatorNode** - Validate form inputs
  - Inputs: field_value, validation_rules (regex/type/range/custom)
  - Outputs: is_valid, error_message
  - Use case: Form validation, error reporting
  - Difficulty: Medium

#### 3.2 Form Submission
- **GuiFormSubmitNode** - Handle form submission
  - Inputs: form_data_dict, callback_on_submit
  - Outputs: submitted_data, submission_status
  - Use case: Processing form data, backend integration
  - Difficulty: Medium

---

### CATEGORY 4: Advanced Widgets (Lower Priority)
**Why:** Specialized; not all users need these

#### 4.1 Complex Controls
- **GuiSliderNode** - Slider control
  - Inputs: parent, min_value, max_value, initial_value, orientation (horizontal/vertical)
  - Outputs: widget, current_value
  - Use case: Parameter tuning, volume/brightness controls
  - Difficulty: Easy

- **GuiCheckboxNode** - Checkbox control
  - Inputs: parent, text, initial_value
  - Outputs: widget, is_checked
  - Use case: Boolean options, feature toggles
  - Difficulty: Easy

- **GuiRadioButtonNode** - Radio button group
  - Inputs: parent, options (array), initial_selection
  - Outputs: widget, selected_option
  - Use case: Mutually exclusive choices
  - Difficulty: Easy

- **GuiListboxNode** - Selectable list
  - Inputs: parent, items (array), multi_select, initial_selections
  - Outputs: widget, selected_items
  - Use case: Multi-item selection, item lists
  - Difficulty: Easy

#### 4.2 Graphics & Visualization
- **GuiCanvasDrawNode** - Draw shapes on canvas
  - Inputs: canvas, shape_type (line/rect/circle/polygon), coords, fill_color, outline_color
  - Outputs: canvas, item_id
  - Use case: Custom graphics, charts, diagrams
  - Difficulty: Medium

- **GuiCanvasImageNode** - Display image on canvas
  - Inputs: canvas, image_data, x, y, anchor
  - Outputs: canvas, item_id
  - Use case: Image display, image-based UI
  - Difficulty: Medium

#### 4.3 Text Formatting
- **GuiTextFormattingNode** - Format/style text in widget
  - Inputs: widget, text_range, font, color, background
  - Outputs: widget
  - Use case: Rich text display, syntax highlighting
  - Difficulty: Medium

#### 4.4 Advanced Layouts
- **GuiNotebookNode** - Tabbed interface
  - Inputs: parent, tabs (array of page configs)
  - Outputs: notebook_widget
  - Use case: Multi-page interfaces, settings dialogs
  - Difficulty: Hard

- **GuiPanedWindowNode** - Resizable paned layout
  - Inputs: parent, orientation (horizontal/vertical)
  - Outputs: paned_widget
  - Use case: Flexible layouts, splitter interfaces
  - Difficulty: Medium

---

### CATEGORY 5: Alternative GUI Frameworks (Low Priority - Exploratory)
**Why:** Extensibility; current tkinter coverage is basic

#### 5.1 PySimpleGUI Integration
- **PySimpleGUIWindowNode** - PySimpleGUI windows
  - Pros: Simpler API, more polished widgets
  - Cons: Extra dependency, slower than raw tkinter
  - Effort: 3-5 nodes if pursued

#### 5.2 PyQt5/PySide Integration
- **PyQtWindowNode** - PyQt5 windows
  - Pros: Professional appearance, extensive widgets
  - Cons: Large dependency, licensing complexity, steeper learning curve
  - Effort: 8-10 nodes minimum
  - Recommendation: **Not recommended** unless project pivots to Qt

---

## Expansion Roadmap by Effort

### Phase 1: Essential Core (2-3 weeks, 12 nodes)
*Impact: Enables basic form-based applications*

1. GuiEntryNode (text input) - 2 days
2. GuiTextNode (multi-line text) - 2 days
3. GuiComboboxNode (dropdown) - 2 days
4. GuiCheckboxNode (checkbox) - 1 day
5. GuiRadioButtonNode (radio) - 1 day
6. GuiFrameNode (container) - 1 day
7. GuiSpinboxNode (numeric spinner) - 1 day
8. GuiProgressBarNode (progress) - 1 day
9. GuiMessageBoxNode (dialogs) - 2 days
10. GuiStyleNode (styling) - 1 day
11. GuiFileDialogNode (file selection) - 2 days
12. GuiSliderNode (slider control) - 1 day

**Outcome:** Users can build complete form-based applications with validation and file I/O

### Phase 2: Layout & Data Management (2-3 weeks, 8 nodes)
*Impact: Enables complex multi-widget layouts and data display*

1. GuiPackLayoutNode (layout management) - 2 days
2. GuiGridLayoutNode (grid layout) - 2 days
3. GuiListboxNode (list selection) - 2 days
4. GuiDataTableNode (tabular data) - 4 days (Hard)
5. GuiBindVariableNode (data binding) - 2 days
6. GuiFormNode (form templates) - 3 days (Hard)
7. GuiNotebookNode (tabbed interface) - 3 days (Hard)
8. GuiInputDialogNode (simple dialogs) - 1 day

**Outcome:** Users can build sophisticated multi-panel applications with complex data layouts

### Phase 3: Advanced Features (2-3 weeks, 8 nodes)
*Impact: Enables interactive and real-time applications*

1. GuiCanvasNode (drawing surface) - 2 days
2. GuiCanvasDrawNode (shape drawing) - 2 days
3. GuiCanvasImageNode (image display) - 2 days
4. GuiKeyboardInputNode (keyboard capture) - 2 days
5. GuiMouseInputNode (mouse capture) - 2 days
6. GuiTimerNode (timer callbacks) - 1 day
7. GuiThemeNode (theming) - 1 day
8. GuiColorDialogNode (color picker) - 1 day

**Outcome:** Users can build interactive drawing apps, games, and real-time monitoring dashboards

---

## Design Patterns & Conventions

### Widget Hierarchy Representation
All widgets maintain compatibility with existing pattern:
- Use `DictType()` to wrap widget specs
- Include `"type"` key identifying widget class
- Store parent reference for widget tree traversal
- Example: 
  ```python
  {
    "type": "entry",
    "parent": parent_spec,
    "placeholder": "Enter text...",
    "width": 30
  }
  ```

### Code Generation Pattern
Each node must implement `generate_code()` supporting:
- Import deduplication via `_maybe_get_import_lines()`
- Variable name generation via `self.get_code_variable_name()`
- Proper indentation handling for nested code blocks
- Graceful handling of missing optional inputs

### Event Handling Architecture
For event-driven nodes (keyboard, mouse, timer):
- Implement `handle_event(pygame_event)` method in base Node class if needed
- Store state persistently across frames
- Register event listeners with ViPrApplication
- Return boolean indicating event consumption

### Testing Strategy
- Unit tests in `tests/test_gui_nodes.py`
- Mock tkinter when TKINTER_AVAILABLE=False for CI/CD
- Test widget hierarchy composition (parent-child)
- Test code generation produces valid Python
- Test type validation for connected inputs

---

## Technical Considerations

### Tkinter Limitations & Workarounds
1. **No live preview in ViPr editor** - GUIs only render when generated code runs
   → Accepted limitation; provide clear node descriptions
   
2. **Threading model** - Tkinter not thread-safe
   → Document constraint; recommend GuiTimerNode for async operations
   
3. **Platform-specific rendering** - Widget appearance varies on Windows/Mac/Linux
   → Use theme nodes to normalize appearance
   
4. **Limited modern styling** - Tkinter lacks CSS-like theming
   → GuiThemeNode provides basic light/dark/accent color support

### Optional Enhancement: PySimpleGUI Bridge
If users demand more polished widgets, could add:
- `USE_PYSIMPLEGUI_IF_AVAILABLE` flag
- Automatic fallback to tkinter if not installed
- Unified node API abstracting both backends

### Type System Extensions
No new types needed. Use:
- `DictType()` for all widget specs
- `StringType()` for color strings (hex format)
- `IntType()` for coordinates/dimensions
- `BoolType()` for flags
- `AnyType()` for flexible parent references

---

## Integration Points Needed

### Registry Changes
- Add all new nodes to `NODE_REGISTRY` dict in `nodes/registry.py`
- Add to `CATEGORIZED_NODE_REGISTRY` under "GUI Widgets" or "GUI Layouts" categories
- Maintain alphabetical ordering for clarity

### Code Generator Support
- Ensure `_maybe_get_import_lines()` handles all necessary imports
- Add new tkinter widget imports as needed (e.g., `ttk.Combobox`)
- Test generated code runs without ViPr runtime

### Documentation
- Add node descriptions to context menus
- Create GUI building guide in `/docs/guides/`
- Add example graphs in `/examples/gui_*.py`

---

## Estimated Impact & ROI

### Current Limitation
With only 4 nodes, users cannot build practical GUIs beyond trivial alerts/labels.

### Phase 1 Impact (12 nodes)
- ⭐⭐⭐⭐ Enables form-based applications
- Covers ~80% of typical GUI use cases
- ROI: 4-5 weeks of development effort

### Phase 2 Impact (8 nodes)  
- ⭐⭐⭐⭐⭐ Enables data-driven applications
- Covers complex layouts and data binding
- ROI: Additional 3-4 weeks

### Full Expansion (28 nodes)
- ⭐⭐⭐⭐⭐ Complete tkinter GUI framework
- Minimal maintenance overhead (leverage tkinter stability)
- Users can build production-quality desktop applications

---

## Recommendations

### Immediate Actions
1. **Prioritize Phase 1** - Implement essential core widgets first
2. **Publish expansion roadmap** - Set user expectations
3. **Create GUI examples** - Showcase capabilities incrementally

### Medium-term
1. **Gather user feedback** - Most requested widgets?
2. **Implement Phase 2** - Data management is high-value
3. **Optimize code generation** - Reduce generated code verbosity

### Long-term
1. **Implement Phase 3** if demand warrants
2. **Consider PySimpleGUI bridge** if users want polished appearance
3. **Explore Qt integration** if enterprise adoption emerges

---

## Summary Table

| Node Category | Count | Priority | Effort | ROI |
|---|---|---|---|---|
| Input Widgets | 4 | ⭐⭐⭐⭐⭐ | 8 days | Very High |
| Container Widgets | 2 | ⭐⭐⭐⭐⭐ | 3 days | Very High |
| Display Widgets | 3 | ⭐⭐⭐⭐ | 5 days | High |
| Layout Management | 3 | ⭐⭐⭐⭐ | 6 days | High |
| Simple Controls | 4 | ⭐⭐⭐⭐ | 4 days | High |
| Dialogs & Picking | 3 | ⭐⭐⭐⭐ | 5 days | High |
| Data Management | 4 | ⭐⭐⭐ | 12 days | Medium |
| Graphics & Canvas | 3 | ⭐⭐⭐ | 6 days | Medium |
| Events & Interactivity | 4 | ⭐⭐⭐ | 7 days | Medium |
| Theming | 2 | ⭐⭐ | 2 days | Low |
| Advanced Layouts | 2 | ⭐⭐ | 5 days | Low |
| **TOTAL** | **34** | - | **~63 days** | **Moderate-High** |

Current coverage: 4/38 nodes (10.5%)
Target Phase 1: 16/38 nodes (42%)
Target Full: 38/38 nodes (100%)
