"""Cellular Automata Nodes for ViPr

Implementations of cellular automata including:
- Conway's Game of Life (most famous)
- Elementary Cellular Automata (1D, rule-based)
- 2D rule-based cellular automata
"""

from nodes.base import Node
from type_system import IntType, FloatType, ArrayType, MatrixType, StringType, BoolType, TypedValue, create_error_value
import copy


class GameOfLifeNode(Node):
    """Conway's Game of Life - Classic cellular automaton
    
    Rules:
    1. Any live cell with 2-3 live neighbors survives
    2. Any dead cell with exactly 3 live neighbors becomes alive
    3. All other cells die or stay dead
    
    Input: 2D array (matrix) of 1s (alive) and 0s (dead)
    Output: Next generation as 2D array
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Game of Life")
        self.add_input("grid", [MatrixType(), ArrayType()])
        self.add_output("next_gen", [MatrixType(), ArrayType()])
        self._update_socket_positions()
    
    def _count_neighbors(self, grid, row, col):
        """Count live neighbors for a cell (with dead cells at boundaries)"""
        count = 0
        height = len(grid)
        width = len(grid[0]) if height > 0 else 0
        
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                neighbor_row = row + dr
                neighbor_col = col + dc
                # Check bounds (no wrapping)
                if 0 <= neighbor_row < height and 0 <= neighbor_col < width:
                    if grid[neighbor_row][neighbor_col]:
                        count += 1
        return count
    
    def compute(self):
        error, grid = self.get_inputs_safely(0)
        if error:
            self.values["next_gen"] = error
            return
        
        try:
            # Ensure grid is properly formatted
            if not grid or not grid[0]:
                self.set_output_safely("next_gen", grid, ArrayType())
                return
            
            # Deep copy to avoid modifying input
            grid = [list(row) for row in grid]
            height = len(grid)
            width = len(grid[0])
            
            # Create next generation
            next_gen = [[0] * width for _ in range(height)]
            
            for row in range(height):
                for col in range(width):
                    live_neighbors = self._count_neighbors(grid, row, col)
                    current_cell = grid[row][col]
                    
                    # Apply Conway's rules
                    if current_cell and live_neighbors in (2, 3):
                        next_gen[row][col] = 1  # Survival
                    elif not current_cell and live_neighbors == 3:
                        next_gen[row][col] = 1  # Birth
                    # All other cells remain or become dead
            
            self.set_output_safely("next_gen", next_gen, ArrayType())
        
        except (TypeError, IndexError, ValueError) as e:
            self.values["next_gen"] = create_error_value(
                f"Game of Life error: {str(e)}", self
            )
    
    def get_code_variable_name(self):
        return "gol_next_gen"
    
    def generate_code(self, indent_level, variable_map):
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "grid")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"""{indent}def _conway_gol(grid):
{indent}    if not grid or not grid[0]:
{indent}        return grid
{indent}    height, width = len(grid), len(grid[0])
{indent}    next_gen = [[0] * width for _ in range(height)]
{indent}    for row in range(height):
{indent}        for col in range(width):
{indent}            neighbors = sum(
{indent}                grid[row + dr][col + dc]
{indent}                for dr in [-1, 0, 1] for dc in [-1, 0, 1]
{indent}                if (dr, dc) != (0, 0) and 0 <= row + dr < height and 0 <= col + dc < width
{indent}            )
{indent}            if (grid[row][col] and neighbors in (2, 3)) or (not grid[row][col] and neighbors == 3):
{indent}                next_gen[row][col] = 1
{indent}    return next_gen
{indent}{output_var} = _conway_gol({input_var})
"""
        return code


class ElementaryCellularAutomataNode(Node):
    """1D Elementary Cellular Automaton with Wolfram rule numbering
    
    Input: Initial state (1D array of 0s and 1s), rule number (0-255)
    Output: Next generation
    
    Rules are numbered 0-255 based on the 8 possible 3-cell neighborhoods.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, title="1D Automaton")
        self.add_input("state", [ArrayType()])
        self.add_input("rule_num", [IntType()])
        self.add_output("next_state", [ArrayType()])
        self._update_socket_positions()
    
    def _get_rule_lookup(self, rule_num):
        """Convert rule number to lookup table"""
        # Rule number encodes the output for each of 8 neighborhood patterns
        rule_lookup = {}
        for pattern in range(8):
            rule_lookup[pattern] = (rule_num >> pattern) & 1
        return rule_lookup
    
    def compute(self):
        error, state, rule_num = self.get_inputs_safely(0, 1, defaults=[None, 30])
        if error:
            self.values["next_state"] = error
            return
        
        try:
            # Validate inputs
            if not isinstance(state, list) or not all(isinstance(x, (int, bool)) for x in state):
                raise ValueError("State must be array of 0s and 1s")
            if not isinstance(rule_num, int) or not (0 <= rule_num <= 255):
                raise ValueError("Rule number must be 0-255")
            
            # Normalize state to binary
            state = [1 if x else 0 for x in state]
            rule_lookup = self._get_rule_lookup(rule_num)
            
            # Compute next generation with periodic boundary conditions
            length = len(state)
            next_state = [0] * length
            
            for i in range(length):
                left = state[(i - 1) % length]
                center = state[i]
                right = state[(i + 1) % length]
                
                # Combine into 3-bit pattern (left, center, right)
                pattern = (left << 2) | (center << 1) | right
                next_state[i] = rule_lookup[pattern]
            
            self.set_output_safely("next_state", next_state, ArrayType())
        
        except (TypeError, ValueError) as e:
            self.values["next_state"] = create_error_value(
                f"1D Automaton error: {str(e)}", self
            )
    
    def get_code_variable_name(self):
        return "ca_1d_next"
    
    def generate_code(self, indent_level, variable_map):
        state_var = variable_map.get(self.input_sockets[0].get('connected_to'), "state")
        rule_var = variable_map.get(self.input_sockets[1].get('connected_to'), "30")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"""{indent}def _elementary_ca(state, rule_num):
{indent}    rule_lookup = {{i: (rule_num >> i) & 1 for i in range(8)}}
{indent}    length = len(state)
{indent}    next_state = [0] * length
{indent}    for i in range(length):
{indent}        pattern = ((state[(i-1) % length] << 2) | 
{indent}                   (state[i] << 1) | 
{indent}                   state[(i+1) % length])
{indent}        next_state[i] = rule_lookup[pattern]
{indent}    return next_state
{indent}{output_var} = _elementary_ca({state_var}, {rule_var})
"""
        return code


class TotalisticAutomataNode(Node):
    """2D Totalistic Cellular Automaton
    
    Similar to Game of Life but uses custom birth/survival rules.
    Input: grid (2D array), birth_rule (comma-separated neighbor counts), 
           survival_rule (comma-separated neighbor counts)
    Output: Next generation
    
    Example: birth_rule="3", survival_rule="2,3" (equivalent to Game of Life)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="Totalistic CA")
        self.add_input("grid", [MatrixType(), ArrayType()])
        self.add_input("birth_rule", [StringType()])
        self.add_input("survival_rule", [StringType()])
        self.add_output("next_gen", [ArrayType()])
        self._update_socket_positions()
    
    def _parse_rule(self, rule_str):
        """Parse comma-separated rule string into set of integers"""
        try:
            return set(int(x.strip()) for x in rule_str.split(',') if x.strip().isdigit())
        except ValueError:
            raise ValueError(f"Invalid rule format: {rule_str}")
    
    def _count_neighbors(self, grid, row, col):
        """Count live neighbors (toroidal wrapping)"""
        count = 0
        height = len(grid)
        width = len(grid[0]) if height > 0 else 0
        
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                neighbor_row = (row + dr) % height
                neighbor_col = (col + dc) % width
                if grid[neighbor_row][neighbor_col]:
                    count += 1
        return count
    
    def compute(self):
        error, grid, birth_rule, survival_rule = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "3", "2,3"]
        )
        if error:
            self.values["next_gen"] = error
            return
        
        try:
            if not grid or not grid[0]:
                self.set_output_safely("next_gen", grid, ArrayType())
                return
            
            birth_set = self._parse_rule(birth_rule)
            survival_set = self._parse_rule(survival_rule)
            
            # Deep copy grid
            grid = [list(row) for row in grid]
            height = len(grid)
            width = len(grid[0])
            
            next_gen = [[0] * width for _ in range(height)]
            
            for row in range(height):
                for col in range(width):
                    live_neighbors = self._count_neighbors(grid, row, col)
                    current_cell = grid[row][col]
                    
                    if current_cell and live_neighbors in survival_set:
                        next_gen[row][col] = 1
                    elif not current_cell and live_neighbors in birth_set:
                        next_gen[row][col] = 1
            
            self.set_output_safely("next_gen", next_gen, ArrayType())
        
        except (TypeError, ValueError) as e:
            self.values["next_gen"] = create_error_value(
                f"Totalistic CA error: {str(e)}", self
            )
    
    def get_code_variable_name(self):
        return "totalistic_next"
    
    def generate_code(self, indent_level, variable_map):
        grid_var = variable_map.get(self.input_sockets[0].get('connected_to'), "grid")
        birth_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"3"')
        survival_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"2,3"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"""{indent}def _totalistic_ca(grid, birth_rule, survival_rule):
{indent}    birth_set = set(int(x.strip()) for x in birth_rule.split(','))
{indent}    survival_set = set(int(x.strip()) for x in survival_rule.split(','))
{indent}    height, width = len(grid), len(grid[0])
{indent}    next_gen = [[0] * width for _ in range(height)]
{indent}    for row in range(height):
{indent}        for col in range(width):
{indent}            neighbors = sum(
{indent}                grid[(row + dr) % height][(col + dc) % width]
{indent}                for dr in [-1, 0, 1] for dc in [-1, 0, 1]
{indent}                if (dr, dc) != (0, 0)
{indent}            )
{indent}            if (grid[row][col] and neighbors in survival_set) or (not grid[row][col] and neighbors in birth_set):
{indent}                next_gen[row][col] = 1
{indent}    return next_gen
{indent}{output_var} = _totalistic_ca({grid_var}, {birth_var}, {survival_var})
"""
        return code


class RandomInitGridNode(Node):
    """Generate random initial grid for cellular automata
    
    Input: width, height, density (0-1, proportion of live cells)
    Output: 2D array with random initial state
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, title="Random Grid")
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("density", [FloatType()])
        self.add_output("grid", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, width, height, density = self.get_inputs_safely(
            0, 1, 2, defaults=[32, 32, 0.3]
        )
        if error:
            self.values["grid"] = error
            return
        
        try:
            width = max(1, int(width))
            height = max(1, int(height))
            density = max(0, min(1, float(density)))
            
            import random
            grid = [
                [1 if random.random() < density else 0 for _ in range(width)]
                for _ in range(height)
            ]
            
            self.set_output_safely("grid", grid, ArrayType())
        
        except (TypeError, ValueError) as e:
            self.values["grid"] = create_error_value(
                f"Grid generation error: {str(e)}", self
            )
    
    def get_code_variable_name(self):
        return "random_grid"
    
    def generate_code(self, indent_level, variable_map):
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "32")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "32")
        density_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.3")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"""{indent}import random
{indent}{output_var} = [
{indent}    [1 if random.random() < {density_var} else 0 for _ in range({width_var})]
{indent}    for _ in range({height_var})
{indent}]
"""
        return code


class CAStepCounterNode(Node):
    """Run cellular automaton for N generations
    
    Input: Initial grid, number of steps, rule function node output
    Output: List of grids (one per generation) or final grid
    
    This node allows iterative application of CA rules.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="CA Steps")
        self.add_input("grid", [ArrayType()])
        self.add_input("steps", [IntType()])
        self.add_input("generator", [ArrayType()])
        self.add_output("final_grid", [ArrayType()])
        self.add_output("history", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, grid, steps, generator = self.get_inputs_safely(
            0, 1, 2, defaults=[None, 10, None]
        )
        if error:
            self.values["final_grid"] = error
            self.values["history"] = error
            return
        
        try:
            steps = max(0, min(1000, int(steps)))  # Clamp to reasonable range
            
            if not grid or not grid[0]:
                self.set_output_safely("final_grid", grid, ArrayType())
                self.set_output_safely("history", [grid], ArrayType())
                return
            
            # Since we can't directly call the generator node, we'll use Game of Life logic
            # as a fallback (in practice, this would be connected from a CA node output)
            current = [list(row) for row in grid]
            history = [copy.deepcopy(current)]
            
            for _ in range(steps):
                # Apply Game of Life rules
                height, width = len(current), len(current[0])
                next_gen = [[0] * width for _ in range(height)]
                
                for row in range(height):
                    for col in range(width):
                        neighbors = sum(
                            current[(row + dr) % height][(col + dc) % width]
                            for dr in [-1, 0, 1] for dc in [-1, 0, 1]
                            if (dr, dc) != (0, 0)
                        )
                        if (current[row][col] and neighbors in (2, 3)) or (not current[row][col] and neighbors == 3):
                            next_gen[row][col] = 1
                
                current = next_gen
                history.append(copy.deepcopy(current))
            
            self.set_output_safely("final_grid", current, ArrayType())
            self.set_output_safely("history", history, ArrayType())
        
        except (TypeError, ValueError, IndexError) as e:
            error_val = create_error_value(f"CA Steps error: {str(e)}", self)
            self.values["final_grid"] = error_val
            self.values["history"] = error_val
    
    def get_code_variable_name(self):
        return "ca_history"


class CAVisualizerNode(Node):
    """Convert CA grid to displayable format
    
    Input: 2D grid (0s and 1s)
    Output: String representation or formatted output for display
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="CA Visualize")
        self.add_input("grid", [ArrayType()])
        self.add_input("alive_char", [StringType()])
        self.add_input("dead_char", [StringType()])
        self.add_output("visual", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, grid, alive_char, dead_char = self.get_inputs_safely(
            0, 1, 2, defaults=[None, "█", "·"]
        )
        if error:
            self.values["visual"] = error
            return
        
        try:
            if not grid or not grid[0]:
                self.set_output_safely("visual", "", StringType())
                return
            
            # Take only first character if longer strings provided
            alive = str(alive_char)[0] if alive_char else "█"
            dead = str(dead_char)[0] if dead_char else "·"
            
            lines = []
            for row in grid:
                line = "".join(alive if cell else dead for cell in row)
                lines.append(line)
            
            visual = "\n".join(lines)
            self.set_output_safely("visual", visual, StringType())
        
        except (TypeError, ValueError) as e:
            self.values["visual"] = create_error_value(
                f"Visualization error: {str(e)}", self
            )
    
    def get_code_variable_name(self):
        return "ca_visual"
    
    def generate_code(self, indent_level, variable_map):
        grid_var = variable_map.get(self.input_sockets[0].get('connected_to'), "grid")
        alive_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"█"')
        dead_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"·"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"""{indent}{output_var} = "\\n".join(
{indent}    "".join({alive_var}[0] if cell else {dead_var}[0] for cell in row)
{indent}    for row in {grid_var}
{indent})
"""
        return code
