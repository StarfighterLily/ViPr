"""
Graph View Popup - Displays the internal structure of a SubGraphNode
"""
import pygame
from constants import WHITE, GREY, CONNECTION_COLOR, RED


class GraphViewPopup:
    """A popup window that displays a subgraph's internal nodes and connections"""
    
    def __init__(self, subgraph_node, pos=(100, 100)):
        """Initialize the graph view popup
        
        Args:
            subgraph_node: The SubGraphNode to display the internal graph for
            pos: (x, y) position to display the popup (screen coordinates)
        """
        self.subgraph_node = subgraph_node
        self.pos = pos
        self.width = 700
        self.height = 600
        self.padding = 15
        
        # Create the popup rect
        self.rect = pygame.Rect(pos[0], pos[1], self.width, self.height)
        
        # Close button
        self.close_button_rect = pygame.Rect(
            self.rect.right - 30,
            self.rect.top + 5,
            25,
            25
        )
        
        # Calculate the view area for the graph
        self.title_height = 40
        self.view_area = pygame.Rect(
            self.rect.left + self.padding,
            self.rect.top + self.title_height,
            self.rect.width - 2 * self.padding,
            self.rect.height - self.title_height - self.padding
        )
        
        # Scrolling and panning support
        self.offset_x = 0
        self.offset_y = 0
        self.dragging = False
        self.drag_start_pos = None
        self.drag_start_offset = None
        
    def handle_event(self, event):
        """Handle events for the popup
        
        Args:
            event: Pygame event
            
        Returns:
            True if the popup should close, False otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Check for close button click
            if self.close_button_rect.collidepoint(event.pos):
                return True
            
            # Start dragging if clicking inside view area
            if self.view_area.collidepoint(event.pos):
                if event.button == 1:  # Left click
                    self.dragging = True
                    self.drag_start_pos = event.pos
                    self.drag_start_offset = (self.offset_x, self.offset_y)
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click release
                self.dragging = False
                self.drag_start_pos = None
                self.drag_start_offset = None
                
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging and self.drag_start_pos and self.drag_start_offset:
                # Update offsets based on drag
                dx = event.pos[0] - self.drag_start_pos[0]
                dy = event.pos[1] - self.drag_start_pos[1]
                self.offset_x = self.drag_start_offset[0] + dx
                self.offset_y = self.drag_start_offset[1] + dy
                
        elif event.type == pygame.MOUSEWHEEL:
            # Zoom support via mouse wheel (optional, can be enhanced later)
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                # For now, just use it for panning vertically
                self.offset_y += event.y * 20
                
        return False
    
    def draw(self, screen, font):
        """Draw the popup
        
        Args:
            screen: Pygame screen to draw on
            font: Font to use for text
        """
        # Draw semi-transparent background overlay
        overlay = pygame.Surface((screen.get_width(), screen.get_height()))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Draw popup background
        pygame.draw.rect(screen, GREY, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        # Draw title
        title_text = f"Internal Graph: {self.subgraph_node.subgraph_name}"
        title_surface = font.render(title_text, True, WHITE)
        screen.blit(title_surface, (self.rect.left + self.padding, self.rect.top + 10))
        
        # Draw close button
        pygame.draw.rect(screen, RED, self.close_button_rect)
        pygame.draw.rect(screen, WHITE, self.close_button_rect, 1)
        close_text = font.render("X", True, WHITE)
        close_text_rect = close_text.get_rect(center=self.close_button_rect.center)
        screen.blit(close_text, close_text_rect)
        
        # Create a clipping rect for the view area
        screen.set_clip(self.view_area)
        
        # Draw the internal graph
        self._draw_internal_graph(screen, font)
        
        # Reset clipping
        screen.set_clip(None)
        
        # Draw border around view area
        pygame.draw.rect(screen, WHITE, self.view_area, 1)
        
        # Draw instructions
        instructions = "Left-click and drag to pan"
        instr_surface = font.render(instructions, True, WHITE)
        screen.blit(instr_surface, (self.rect.left + self.padding, self.rect.bottom - 25))
    
    def _draw_internal_graph(self, screen, font):
        """Draw the internal nodes and connections
        
        Args:
            screen: Pygame screen to draw on
            font: Font to use for text
        """
        if not self.subgraph_node.subgraph_nodes:
            # Draw "empty graph" message
            empty_text = font.render("(Empty Graph)", True, WHITE)
            text_rect = empty_text.get_rect(center=self.view_area.center)
            screen.blit(empty_text, text_rect)
            return
        
        # Calculate base position in view area
        base_x = self.view_area.left + self.offset_x
        base_y = self.view_area.top + self.offset_y
        
        # Draw connections first (so they appear behind nodes)
        for conn in self.subgraph_node.subgraph_connections:
            source_node = conn.get('source_node')
            target_node = conn.get('target_node')
            
            # Find the actual node objects
            if source_node in self.subgraph_node.subgraph_nodes and target_node in self.subgraph_node.subgraph_nodes:
                # Get positions (using the node's rect position offset by our view position)
                source_pos = (source_node.rect.centerx + base_x, source_node.rect.centery + base_y)
                target_pos = (target_node.rect.centerx + base_x, target_node.rect.centery + base_y)
                
                # Draw connection line
                pygame.draw.line(screen, CONNECTION_COLOR, source_pos, target_pos, 2)
        
        # Draw nodes
        for node in self.subgraph_node.subgraph_nodes:
            # Calculate node position in view area
            node_x = node.rect.x + base_x
            node_y = node.rect.y + base_y
            
            # Create a temporary rect for drawing
            temp_rect = pygame.Rect(node_x, node_y, node.rect.width, node.rect.height)
            
            # Draw node body with a default color (dark gray)
            node_color = (60, 60, 70)
            pygame.draw.rect(screen, node_color, temp_rect)
            pygame.draw.rect(screen, WHITE, temp_rect, 1)
            
            # Draw node title
            title_surface = font.render(node.title, True, WHITE)
            title_rect = title_surface.get_rect(center=(temp_rect.centerx, temp_rect.centery))
            screen.blit(title_surface, title_rect)
            
            # Draw input sockets
            for i, sock in enumerate(node.input_sockets):
                sock_y = temp_rect.top + 20 + i * 20
                sock_rect = pygame.Rect(temp_rect.left - 5, sock_y - 5, 10, 10)
                pygame.draw.circle(screen, WHITE, sock_rect.center, 5)
                
            # Draw output sockets
            for i, sock in enumerate(node.output_sockets):
                sock_y = temp_rect.top + 20 + i * 20
                sock_rect = pygame.Rect(temp_rect.right - 5, sock_y - 5, 10, 10)
                pygame.draw.circle(screen, WHITE, sock_rect.center, 5)
