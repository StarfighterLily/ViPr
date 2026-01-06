# ViPr GUI Nodes - Expansion Opportunities Analysis (Dec 2025)

## Current Implementation Status

**32 GUI Nodes Implemented:** Complete Phase 0-3 coverage ✅

All nodes are fully functional with code generation support and integrated into the registry.

---

## Areas for Expansion

### CATEGORY 1: Advanced Form Features (High Priority - 5 nodes)

#### Why
Forms are the most common GUI use case, but current implementation lacks sophisticated validation and workflow management.

#### 1.1 **GuiFormValidatorAdvancedNode**
- **Purpose:** Advanced form validation beyond simple regex
- **Features:**
  - Cross-field validation (field A must equal field B)
  - Async validation (check availability, verify credentials)
  - Progressive disclosure (show fields based on other field values)
  - Custom error messages per validation rule
- **Inputs:** 
  - field_values (dict), validation_config (complex dict), field_dependencies (dict)
- **Outputs:** 
  - is_valid (bool), error_details (dict with per-field errors), corrected_values (auto-corrected where possible)
- **Use Case:** Multi-step wizards, complex forms with conditional logic
- **Difficulty:** Hard (4-5 days)
- **Estimated Users Affected:** High - Form developers

#### 1.2 **GuiFormStepperNode**
- **Purpose:** Multi-step form wizard with state management
- **Features:**
  - Track current step, progress indicator
  - Validate each step before advancing
  - Allow going back/forward with state preservation
  - Generate workflow visualization
- **Inputs:** 
  - steps (array of step configs), current_step, form_data_dict
- **Outputs:** 
  - updated_form_data, next_step_ready (bool), progress_pct, is_complete (bool)
- **Use Case:** Onboarding flows, multi-stage processes
- **Difficulty:** Medium (3 days)

#### 1.3 **GuiAutoFormNode**
- **Purpose:** Auto-generate form from data structure (JSON schema)
- **Features:**
  - Parse JSON schema and generate appropriate widgets
  - Intelligent type detection (email → email validator, phone → phone formatter)
  - Auto-layout based on schema grouping
  - Generate appropriate widget types for each field
- **Inputs:** 
  - schema (dict), initial_data (dict), generate_labels (bool)
- **Outputs:** 
  - form_widget, form_data (when submitted)
- **Use Case:** Dynamic UIs, API client generators
- **Difficulty:** Hard (5 days)

#### 1.4 **GuiFormHistoryNode**
- **Purpose:** Track form changes and undo/redo
- **Features:**
  - Maintain history stack of form states
  - Undo/redo operations
  - Show diff between states
  - Save checkpoints
- **Inputs:** 
  - form_data, action (save/undo/redo/reset), checkpoint_name (optional)
- **Outputs:** 
  - current_form_data, history_size (int), can_undo (bool), can_redo (bool)
- **Use Case:** Data editors, collaborative forms
- **Difficulty:** Medium (3 days)

#### 1.5 **GuiFormExportNode**
- **Purpose:** Export form data in multiple formats
- **Features:**
  - Export to JSON, CSV, XML, YAML
  - Export to SQL INSERT statements
  - Export to form template (save schema)
  - Batch export with filtering
- **Inputs:** 
  - form_data, export_format (json/csv/xml/yaml/sql), filename (optional)
- **Outputs:** 
  - exported_data (string), file_saved (bool), export_status
- **Use Case:** Data export, backup, interop
- **Difficulty:** Easy (2 days)

---

### CATEGORY 2: Advanced Layout & Responsive Design (High Priority - 6 nodes)

#### Why
Current layout nodes lack responsive design capabilities; GUIs don't adapt to window resizing well.

#### 2.1 **GuiResponsiveLayoutNode**
- **Purpose:** Layout that adapts to screen size (breakpoints)
- **Features:**
  - Define breakpoints (mobile/tablet/desktop)
  - Different layouts per breakpoint
  - Fluid sizing and scaling
  - Automatic reflow on resize
- **Inputs:** 
  - children_widgets (array), breakpoints (dict), current_width
- **Outputs:** 
  - responsive_container, current_layout (string)
- **Use Case:** Professional UIs, responsive dashboards
- **Difficulty:** Hard (4 days)

#### 2.2 **GuiFlexBoxNode**
- **Purpose:** CSS flexbox-like layout for tkinter
- **Features:**
  - Justify-content, align-items, flex-wrap
  - Gap/padding management
  - Auto-sizing children
  - Flex growth/shrink
- **Inputs:** 
  - children_widgets (array), direction (row/column), flex_properties (dict)
- **Outputs:** 
  - flex_container
- **Use Case:** Modern layouts, flexible sizing
- **Difficulty:** Hard (4 days)

#### 2.3 **GuiAspectRatioNode**
- **Purpose:** Maintain aspect ratio for container
- **Features:**
  - Lock width:height ratio
  - Responsive scaling
  - Min/max size constraints
- **Inputs:** 
  - widget, aspect_ratio (float), max_width (optional), max_height (optional)
- **Outputs:** 
  - constrained_widget
- **Use Case:** Image displays, video previews, square containers
- **Difficulty:** Easy (2 days)

#### 2.4 **GuiResponsiveTableNode**
- **Purpose:** Data table with responsive columns
- **Features:**
  - Hide/reorder columns on resize
  - Horizontal scroll on mobile
  - Column visibility toggle
  - Resizable columns with constraints
- **Inputs:** 
  - parent, data (list of lists), column_configs (dict), min_column_width
- **Outputs:** 
  - table_widget, visible_columns (array)
- **Use Case:** Mobile-friendly dashboards, responsive data views
- **Difficulty:** Hard (4 days)

#### 2.5 **GuiSplitPaneNode**
- **Purpose:** Resizable pane splitter (left/right or top/bottom)
- **Features:**
  - Draggable divider
  - Min/max pane sizes
  - Collapse/expand panes
  - Save pane proportions
- **Inputs:** 
  - widget1, widget2, orientation (horizontal/vertical), divider_position (pct)
- **Outputs:** 
  - split_container, divider_pos (pct)
- **Use Case:** Editor layouts, split-view applications
- **Difficulty:** Medium (3 days)

#### 2.6 **GuiOverlayNode**
- **Purpose:** Layer widgets with z-index and positioning
- **Features:**
  - Z-index management
  - Modals and dialogs over content
  - Absolute positioning with depth
  - Click-through control
- **Inputs:** 
  - background_widget, overlay_widgets (array), z_indexes (array), modal_index (int)
- **Outputs:** 
  - composite_widget
- **Use Case:** Modals, tooltips, floating panels
- **Difficulty:** Medium (3 days)

---

### CATEGORY 3: Rich Text & Formatting (Medium Priority - 4 nodes)

#### Why
Current text display is basic; no rich text, formatting, or syntax highlighting.

#### 3.1 **GuiRichTextNode**
- **Purpose:** Rich text editor with formatting (bold, italic, color, etc.)
- **Features:**
  - Bold, italic, underline, strikethrough
  - Font selection
  - Color/background color per character
  - Bulleted/numbered lists
  - Links
- **Inputs:** 
  - parent, initial_html (string), width, height, read_only
- **Outputs:** 
  - widget, html_content, plain_text
- **Use Case:** Document editors, rich text input
- **Difficulty:** Hard (5 days)

#### 3.2 **GuiSyntaxHighlightingNode**
- **Purpose:** Code display with syntax highlighting
- **Features:**
  - Multiple language support (Python, JS, HTML, SQL, etc.)
  - Theme selection (light/dark/dracula)
  - Line numbers
  - Bracket matching
  - Line highlighting
- **Inputs:** 
  - parent, code (string), language (string), theme (string), read_only
- **Outputs:** 
  - widget, highlighted_code
- **Use Case:** Code viewers, log viewers, tutorials
- **Difficulty:** Medium (3 days) if using pygments library

#### 3.3 **GuiMarkdownPreviewNode**
- **Purpose:** Markdown preview with live rendering
- **Features:**
  - Render markdown to formatted text
  - Support headings, lists, code blocks, links, images
  - Split view (edit left, preview right)
  - Export to HTML
- **Inputs:** 
  - parent, markdown_text (string), show_editor (bool), width, height
- **Outputs:** 
  - widget, rendered_html, preview_text
- **Use Case:** Documentation viewers, note-taking apps
- **Difficulty:** Medium (3 days) if using markdown library

#### 3.4 **GuiCodeEditorNode**
- **Purpose:** Lightweight code editor with features
- **Features:**
  - Line numbers
  - Syntax highlighting (via GuiSyntaxHighlightingNode)
  - Auto-indent
  - Bracket auto-completion
  - Search/replace
  - Minimap (optional)
- **Inputs:** 
  - parent, code (string), language (string), width, height, editable
- **Outputs:** 
  - widget, code_content, cursor_line
- **Use Case:** Script editors, configuration editors
- **Difficulty:** Hard (4 days)

---

### CATEGORY 4: Data Visualization (Medium Priority - 6 nodes)

#### Why
Current system lacks native charting; users can't visualize data without external tools.

#### 4.1 **GuiLineChartNode**
- **Purpose:** Line chart for time series data
- **Features:**
  - Multiple series support
  - Interactive legend
  - Zoom/pan
  - Grid lines
  - Custom colors
- **Inputs:** 
  - parent, data (dict of arrays), labels (array), width, height, title
- **Outputs:** 
  - chart_widget, clicked_point (optional)
- **Use Case:** Time series visualization, monitoring
- **Difficulty:** Hard (4 days) using matplotlib or plotly
- **Note:** Could be simplified with ASCII art or simple canvas drawing (Hard becomes Medium)

#### 4.2 **GuiBarChartNode**
- **Purpose:** Bar chart for categorical data
- **Features:**
  - Grouped/stacked bar modes
  - Horizontal/vertical orientation
  - Color per category
  - Value labels
- **Inputs:** 
  - parent, data (dict), labels (array), width, height, title, mode (grouped/stacked)
- **Outputs:** 
  - chart_widget, clicked_bar (dict with category/value)
- **Use Case:** Category comparison, statistics
- **Difficulty:** Hard (4 days)

#### 4.3 **GuiPieChartNode**
- **Purpose:** Pie/donut chart
- **Features:**
  - Pie or donut style
  - Percentages and values
  - Exploded slices
  - Custom colors
  - Legend
- **Inputs:** 
  - parent, data (dict), labels (array), width, height, title, chart_type (pie/donut)
- **Outputs:** 
  - chart_widget, clicked_slice (dict)
- **Use Case:** Composition visualization, market share
- **Difficulty:** Hard (3 days)

#### 4.4 **GuiScatterPlotNode**
- **Purpose:** Scatter plot for correlation analysis
- **Features:**
  - X/Y axes
  - Multiple series
  - Point size by value
  - Regression line (optional)
  - Density coloring
- **Inputs:** 
  - parent, x_data (array), y_data (array), series_data (dict, optional), width, height
- **Outputs:** 
  - chart_widget, clicked_point (dict with coordinates)
- **Use Case:** Correlation analysis, pattern detection
- **Difficulty:** Hard (4 days)

#### 4.5 **GuiHistogramNode**
- **Purpose:** Histogram for distribution visualization
- **Features:**
  - Automatic bin sizing
  - Multiple series overlay
  - Cumulative option
  - KDE curve overlay
- **Inputs:** 
  - parent, data (array), num_bins (int), width, height, title
- **Outputs:** 
  - chart_widget, histogram_stats (dict with mean, std, etc.)
- **Use Case:** Distribution analysis, quality control
- **Difficulty:** Hard (3 days)

#### 4.6 **GuiHeatmapNode**
- **Purpose:** 2D heatmap for matrix visualization
- **Features:**
  - Color mapping to values
  - Axis labels
  - Colorbar legend
  - Interactive cell values
- **Inputs:** 
  - parent, matrix (list of lists), row_labels (array), col_labels (array), width, height
- **Outputs:** 
  - chart_widget, clicked_cell (dict with row/col/value)
- **Use Case:** Correlation matrices, performance heatmaps
- **Difficulty:** Hard (3 days)

---

### CATEGORY 5: Input Enhancement (Medium Priority - 4 nodes)

#### Why
Current input nodes lack advanced features like validation, autocomplete, and formatting.

#### 5.1 **GuiAutocompleteEntryNode**
- **Purpose:** Text entry with autocomplete suggestions
- **Features:**
  - Dropdown suggestions as user types
  - Fuzzy matching
  - Custom suggestion source (list/dict/function)
  - Keyboard navigation of suggestions
  - Async suggestion fetching
- **Inputs:** 
  - parent, suggestions_source (array or callable), min_chars (int), case_sensitive (bool)
- **Outputs:** 
  - widget, selected_value, matched_suggestions (array)
- **Use Case:** Search boxes, command palettes, autocomplete forms
- **Difficulty:** Medium (3 days)

#### 5.2 **GuiMaskedInputNode**
- **Purpose:** Input with format masking (phone, date, credit card)
- **Features:**
  - Pre-defined masks (phone, zip, date, time, SSN, credit card)
  - Custom mask support
  - Auto-advance to next segment
  - Paste handling
- **Inputs:** 
  - parent, mask_type (string), placeholder (string), initial_value
- **Outputs:** 
  - widget, formatted_value, raw_value
- **Use Case:** Data entry forms, payment forms
- **Difficulty:** Medium (2 days)

#### 5.3 **GuiSearchBoxNode**
- **Purpose:** Search input with real-time results dropdown
- **Features:**
  - Real-time filtering
  - Result preview
  - Clear button
  - Search history
  - No results indicator
- **Inputs:** 
  - parent, data_source (array or callable), debounce_ms (int), show_history (bool)
- **Outputs:** 
  - widget, search_query, selected_result, search_history (array)
- **Use Case:** Search interfaces, filters, data discovery
- **Difficulty:** Medium (2 days)

#### 5.4 **GuiTagInputNode**
- **Purpose:** Multi-tag input (like email recipient field)
- **Features:**
  - Add/remove tags
  - Autocomplete for tag suggestions
  - Duplicate prevention
  - Custom colors per tag
  - Validation per tag
- **Inputs:** 
  - parent, suggestions (array), initial_tags (array), allow_duplicates (bool)
- **Outputs:** 
  - widget, current_tags (array), tag_added_event, tag_removed_event
- **Use Case:** Email recipients, keyword input, filter tags
- **Difficulty:** Medium (3 days)

---

### CATEGORY 6: Accessibility & Internationalization (Low Priority - 3 nodes)

#### Why
Current implementation lacks accessibility features and multi-language support.

#### 6.1 **GuiAccessibilityNode**
- **Purpose:** Apply accessibility features to widgets
- **Features:**
  - Screen reader support (ARIA-like labels)
  - Keyboard navigation hints
  - High contrast themes
  - Font size adjustments
  - Tab order configuration
- **Inputs:** 
  - widget, accessibility_config (dict with labels, hints, shortcuts)
- **Outputs:** 
  - accessible_widget
- **Use Case:** Accessibility compliance, inclusive apps
- **Difficulty:** Easy (2 days)

#### 6.2 **GuiLocalizationNode**
- **Purpose:** Apply localization/translation to UI
- **Features:**
  - Language selection
  - String translation lookup
  - Date/time localization
  - Number formatting per locale
  - RTL language support
- **Inputs:** 
  - widget, language (string), translation_dict (dict), locale (string, optional)
- **Outputs:** 
  - localized_widget
- **Use Case:** Multi-language apps, international apps
- **Difficulty:** Easy (2 days)

#### 6.3 **GuiTooltipNode**
- **Purpose:** Hover tooltips for widgets
- **Features:**
  - Show on hover with delay
  - Rich text tooltips
  - Custom positioning
  - Keyboard accessible (focus + F1)
- **Inputs:** 
  - widget, tooltip_text (string), delay_ms (int), max_width (int)
- **Outputs:** 
  - widget_with_tooltip
- **Use Case:** User guidance, help text, onboarding
- **Difficulty:** Easy (1 day)

---

### CATEGORY 7: State Management & Patterns (Low Priority - 3 nodes)

#### Why
Larger applications need better state management patterns.

#### 7.1 **GuiStateContainerNode**
- **Purpose:** Central state management for form/UI
- **Features:**
  - Single source of truth
  - State change notifications
  - Time-travel debugging (undo/redo via history)
  - State validation
  - State serialization
- **Inputs:** 
  - initial_state (dict), state_schema (dict, optional), on_change_callback
- **Outputs:** 
  - state_container (handle), current_state, state_changed_event
- **Use Case:** Large forms, complex UIs, multi-widget coordination
- **Difficulty:** Hard (3 days)

#### 7.2 **GuiObserverNode**
- **Purpose:** Reactive observers for state changes
- **Features:**
  - Watch specific state fields
  - Trigger callbacks on change
  - Computed properties
  - Dependent watchers
- **Inputs:** 
  - state_container, watched_fields (array), computed_fn (callable, optional)
- **Outputs:** 
  - observer_handle, watched_value, change_count
- **Use Case:** Form validation triggers, dependent field updates
- **Difficulty:** Medium (2 days)

#### 7.3 **GuiMiddlewareNode**
- **Purpose:** Middleware for state mutations (logging, validation, persistence)
- **Features:**
  - Pre/post-mutation hooks
  - Async middleware
  - Error handling
  - Logging/debugging
  - Persistence to disk
- **Inputs:** 
  - state_container, middleware_fn (callable), middleware_type (pre/post)
- **Outputs:** 
  - wrapped_state_container
- **Use Case:** Undo/redo, persistence, debugging
- **Difficulty:** Hard (3 days)

---

### CATEGORY 8: Alternative Frameworks (Exploratory - 2 nodes)

#### Why
Tkinter has limitations; some users may want alternative frameworks.

#### 8.1 **GuiPySimpleGUIWindowNode**
- **Purpose:** PySimpleGUI-based windows (more polished than tkinter)
- **Features:**
  - Modern widget appearance
  - Easier event handling
  - Better theming
  - Cross-platform consistency
- **Inputs:** Same as GuiWindowNode
- **Outputs:** window dict spec
- **Requires:** Optional dependency: `pip install PySimpleGUI`
- **Difficulty:** Medium (2 days) - new framework, but simpler API
- **Recommendation:** Only if users request (adds dependency)

#### 8.2 **GuiDearImGuiNode**
- **Purpose:** Dear ImGui integration for immediate-mode GUI
- **Features:**
  - Real-time preview in ViPr editor
  - Better performance
  - Modern widgets
  - Great for real-time visualization
- **Inputs:** GUI definition code
- **Outputs:** imgui window spec
- **Requires:** Optional dependency: `pip install dearpygui`
- **Difficulty:** Hard (5 days) - new paradigm
- **Recommendation:** Exploratory only; complex integration
- **Status:** Not recommended unless project pivots

---

## Expansion Priority & Roadmap

### Quick Wins (1-2 weeks, low effort, high value)
1. GuiFormExportNode - 2 days
2. GuiAspectRatioNode - 2 days
3. GuiTooltipNode - 1 day
4. GuiMaskedInputNode - 2 days
5. GuiAccessibilityNode - 2 days
6. GuiAutocompleteEntryNode - 3 days

**Total: 9 days** → 6 new nodes

### Medium Effort (2-4 weeks)
1. GuiFormValidatorAdvancedNode - 4 days
2. GuiFormStepperNode - 3 days
3. GuiResponsiveLayoutNode - 4 days
4. GuiFlexBoxNode - 4 days
5. GuiSyntaxHighlightingNode - 3 days
6. GuiSearchBoxNode - 2 days

**Total: 20 days** → 6 nodes

### High Effort (4+ weeks)
1. GuiAutoFormNode - 5 days
2. GuiRichTextNode - 5 days
3. GuiCodeEditorNode - 4 days
4. GuiResponsiveTableNode - 4 days
5. GuiFormHistoryNode - 3 days
6. GuiStateContainerNode - 3 days
7. GuiLineChartNode - 4 days
8. GuiBarChartNode - 4 days
9. GuiMarkdownPreviewNode - 3 days

**Total: 35 days** → 9 nodes

---

## Summary Table

| Category | Nodes | Priority | Est. Days | ROI |
|----------|-------|----------|-----------|-----|
| Advanced Forms | 5 | ⭐⭐⭐⭐⭐ | 14 | Very High |
| Layout & Responsive | 6 | ⭐⭐⭐⭐⭐ | 19 | Very High |
| Rich Text | 4 | ⭐⭐⭐⭐ | 12 | High |
| Data Visualization | 6 | ⭐⭐⭐⭐ | 18 | High |
| Input Enhancement | 4 | ⭐⭐⭐⭐ | 9 | High |
| Accessibility | 3 | ⭐⭐ | 5 | Low |
| State Management | 3 | ⭐⭐⭐ | 8 | Medium |
| Alt. Frameworks | 2 | ⭐ | 7 | Low |
| **TOTAL** | **33** | - | **~92 days** | - |

---

## Recommendations

### Immediate Actions
1. **Publish this roadmap** - Share with community for feedback
2. **Prioritize user requests** - What do users actually need?
3. **Form category first** - Forms are most common use case

### Phase 1: Form Enhancement (2 weeks)
- GuiFormValidatorAdvancedNode
- GuiFormStepperNode
- GuiFormExportNode
- GuiAutoFormNode
- GuiFormHistoryNode

**Outcome:** Complete form framework covering 90% of form use cases

### Phase 2: Layout & Visualization (3 weeks)
- Responsive layout nodes
- Chart/visualization nodes
- Input enhancement nodes

**Outcome:** Professional-grade UI building

### Phase 3: Rich Text & Advanced Features (3+ weeks)
- Rich text editor
- Code editor
- Markdown viewer
- State management

**Outcome:** Enterprise-level GUI framework

---

## Technical Considerations

### External Dependencies to Consider
- **matplotlib/plotly** - Charts (optional, graceful degradation)
- **pygments** - Syntax highlighting (optional)
- **markdown** - Markdown support (optional)
- **PySimpleGUI** - Alternative framework (optional)
- **PIL/Pillow** - Already available for image handling

### Architecture Patterns
All new nodes should follow ViPr conventions:
- Use `DictType()` for complex structures
- Support code generation
- Implement graceful degradation for optional deps
- Register in NODE_REGISTRY and CATEGORIZED_NODE_REGISTRY
- Include comprehensive docstrings

### Testing Strategy
- Unit tests for each node
- Integration tests for node combinations
- Code generation verification
- Cross-platform testing (Windows/Mac/Linux)

---

## User Impact Assessment

### Current Gap
32 nodes cover basic GUI creation but lack:
- Form validation & workflows
- Responsive design
- Data visualization
- Rich text editing
- Advanced interactions

### With Phase 1 (Form Enhancement)
- Users can build production-quality form apps
- 80% of desktop app use cases covered

### With Full Expansion (33 more nodes)
- Complete desktop application framework
- Competitive with Electron/PyQt for visual programming
- Users can build anything from simple tools to complex applications

---

## Metrics for Success

1. **User Adoption:** Track usage of new nodes in saved graphs
2. **Complexity:** Measure average nodes per graph (baseline: X)
3. **Code Generation:** Lines of Python generated per graph
4. **Extension Rate:** % of users who extend with custom nodes
5. **Community Feedback:** GitHub issues, discussions, feature requests

---

## Next Steps

1. **Review this analysis** with community
2. **Prioritize by user demand**
3. **Begin Phase 1: Form Enhancement**
4. **Gather feedback on initial implementations**
5. **Iterate and refine based on real usage**

---

*Analysis completed: December 17, 2025*
*32/65 GUI nodes currently implemented (49%)*
*Expansion potential: 33 additional nodes for complete framework (65 total)*
