# Game Nodes - User Guide

Game nodes in ViPr provide building blocks for creating 2D game mechanics, physics simulations, and interactive visualizations. These nodes handle physics, collision detection, vector mathematics, and sprite management.

## Overview

The game nodes are organized into four categories:
1. **Physics** - Motion and forces
2. **Vector Math** - Vector operations
3. **Collision Detection** - Spatial queries
4. **Sprites/Entities** - Game object structures

All game nodes support:
- ✅ Full code generation (export to standalone Python)
- ✅ Frame-rate independent physics (delta time)
- ✅ Both scalar and vector operations (where applicable)
- ✅ Non-destructive operations (creates copies, doesn't mutate)

## Physics Nodes

### Apply Velocity
Updates position based on velocity and time.

**Formula**: `new_position = position + velocity * delta_time`

**Inputs**:
- `position` (Float/Int/Array/Tuple): Current position (scalar or vector)
- `velocity` (Float/Int/Array/Tuple): Velocity (scalar or vector)
- `delta_time` (Float/Int): Time step (typically 1/60 for 60 FPS)

**Outputs**:
- `new_position` (Float/Array/Tuple): Updated position

**Example**:
```
position: [100, 200]
velocity: [10, -5]
delta_time: 0.016

Result: [100.16, 199.92]
```

### Apply Acceleration
Updates velocity based on acceleration and time.

**Formula**: `new_velocity = velocity + acceleration * delta_time`

**Inputs**:
- `velocity` (Float/Int/Array/Tuple): Current velocity
- `acceleration` (Float/Int/Array/Tuple): Acceleration
- `delta_time` (Float/Int): Time step

**Outputs**:
- `new_velocity` (Float/Array/Tuple): Updated velocity

**Example**:
```
velocity: [10, 0]
acceleration: [0, 9.8]  # Gravity
delta_time: 1.0

Result: [10, 9.8]
```

### Gravity
Applies gravitational acceleration to vertical velocity.

**Inputs**:
- `velocity_y` (Float/Int): Current vertical velocity
- `gravity` (Float/Int): Gravitational constant (default 9.8)
- `delta_time` (Float/Int): Time step

**Outputs**:
- `new_velocity_y` (Float): Updated vertical velocity

**Example**:
```
velocity_y: 0
gravity: 9.8
delta_time: 1.0

Result: 9.8
```

### Apply Friction
Applies friction damping to velocity.

**Formula**: `new_velocity = velocity * (1 - friction * delta_time)` (clamped to [0, 1])

**Inputs**:
- `velocity` (Float/Int/Array/Tuple): Current velocity
- `friction` (Float/Int): Friction coefficient (0-1)
- `delta_time` (Float/Int): Time step

**Outputs**:
- `new_velocity` (Float/Array/Tuple): Damped velocity

**Example**:
```
velocity: 100
friction: 0.5
delta_time: 1.0

Result: 50  (velocity * 0.5)
```

## Vector Math Nodes

### Vector2D
Creates a 2D vector from x and y components.

**Inputs**:
- `x` (Float/Int): X component
- `y` (Float/Int): Y component

**Outputs**:
- `vector` (Array): 2D vector [x, y]

### Vector Magnitude
Calculates the length of a vector.

**Formula**: `magnitude = √(v₁² + v₂² + ... + vₙ²)`

**Inputs**:
- `vector` (Array/Tuple): Input vector (any dimension)

**Outputs**:
- `magnitude` (Float): Length of vector

**Example**:
```
vector: [3, 4]
Result: 5  (3-4-5 triangle)
```

### Normalize Vector
Converts a vector to unit length (length = 1).

**Inputs**:
- `vector` (Array/Tuple): Input vector

**Outputs**:
- `normalized` (Array/Tuple): Unit vector in same direction

**Example**:
```
vector: [3, 4]
Result: [0.6, 0.8]  (magnitude = 1)
```

**Note**: Returns zero vector [0, 0, ...] if input magnitude < 1e-10

### Dot Product
Calculates the dot product of two vectors.

**Formula**: `dot = a₁b₁ + a₂b₂ + ... + aₙbₙ`

**Inputs**:
- `vector_a` (Array/Tuple): First vector
- `vector_b` (Array/Tuple): Second vector (must match dimensions)

**Outputs**:
- `dot_product` (Float): Scalar result

**Uses**:
- Angle between vectors: `cos(θ) = (a · b) / (|a| |b|)`
- Perpendicular test: dot product = 0
- Projection calculations

## Collision Detection Nodes

### AABB Collision
Axis-Aligned Bounding Box collision (rectangle-rectangle overlap).

**Inputs**:
- `x1, y1, w1, h1` (Float/Int): First rectangle (x, y, width, height)
- `x2, y2, w2, h2` (Float/Int): Second rectangle

**Outputs**:
- `colliding` (Bool): True if rectangles overlap

**Algorithm**: Overlap test in both axes
```python
x1 < x2 + w2 AND x1 + w1 > x2 AND
y1 < y2 + h2 AND y1 + h1 > y2
```

### Circle Collision
Circle-circle overlap detection.

**Inputs**:
- `x1, y1, r1` (Float/Int): First circle (center x, y, radius)
- `x2, y2, r2` (Float/Int): Second circle

**Outputs**:
- `colliding` (Bool): True if circles overlap

**Algorithm**: Squared distance comparison (avoids expensive sqrt)
```python
distance² < (r1 + r2)²
```

### Point In Rect
Tests if a point is inside a rectangle.

**Inputs**:
- `point_x, point_y` (Float/Int): Point coordinates
- `rect_x, rect_y, rect_w, rect_h` (Float/Int): Rectangle bounds

**Outputs**:
- `inside` (Bool): True if point is inside

**Algorithm**: Inclusive boundary test
```python
rect_x ≤ point_x ≤ rect_x + rect_w AND
rect_y ≤ point_y ≤ rect_y + rect_h
```

### Point In Circle
Tests if a point is inside a circle.

**Inputs**:
- `point_x, point_y` (Float/Int): Point coordinates
- `circle_x, circle_y, radius` (Float/Int): Circle bounds

**Outputs**:
- `inside` (Bool): True if point is inside

**Algorithm**: Squared distance test
```python
(point_x - circle_x)² + (point_y - circle_y)² ≤ radius²
```

### Distance
Calculates Euclidean distance between two points.

**Inputs**:
- `x1, y1` (Float/Int): First point
- `x2, y2` (Float/Int): Second point

**Outputs**:
- `distance` (Float): Distance between points

**Formula**: `√((x2-x1)² + (y2-y1)²)`

## Sprite/Entity Structure Nodes

### Rectangle
Creates a rectangle data structure.

**Inputs**:
- `x, y` (Float/Int): Position
- `width, height` (Float/Int): Size

**Outputs**:
- `rect` (Dict): `{x, y, width, height}`

### Circle
Creates a circle data structure.

**Inputs**:
- `x, y` (Float/Int): Center position
- `radius` (Float/Int): Radius

**Outputs**:
- `circle` (Dict): `{x, y, radius}`

### Sprite
Creates a game entity with position, velocity, and optional image.

**Inputs**:
- `x, y` (Float/Int): Position
- `velocity_x, velocity_y` (Float/Int): Velocity
- `width, height` (Float/Int): Size
- `image` (Image/String/Any, optional): Image data or path

**Outputs**:
- `sprite` (Dict): Complete entity structure

**Sprite Structure**:
```python
{
    'x': 100.0,
    'y': 200.0,
    'velocity_x': 5.0,
    'velocity_y': -3.0,
    'width': 32.0,
    'height': 32.0,
    'image': None  # or image data
}
```

### Update Sprite Pos
Updates sprite position based on velocity and time (non-destructive).

**Inputs**:
- `sprite` (Dict): Sprite structure
- `delta_time` (Float/Int): Time step

**Outputs**:
- `updated_sprite` (Dict): New sprite with updated position

**Operation**:
```python
new_sprite['x'] = sprite['x'] + sprite['velocity_x'] * delta_time
new_sprite['y'] = sprite['y'] + sprite['velocity_y'] * delta_time
```

### Bounce
Handles boundary collisions by inverting velocity and clamping position.

**Inputs**:
- `sprite` (Dict): Sprite structure
- `min_x, max_x` (Float/Int): Horizontal boundaries
- `min_y, max_y` (Float/Int): Vertical boundaries

**Outputs**:
- `bounced_sprite` (Dict): Sprite with corrected velocity/position

**Behavior**:
- Horizontal bounce: Inverts `velocity_x` if at left/right boundary
- Vertical bounce: Inverts `velocity_y` if at top/bottom boundary
- Position clamping: Ensures sprite stays within boundaries

**Example**:
```python
# Sprite at x=850 (beyond max_x=800)
Input sprite: {x: 850, velocity_x: 10, ...}
Output sprite: {x: 768, velocity_x: -10, ...}  # Bounced and clamped
```

## Common Patterns

### Basic Movement
```
[Sprite] → [Update Sprite Pos] ← [Delta Time]
```

### Physics Simulation
```
[Sprite] → [Gravity] → [Apply Friction] → [Update Sprite Pos] → [Bounce]
```

### Collision Detection
```
[Sprite 1] → [Extract x, y, w, h] ┐
                                   ├→ [AABB Collision] → [If]
[Sprite 2] → [Extract x, y, w, h] ┘
```

### Feedback Loop (Animation)
```
[Sprite] → [Physics] → [Update] → [Bounce] → [Display]
   ↑                                            |
   └────────────── [Delay] ←───────────────────┘
```

## Best Practices

1. **Always use delta time**: Ensures frame-rate independent physics
   ```
   ✅ position + velocity * delta_time
   ❌ position + velocity
   ```

2. **Use squared distance for performance**: Avoid sqrt in collision detection
   ```
   ✅ dist_sq < radius_sum²
   ❌ sqrt(dist_sq) < radius_sum
   ```

3. **Non-destructive updates**: Nodes create copies, don't mutate inputs
   ```python
   updated = sprite.copy()  # Good
   sprite['x'] = new_x      # Bad (mutates input)
   ```

4. **Test boundary conditions**: Always test edge cases
   - Zero vectors
   - Overlapping/touching
   - Exact boundary conditions

5. **Separate concerns**: Update position separately from collision
   ```
   Update Position → Check Collision → Apply Response
   ```

## Code Generation

All game nodes support code generation. The generated code:
- ✅ Includes necessary imports (`import math`)
- ✅ Is self-contained (no external dependencies)
- ✅ Can be copied and run standalone
- ✅ Preserves all logic from visual graph

See `examples/bouncing_ball_game.py` for a complete example.

## Performance Tips

1. **Batch operations**: Use arrays instead of multiple scalar nodes
2. **Avoid redundant calculations**: Cache magnitude if used multiple times
3. **Use AABB for broad phase**: Filter with AABB before expensive collision tests
4. **Minimize sqrt calls**: Use squared distances where possible

## Troubleshooting

**Problem**: Position drifts over time  
**Solution**: Ensure delta_time is consistent (typically 1/60 ≈ 0.016)

**Problem**: Sprites get stuck in boundaries  
**Solution**: Bounce node clamps position; ensure boundaries are larger than sprite

**Problem**: Velocity explodes  
**Solution**: Check friction/damping; ensure 0 < damping < 1

**Problem**: Collisions not detected  
**Solution**: Verify dimensions match (AABB needs width/height, circles need radius)

## Dependencies

None - all game nodes use pure Python + `math` module.

## See Also

- [Input Device Nodes](../nodes/input_device_nodes.py) - Keyboard/mouse for interactive games
- [Delay Node](../nodes/delay_node.py) - Feedback loops for animation
- [Image Nodes](../nodes/image_nodes.py) - Sprite rendering
