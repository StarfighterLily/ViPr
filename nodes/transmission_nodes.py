"""Send and Receive nodes for wireless connections"""
import pygame
from nodes.base import Node
from type_system.value_types import AnyType


class SendNode(Node):
    """Node that sends a value to all ReceiveNodes with matching label"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Send")
        self.add_input("value", [AnyType()])
        self.label = "A"  # Default label
        self.editing_label = False
        self.label_input_text = self.label
        self.last_label_click_time = 0
        self._update_socket_positions()

    def compute(self):
        """Pass through the input value - actual transmission happens at app level"""
        # Get the typed input value directly (don't unwrap it)
        typed_value = self._get_input_value(0, default=None)
        
        # Store the value with the label for receivers to pick up
        self.values["transmitted"] = typed_value

    def handle_event(self, event, global_state, connections):
        """Handle label editing events"""
        # Handle label editing
        if self.editing_label:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.label = self.label_input_text.strip()
                    if not self.label:
                        self.label = "A"
                    self.editing_label = False
                    return True
                elif event.key == pygame.K_ESCAPE:
                    self.label_input_text = self.label
                    self.editing_label = False
                    return True
                elif event.key == pygame.K_BACKSPACE:
                    self.label_input_text = self.label_input_text[:-1]
                    return True
                else:
                    if len(self.label_input_text) < 20 and event.unicode.isprintable():
                        self.label_input_text += event.unicode
                    return True
            
            if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
                self.label = self.label_input_text.strip()
                if not self.label:
                    self.label = "A"
                self.editing_label = False
                return True
        
        # Check for double-click on label area to edit
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                label_area = pygame.Rect(
                    self.rect.x + 5,
                    self.rect.y + 30,
                    self.rect.width - 10,
                    30
                )
                if label_area.collidepoint(event.pos):
                    current_time = pygame.time.get_ticks()
                    if current_time - self.last_label_click_time < 500:
                        self.editing_label = True
                        self.label_input_text = self.label
                        self.is_dragging = False
                        return True
                    self.last_label_click_time = current_time
        
        return super().handle_event(event, global_state, connections)

    def draw(self, surface, font):
        """Draw the send node with label"""
        super().draw(surface, font)
        
        # Draw label area
        label_area = pygame.Rect(
            self.rect.x + 5,
            self.rect.y + 30,
            self.rect.width - 10,
            30
        )
        
        # Draw label box
        pygame.draw.rect(surface, (40, 40, 50), label_area)
        pygame.draw.rect(surface, (100, 100, 120), label_area, 1)
        
        # Draw label text
        if self.editing_label:
            label_text = self.label_input_text + "|"
            label_surf = font.render(label_text, True, (255, 255, 100))
        else:
            label_surf = font.render(f"Label: {self.label}", True, (200, 200, 200))
        
        label_rect = label_surf.get_rect(center=label_area.center)
        surface.blit(label_surf, label_rect)

    def get_code_variable_name(self):
        return f"send_{self.label.lower().replace(' ', '_')}"
    
    def get_code_comment(self):
        return f"Send value to label '{self.label}'"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for send node"""
        in_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = {in_var}"
        return code


class ReceiveNode(Node):
    """Node that receives a value from SendNodes with matching label"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Receive")
        self.add_output("value", [AnyType()])
        self.label = "A"  # Default label
        self.editing_label = False
        self.label_input_text = self.label
        self.last_label_click_time = 0
        self._update_socket_positions()
        self.received_value = None

    def compute(self):
        """Output the received value - actual reception happens at app level"""
        # The value is set by the application before compute is called
        self.values["value"] = self.received_value

    def handle_event(self, event, global_state, connections):
        """Handle label editing events"""
        # Handle label editing
        if self.editing_label:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.label = self.label_input_text.strip()
                    if not self.label:
                        self.label = "A"
                    self.editing_label = False
                    return True
                elif event.key == pygame.K_ESCAPE:
                    self.label_input_text = self.label
                    self.editing_label = False
                    return True
                elif event.key == pygame.K_BACKSPACE:
                    self.label_input_text = self.label_input_text[:-1]
                    return True
                else:
                    if len(self.label_input_text) < 20 and event.unicode.isprintable():
                        self.label_input_text += event.unicode
                    return True
            
            if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
                self.label = self.label_input_text.strip()
                if not self.label:
                    self.label = "A"
                self.editing_label = False
                return True
        
        # Check for double-click on label area to edit
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                label_area = pygame.Rect(
                    self.rect.x + 5,
                    self.rect.y + 30,
                    self.rect.width - 10,
                    30
                )
                if label_area.collidepoint(event.pos):
                    current_time = pygame.time.get_ticks()
                    if current_time - self.last_label_click_time < 500:
                        self.editing_label = True
                        self.label_input_text = self.label
                        self.is_dragging = False
                        return True
                    self.last_label_click_time = current_time
        
        return super().handle_event(event, global_state, connections)

    def draw(self, surface, font):
        """Draw the receive node with label"""
        super().draw(surface, font)
        
        # Draw label area
        label_area = pygame.Rect(
            self.rect.x + 5,
            self.rect.y + 30,
            self.rect.width - 10,
            30
        )
        
        # Draw label box
        pygame.draw.rect(surface, (40, 40, 50), label_area)
        pygame.draw.rect(surface, (100, 100, 120), label_area, 1)
        
        # Draw label text
        if self.editing_label:
            label_text = self.label_input_text + "|"
            label_surf = font.render(label_text, True, (255, 255, 100))
        else:
            label_surf = font.render(f"Label: {self.label}", True, (200, 200, 200))
        
        label_rect = label_surf.get_rect(center=label_area.center)
        surface.blit(label_surf, label_rect)

    def get_code_variable_name(self):
        return f"receive_{self.label.lower().replace(' ', '_')}"
    
    def get_code_comment(self):
        return f"Receive value from label '{self.label}'"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for receive node"""
        # Find the corresponding send node
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = send_{self.label.lower().replace(' ', '_')}"
        return code
