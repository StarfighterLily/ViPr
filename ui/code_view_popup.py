"""Code view popup window for displaying node code generation data."""
import pygame
from constants import WHITE, GREY


class CodeViewPopup:
    """Popup window that displays code generation data for a node"""
    
    def __init__(self, node, connections, pos=(100, 100)):
        """Initialize the code view popup
        
        Args:
            node: The node to display code generation data for
            connections: List of all connections in the graph
            pos: (x, y) position to display the popup (screen coordinates)
        """
        self.node = node
        self.connections = connections
        self.pos = pos
        self.width = 600
        self.max_height = 500
        self.padding = 15
        self.line_height = 20
        self.title_height = 30
        
        # Generate the code for this node
        self.code_lines = self._generate_node_code()
        
        # Calculate height based on content
        content_height = len(self.code_lines) * self.line_height + self.title_height + self.padding * 2
        self.height = min(content_height, self.max_height)
        
        # Scrolling support
        self.scroll_offset = 0
        self.max_scroll = max(0, content_height - self.height)
        
        # Create the popup rect
        self.rect = pygame.Rect(pos[0], pos[1], self.width, self.height)
        
        # Close button
        self.close_button_rect = pygame.Rect(
            self.rect.right - 30,
            self.rect.top + 5,
            25,
            25
        )
    
    def _generate_node_code(self):
        """Generate code lines for the node
        
        Returns:
            List of strings representing the code lines
        """
        lines = []
        
        # Node information
        lines.append(f"Node: {self.node.title}")
        lines.append(f"Type: {self.node.__class__.__name__}")
        lines.append(f"ID: {id(self.node)}")
        lines.append("")
        
        # Input information
        if self.node.input_sockets:
            lines.append("Inputs:")
            for i, socket in enumerate(self.node.input_sockets):
                socket_name = socket.get('name', f'Input {i}')
                accepted_types = socket.get('accepted_types', [])
                type_names = [t.name for t in accepted_types] if accepted_types else ['Any']
                
                # Check if connected
                connected_from = None
                for conn in self.connections:
                    if (conn.get('target_node') == self.node and 
                        conn.get('target_socket') == socket):
                        source_node = conn.get('source_node')
                        if source_node:
                            connected_from = source_node.title
                        break
                
                connection_str = f" <- {connected_from}" if connected_from else " (unconnected)"
                lines.append(f"  [{i}] {socket_name}: {', '.join(type_names)}{connection_str}")
            lines.append("")
        
        # Output information
        if self.node.output_sockets:
            lines.append("Outputs:")
            for i, socket in enumerate(self.node.output_sockets):
                socket_name = socket.get('name', f'Output {i}')
                output_types = socket.get('output_types', [])
                type_names = [t.name for t in output_types] if output_types else ['Any']
                
                # Check if connected
                connected_to = []
                for conn in self.connections:
                    if (conn.get('source_node') == self.node and 
                        conn.get('source_socket') == socket):
                        target_node = conn.get('target_node')
                        if target_node:
                            connected_to.append(target_node.title)
                
                connection_str = f" -> {', '.join(connected_to)}" if connected_to else " (unconnected)"
                lines.append(f"  [{i}] {socket_name}: {', '.join(type_names)}{connection_str}")
            lines.append("")
        
        # Generated code
        lines.append("Generated Code:")
        lines.append("-" * 50)
        
        try:
            # Create a temporary variable map for code generation
            variable_map = {}
            
            # Set up socket connections for code generation
            for conn in self.connections:
                to_node = conn.get('target_node')
                to_socket = conn.get('target_socket')
                from_node_id = id(conn.get('source_node'))
                
                if to_node == self.node and to_socket:
                    to_socket['connected_to'] = from_node_id
            
            # Generate code for this node
            code = self.node.generate_code(0, variable_map)
            
            if code:
                # Split into lines for display
                for line in code.split('\n'):
                    lines.append(line)
            else:
                lines.append("(No code generated)")
                
        except NotImplementedError:
            lines.append("Code generation not implemented for this node type")
        except Exception as e:
            lines.append(f"Error generating code: {str(e)}")
        
        lines.append("-" * 50)
        
        # Variable mapping info
        if hasattr(self.node, 'get_code_variable_name'):
            try:
                var_name = self.node.get_code_variable_name()
                lines.append(f"Variable name: {var_name}")
            except:
                pass
        
        # Code comment info
        if hasattr(self.node, 'get_code_comment'):
            try:
                comment = self.node.get_code_comment()
                lines.append(f"Comment: {comment}")
            except:
                pass
        
        return lines
    
    def handle_event(self, event):
        """Handle mouse events for the popup
        
        Args:
            event: pygame event
            
        Returns:
            True if the popup should be closed, False otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                # Check close button
                if self.close_button_rect.collidepoint(event.pos):
                    return True
                
                # Check if clicking outside popup
                if not self.rect.collidepoint(event.pos):
                    return True
            
            # Handle scrolling
            elif event.button == 4:  # Scroll up
                self.scroll_offset = max(0, self.scroll_offset - 20)
            elif event.button == 5:  # Scroll down
                self.scroll_offset = min(self.max_scroll, self.scroll_offset + 20)
        
        return False
    
    def draw(self, screen, font):
        """Draw the popup window
        
        Args:
            screen: pygame screen surface
            font: pygame font to use for rendering text
        """
        # Draw background
        pygame.draw.rect(screen, (40, 40, 40), self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        # Draw title bar
        title_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.title_height)
        pygame.draw.rect(screen, (60, 60, 60), title_rect)
        pygame.draw.line(screen, WHITE, 
                        (self.rect.x, self.rect.y + self.title_height),
                        (self.rect.right, self.rect.y + self.title_height), 2)
        
        # Draw title text
        title_text = f"Code Generation Data - {self.node.title}"
        title_surf = font.render(title_text, True, WHITE)
        title_text_rect = title_surf.get_rect(
            midleft=(self.rect.x + self.padding, self.rect.y + self.title_height // 2)
        )
        screen.blit(title_surf, title_text_rect)
        
        # Draw close button
        pygame.draw.rect(screen, (200, 50, 50), self.close_button_rect)
        pygame.draw.rect(screen, WHITE, self.close_button_rect, 1)
        # Draw X
        x_padding = 7
        pygame.draw.line(screen, WHITE,
                        (self.close_button_rect.left + x_padding, self.close_button_rect.top + x_padding),
                        (self.close_button_rect.right - x_padding, self.close_button_rect.bottom - x_padding), 2)
        pygame.draw.line(screen, WHITE,
                        (self.close_button_rect.right - x_padding, self.close_button_rect.top + x_padding),
                        (self.close_button_rect.left + x_padding, self.close_button_rect.bottom - x_padding), 2)
        
        # Create clipping rect for content area
        content_rect = pygame.Rect(
            self.rect.x + self.padding,
            self.rect.y + self.title_height + self.padding,
            self.rect.width - self.padding * 2,
            self.rect.height - self.title_height - self.padding * 2
        )
        
        # Draw content with scrolling
        y_offset = content_rect.y - self.scroll_offset
        
        for line in self.code_lines:
            if y_offset >= content_rect.y - self.line_height and y_offset < content_rect.bottom:
                line_surf = font.render(line, True, WHITE)
                # Clip the text if it's too long
                if line_surf.get_width() > content_rect.width:
                    # Render with ellipsis
                    line = line[:80] + "..."
                    line_surf = font.render(line, True, WHITE)
                screen.blit(line_surf, (content_rect.x, y_offset))
            
            y_offset += self.line_height
        
        # Draw scrollbar if needed
        if self.max_scroll > 0:
            scrollbar_x = self.rect.right - 10
            scrollbar_y = self.rect.y + self.title_height + 5
            scrollbar_height = self.rect.height - self.title_height - 10
            
            # Background
            pygame.draw.rect(screen, (80, 80, 80),
                           (scrollbar_x, scrollbar_y, 8, scrollbar_height))
            
            # Thumb
            thumb_height = max(20, scrollbar_height * (self.height - self.title_height) / (self.height - self.title_height + self.max_scroll))
            thumb_y = scrollbar_y + (scrollbar_height - thumb_height) * (self.scroll_offset / self.max_scroll)
            pygame.draw.rect(screen, (150, 150, 150),
                           (scrollbar_x, thumb_y, 8, thumb_height))
        
        # Draw scroll hint if there's more content
        if self.max_scroll > 0:
            hint_text = "Scroll to see more"
            hint_surf = font.render(hint_text, True, (150, 150, 150))
            hint_rect = hint_surf.get_rect(
                bottomright=(self.rect.right - 15, self.rect.bottom - 5)
            )
            screen.blit(hint_surf, hint_rect)
