import pygame
import re
from constants import WHITE


class ContextMenu:
    """Right-click context menu for creating nodes.

    Supports scrolling with the mouse wheel and a simple scrollbar when there
    are too many items to show at once. Supports submenus that open on hover.

    New: Type-to-search filtering. When the menu is open, typing filters
    node actions by name across all categories. Press Backspace to delete,
    and Esc to clear the search.
    """

    def __init__(self, pos, options, all_nodes, max_visible=10, submenu_parent=None, world_pos=None):
        """
        Args:
            pos: (x, y) position to open the menu (screen coordinates)
            options: dict of {text: action_or_submenu}
                     where action_or_submenu is either:
                     - a callable that creates a node
                     - a dict (to open a submenu)
            all_nodes: list of nodes to append created nodes to
            max_visible: max items shown before scrolling
            submenu_parent: parent menu (for submenu instances)
            world_pos: (x, y) position in world coordinates for node creation (defaults to pos if not provided)
        """
        self.pos = pos
        self.world_pos = world_pos if world_pos is not None else pos

        # Keep original hierarchical options for restoring when search is cleared
        self.original_options_dict = options
        self.options = list(options.items())  # list of (text, action_or_submenu)
        self.all_nodes = all_nodes

        # Flatten leaf node actions for global filtering
        self._flat_leaf_options = self._flatten_leaf_options(self.original_options_dict)
        self.search_query = ""

        # Calculate width based on longest text entry
        self.width = self._calculate_menu_width()
        self.item_height = 25
        self.max_visible = max_visible

        self.total_items = len(self.options)
        self.visible_count = min(self.total_items, self.max_visible)
        self.height = self.visible_count * self.item_height

        self.menu_rect = pygame.Rect(pos[0], pos[1], self.width, self.height)
        self.scroll_index = 0  # index of first visible item
        self.action_to_perform = None
        self.click_pos = pos

        self.submenu = None
        self.submenu_parent = submenu_parent
        self.hovering_item = None

        # Timeout before closing submenu when not hovered
        self.submenu_hover_time = 0
        self.submenu_timeout = 300  # milliseconds

    def _flatten_leaf_options(self, options_dict):
        """Flatten hierarchical options into a list of leaf (text, action) pairs.

        Only callable actions (actual node creators) are included; submenu dicts
        are traversed recursively.
        """
        flattened = []
        stack = [options_dict]
        while stack:
            current = stack.pop()
            for text, action_or_submenu in current.items():
                if isinstance(action_or_submenu, dict):
                    stack.append(action_or_submenu)
                elif callable(action_or_submenu):
                    flattened.append((text, action_or_submenu))
        return flattened

    def _score_match(self, query, text):
        """Score a node name against a query string.

        Scoring (only word-boundary and prefix matches):
        - Prefix match at start of text (e.g., "add" matches "Add Node"): score 100
        - Word-start match (e.g., "col" matches "AABB Collision"): score 90
        - Complete word match (e.g., "aabb" matches "AABB Collision"): score 85
        - No match: return None

        Args:
            query: lowercase search query
            text: node name to match against

        Returns:
            int or None: match score, or None if no match
        """
        text_lower = text.lower()

        # Check for prefix match: query at the beginning of the entire text
        if text_lower.startswith(query):
            return 100

        # Check for word-start match: query at the beginning of a word (word boundary)
        # e.g., "col" matches "AABB Collision" because "col" is at word start
        if re.search(r'\b' + re.escape(query), text_lower):
            return 90

        # Check for complete word match (exact word, case-insensitive)
        if re.search(r'\b' + re.escape(query) + r'\b', text_lower):
            return 85

        # No match
        return None

    def _filter_and_sort_options(self, query):
        """Filter and sort leaf options by relevance to query.

        Args:
            query: lowercase search query

        Returns:
            list: sorted list of (text, action) tuples, highest match score first
        """
        scored = []
        for text, action in self._flat_leaf_options:
            score = self._score_match(query, text)
            if score is not None:
                scored.append((score, text, action))

        # Sort by score descending, then by text alphabetically
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [(text, action) for _, text, action in scored]

    def _calculate_menu_width(self):
        """Calculate menu width based on longest text entry.

        Returns:
            int: Width in pixels, with minimum of 100 and padding for arrow/scrollbar
        """
        # Use a basic pygame font for measurement
        font = pygame.font.Font(None, 24)
        max_width = 100  # Minimum width

        for text, action_or_submenu in self.options:
            text_surf = font.render(text, True, WHITE)
            text_width = text_surf.get_width()

            # Add padding: 5px left margin + text + 5px right margin
            # If it's a submenu, add space for arrow (20px)
            if isinstance(action_or_submenu, dict):
                width_needed = text_width + 10 + 20  # Left padding + text + arrow space
            else:
                width_needed = text_width + 10  # Left padding + text + right padding

            max_width = max(max_width, width_needed)

        # Add extra space for scrollbar if needed (10px)
        max_width += 10

        return int(max_width)

    def _update_filter_options(self):
        """Update visible options based on current search query.

        When the query is empty, restore original hierarchical options. Otherwise,
        show a flat, filtered and sorted list of leaf node actions matching the query.
        """
        if self.search_query:
            q = self.search_query.lower()
            filtered = self._filter_and_sort_options(q)
            self.options = filtered
            self.submenu = None  # no submenus in filtered view
        else:
            self.options = list(self.original_options_dict.items())
        self.total_items = len(self.options)
        self.scroll_index = 0
        self.width = max(self._calculate_menu_width(), 150)  # Minimum width for readability

    def handle_event(self, event):
        # Close submenu if it's open
        if self.submenu:
            if self.submenu.handle_event(event):
                return True
            # If submenu consumed the event or closed itself, return
            if not self.submenu:
                return True

        # Text input (pygame 2) provides composed characters reliably
        if event.type == pygame.TEXTINPUT:
            self.search_query += event.text
            self._update_filter_options()
            return False

        # Keydown for special editing keys only (not regular characters)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Clear search; do not close the menu on Esc
                if self.search_query:
                    self.search_query = ""
                    self._update_filter_options()
                    return False
            elif event.key == pygame.K_BACKSPACE:
                if self.search_query:
                    self.search_query = self.search_query[:-1]
                    self._update_filter_options()
                return False

        # Mouse wheel (pygame 2)
        if event.type == pygame.MOUSEWHEEL:
            # Only scroll if mouse is over this menu
            mouse_pos = pygame.mouse.get_pos()
            if self.menu_rect.collidepoint(mouse_pos):
                # event.y > 0 means scroll up, < 0 scroll down
                self.scroll_index = max(0, min(self.scroll_index - event.y,
                                               max(0, self.total_items - self.visible_count)))
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            # Support older pygame wheel events (button 4/5)
            if event.button == 4:  # wheel up
                mouse_pos = pygame.mouse.get_pos()
                if self.menu_rect.collidepoint(mouse_pos):
                    self.scroll_index = max(0, self.scroll_index - 1)
                return False
            if event.button == 5:  # wheel down
                mouse_pos = pygame.mouse.get_pos()
                if self.menu_rect.collidepoint(mouse_pos):
                    self.scroll_index = min(self.scroll_index + 1, max(0, self.total_items - self.visible_count))
                return False

            if event.button == 1:  # Left-click
                if not self.menu_rect.collidepoint(event.pos):
                    return True  # Signal to close

                # Determine which visible item was clicked
                local_y = event.pos[1] - self.menu_rect.y
                idx_in_view = local_y // self.item_height
                if 0 <= idx_in_view < self.visible_count:
                    real_index = self.scroll_index + idx_in_view
                    if 0 <= real_index < self.total_items:
                        text, action_or_submenu = self.options[real_index]

                        # If it's a submenu, open it (only when not filtering)
                        if isinstance(action_or_submenu, dict) and not self.search_query:
                            submenu_x = self.menu_rect.right + 5
                            submenu_y = self.menu_rect.y + idx_in_view * self.item_height
                            self.submenu = ContextMenu(
                                (submenu_x, submenu_y),
                                action_or_submenu,
                                self.all_nodes,
                                self.max_visible,
                                submenu_parent=self,
                                world_pos=self.world_pos
                            )
                            return False  # Keep menu open

                        # Otherwise it's a callable action
                        if callable(action_or_submenu):
                            # Call the action. Some actions perform commands and
                            # return a node to be inserted, while others may
                            # return a boolean/status. Only append when the
                            # result looks like a node (has an 'id' attribute).
                            result = action_or_submenu(self.world_pos)
                            if result is not None and hasattr(result, 'id'):
                                self.all_nodes.append(result)
                            return True  # Menu was used, close it

            # Any other click outside the menu closes it
            if not self.menu_rect.collidepoint(event.pos):
                return True

        return False

    def handle_motion(self, mouse_pos):
        """Handle mouse motion for submenu opening on hover"""
        # Delegate to submenu if it exists
        if self.submenu:
            self.submenu.handle_motion(mouse_pos)

        # Check if mouse is over submenu (don't close if it is)
        if self.submenu and self.submenu.menu_rect.collidepoint(mouse_pos):
            self.submenu_hover_time = pygame.time.get_ticks()  # Reset timeout
            return

        if not self.menu_rect.collidepoint(mouse_pos):
            # Check if submenu should stay open due to timeout
            if self.submenu:
                elapsed = pygame.time.get_ticks() - self.submenu_hover_time
                if elapsed < self.submenu_timeout:
                    return  # Keep submenu open
            self.submenu = None
            self.hovering_item = None
            return

        local_y = mouse_pos[1] - self.menu_rect.y
        idx_in_view = local_y // self.item_height
        if 0 <= idx_in_view < self.visible_count:
            real_index = self.scroll_index + idx_in_view
            if 0 <= real_index < self.total_items:
                text, action_or_submenu = self.options[real_index]

                # If hovering over a submenu item, open it on hover (only when not filtering)
                if isinstance(action_or_submenu, dict) and not self.search_query:
                    if self.hovering_item != real_index:
                        self.hovering_item = real_index
                        self.submenu_hover_time = pygame.time.get_ticks()
                        submenu_x = self.menu_rect.right + 5
                        submenu_y = self.menu_rect.y + idx_in_view * self.item_height
                        self.submenu = ContextMenu(
                            (submenu_x, submenu_y),
                            action_or_submenu,
                            self.all_nodes,
                            self.max_visible,
                            submenu_parent=self,
                            world_pos=self.world_pos
                        )
                else:
                    # Non-submenu item or filtering active: close submenu
                    self.submenu = None
                    self.hovering_item = real_index
            else:
                self.submenu = None
                self.hovering_item = None
        else:
            self.submenu = None
            self.hovering_item = None

    def draw(self, surface, font):
        # Recompute menu rect height in case visible count changed
        self.visible_count = min(self.total_items, self.max_visible) if self.total_items > 0 else 1
        self.height = self.visible_count * self.item_height
        self.menu_rect.h = self.height

        pygame.draw.rect(surface, (50, 50, 50), self.menu_rect)
        pygame.draw.rect(surface, (150, 150, 150), self.menu_rect, 1)

        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Show search query if active
        if self.search_query:
            search_text = f"Search: {self.search_query}"
            search_surf = font.render(search_text, True, (200, 200, 255))
            surface.blit(search_surf, (self.menu_rect.x + 5, self.menu_rect.y - 25))

        # Show "No results" message when filtered and empty
        if self.search_query and self.total_items == 0:
            no_results_surf = font.render("No results", True, (150, 150, 150))
            surface.blit(no_results_surf, (self.menu_rect.x + 5, self.menu_rect.y + 5))
            # Draw submenu if open (shouldn't happen, but for safety)
            if self.submenu:
                self.submenu.draw(surface, font)
            return

        # Draw only visible items
        for i in range(self.visible_count):
            real_index = self.scroll_index + i
            if real_index >= self.total_items:
                break
            text, action_or_submenu = self.options[real_index]
            item_rect = pygame.Rect(self.menu_rect.x, self.menu_rect.y + i * self.item_height,
                                    self.width, self.item_height)

            # Highlight on hover
            if item_rect.collidepoint((mouse_x, mouse_y)):
                pygame.draw.rect(surface, (80, 80, 100), item_rect)

            text_surf = font.render(text, True, WHITE)
            surface.blit(text_surf, (item_rect.x + 5, item_rect.y + 5))

            # If it's a submenu, draw a small arrow indicator
            if isinstance(action_or_submenu, dict):
                arrow_surf = font.render(">", True, WHITE)
                surface.blit(arrow_surf, (item_rect.right - 20, item_rect.y + 2))

        # Draw a simple scrollbar when needed
        if self.total_items > self.visible_count:
            bar_w = 6
            bar_x = self.menu_rect.right - bar_w - 3
            bar_y = self.menu_rect.y + 3
            bar_h = self.menu_rect.h - 6
            pygame.draw.rect(surface, (90, 90, 90), (bar_x, bar_y, bar_w, bar_h))

            # Thumb height proportional to visible fraction
            thumb_h = max(10, int(bar_h * (self.visible_count / self.total_items)))
            max_scroll = self.total_items - self.visible_count
            if max_scroll > 0:
                thumb_y = bar_y + int((bar_h - thumb_h) * (self.scroll_index / max_scroll))
            else:
                thumb_y = bar_y
            pygame.draw.rect(surface, (160, 160, 160), (bar_x, thumb_y, bar_w, thumb_h))

        # Draw submenu if open
        if self.submenu:
            self.submenu.draw(surface, font)




