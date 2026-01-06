# Cellular Automata Nodes

Cellular automata are computational models where a grid of cells evolve over time based on simple local rules. ViPr includes comprehensive cellular automata nodes for educational and practical use.

## Overview of Nodes

### 1. **Game of Life** (`GameOfLifeNode`)
Conway's Game of Life - the most famous cellular automaton.

**Rules:**
- Any live cell with 2-3 live neighbors survives to the next generation
- Any dead cell with exactly 3 live neighbors becomes alive
- All other cells die or stay dead

**Inputs:**
- `grid`: 2D array where 1 = alive, 0 = dead

**Outputs:**
- `next_gen`: The next generation of the grid

**Boundary Behavior:** Dead cells at edges (non-toroidal)

**Example Patterns:**
- **Block** (still life): 2x2 square remains stable
- **Blinker** (period 2): Alternates between vertical and horizontal line
- **Glider**: Moves diagonally across the grid

### 2. **1D Automaton** (`ElementaryCellularAutomataNode`)
Wolfram's elementary cellular automata - 1D systems with simple rule numbering.

**Rules:**
Rules are numbered 0-255. Each number encodes the output for all 8 possible 3-cell neighborhoods:
```
Neighborhoods:  111 110 101 100 011 010 001 000
Rule 30 bits:    0   0   0   1   1   1   1   0
```

**Inputs:**
- `state`: 1D array (list of 0s and 1s)
- `rule_num`: Rule number (0-255)

**Outputs:**
- `next_state`: Next generation of the state

**Boundary Behavior:** Toroidal wrapping (edges connect)

**Notable Rules:**
- **Rule 30**: Chaotic behavior, used for pseudorandom number generation
- **Rule 110**: Universal computation (Turing complete)
- **Rule 255**: All cells become alive
- **Rule 0**: All cells die

### 3. **Totalistic CA** (`TotalisticAutomataNode`)
2D cellular automaton with customizable birth and survival rules.

Like Game of Life but with user-defined rules. Cells are born when neighbor count is in the birth set, and survive when neighbor count is in the survival set.

**Inputs:**
- `grid`: 2D array (1 = alive, 0 = dead)
- `birth_rule`: Comma-separated neighbor counts for birth (e.g., "3")
- `survival_rule`: Comma-separated neighbor counts for survival (e.g., "2,3")

**Outputs:**
- `next_gen`: Next generation grid

**Examples:**
- GameOfLife equivalent: birth="3", survival="2,3"
- High Life variant: birth="3,6", survival="2,3"
- Diamoeba: birth="3,5,6,7,8", survival="5,6,7,8"

**Boundary Behavior:** Toroidal wrapping

### 4. **Random Grid** (`RandomInitGridNode`)
Generates random initial states for cellular automata.

**Inputs:**
- `width`: Grid width in cells
- `height`: Grid height in cells
- `density`: Proportion of live cells (0.0 to 1.0)

**Outputs:**
- `grid`: Random 2D grid

**Use Case:** Initialize CA experiments with random starting conditions.

### 5. **CA Steps** (`CAStepCounterNode`)
Iteratively applies cellular automaton rules for N generations.

**Inputs:**
- `grid`: Initial grid
- `steps`: Number of generations to compute
- `generator`: Reserved for future use (currently uses Game of Life internally)

**Outputs:**
- `final_grid`: Grid after all steps
- `history`: List of all intermediate grids

**Use Case:** Efficiently run multi-generation simulations and analyze the entire history.

### 6. **CA Visualize** (`CAVisualizerNode`)
Converts a CA grid to a readable text visualization.

**Inputs:**
- `grid`: 2D array
- `alive_char`: Character for live cells (default: "█")
- `dead_char`: Character for dead cells (default: "·")

**Outputs:**
- `visual`: Multi-line string representation of the grid

**Use Case:** Debug grids, create ASCII art, prepare for display output.

## Practical Workflows

### Example 1: Explore Game of Life
1. Create a **Matrix** input node with a custom pattern
2. Connect to **Game of Life** node
3. Connect output to **CA Steps** (10 steps)
4. View `final_grid` output
5. Connect `final_grid` to **CA Visualize** to see ASCII art

### Example 2: Randomized CA Experiments
1. **Random Grid** (32x32, density=0.3)
2. Connect to **Totalistic CA** with custom rules
3. **CA Steps** for 20 generations
4. View history to see evolution

### Example 3: Rule 30 Pattern Analysis
1. Create **Array** input: `[0,0,0,0,1,0,0,0,0]`
2. Connect to **1D Automaton** (rule=30)
3. Create **CA Steps** with 50 steps
4. Visualize the triangle pattern that emerges

## Technical Notes

### Computational Complexity
- Game of Life: O(width × height) per generation
- 1D Automaton: O(length) per generation
- Totalistic CA: O(width × height × 9) per generation (checks 9 neighbors)
- CA Steps: O(steps × width × height) total

### Boundary Conditions
- **Game of Life**: Non-toroidal (dead cells at boundaries)
- **1D Automaton**: Toroidal (wrapping)
- **Totalistic CA**: Toroidal (wrapping)

Toroidal boundaries mean edge cells "wrap around" to connect to the opposite edge, which matters especially on small grids.

### Code Generation
All nodes support Python code export via Ctrl+Click:

**Game of Life export example:**
```python
def _conway_gol(grid):
    if not grid or not grid[0]:
        return grid
    height, width = len(grid), len(grid[0])
    next_gen = [[0] * width for _ in range(height)]
    for row in range(height):
        for col in range(width):
            neighbors = sum(
                grid[row + dr][col + dc]
                for dr in [-1, 0, 1] for dc in [-1, 0, 1]
                if (dr, dc) != (0, 0) and 0 <= row + dr < height and 0 <= col + dc < width
            )
            if (grid[row][col] and neighbors in (2, 3)) or (not grid[row][col] and neighbors == 3):
                next_gen[row][col] = 1
    return next_gen
gol_next_gen = _conway_gol(grid)
```

## Educational Applications

- **Computer Science**: Study computational models, emergent complexity
- **Mathematics**: Explore pattern formation, fractals
- **Biology**: Model population dynamics
- **Art**: Generate procedural patterns
- **Physics**: Study phase transitions and critical phenomena

## References

- Conway's Game of Life: https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life
- Wolfram Elementary CA: https://www.wolframalpha.com/input/?i=rule+30
- CA Classification: https://en.wikipedia.org/wiki/Cellular_automaton#Classifying_rules

## Testing

Run cellular automata tests:
```powershell
python -m pytest tests/test_cellular_automata_nodes.py -v
```

Tests verify:
- Still lifes remain stable
- Blinker oscillation patterns
- Empty grid behavior
- Wolfram rule implementations
- Grid generation dimensions
- Visualization accuracy
