"""
Example: Creating a bouncing ball simulation using game nodes.

This example demonstrates how to:
1. Create a sprite (ball) with initial position and velocity
2. Apply physics (gravity, friction)
3. Update position based on velocity
4. Handle boundary collisions with bounce

The generated code can be exported and run as a standalone simulation.
"""


def generate_bouncing_ball_code():
    """
    Generate standalone Python code for bouncing ball simulation.
    
    This demonstrates the code generation capability of game nodes.
    """
    code = '''
import math

# Simulation parameters
delta_time = 0.016  # 60 FPS
gravity = 980  # pixels/s² (downward)
friction = 0.05  # friction coefficient
min_x, max_x = 0.0, 800.0
min_y, max_y = 0.0, 600.0

# Initial sprite state
sprite = {
    'x': 400.0,
    'y': 100.0,
    'velocity_x': 200.0,
    'velocity_y': 0.0,
    'width': 32.0,
    'height': 32.0,
    'image': None
}

# Simulation loop (simplified - in real use would be in game loop)
def update_sprite(sprite, dt):
    """Update sprite for one frame"""
    # Apply gravity
    sprite['velocity_y'] += gravity * dt
    
    # Apply friction
    damping = max(0.0, min(1.0, 1.0 - friction * dt))
    sprite['velocity_x'] *= damping
    sprite['velocity_y'] *= damping
    
    # Update position
    sprite['x'] += sprite['velocity_x'] * dt
    sprite['y'] += sprite['velocity_y'] * dt
    
    # Bounce off boundaries
    if sprite['x'] <= min_x or sprite['x'] + sprite['width'] >= max_x:
        sprite['velocity_x'] = -sprite['velocity_x']
        sprite['x'] = max(min_x, min(sprite['x'], max_x - sprite['width']))
    
    if sprite['y'] <= min_y or sprite['y'] + sprite['height'] >= max_y:
        sprite['velocity_y'] = -sprite['velocity_y']
        sprite['y'] = max(min_y, min(sprite['y'], max_y - sprite['height']))
    
    return sprite

# Run simulation for 100 frames
for frame in range(100):
    sprite = update_sprite(sprite, delta_time)
    print(f"Frame {frame}: pos=({sprite['x']:.1f}, {sprite['y']:.1f}), "
          f"vel=({sprite['velocity_x']:.1f}, {sprite['velocity_y']:.1f})")

print("\\nFinal state:")
print(f"Position: ({sprite['x']:.1f}, {sprite['y']:.1f})")
print(f"Velocity: ({sprite['velocity_x']:.1f}, {sprite['velocity_y']:.1f})")
'''
    return code


if __name__ == "__main__":
    # Generate and display the simulation code
    code = generate_bouncing_ball_code()
    print("=" * 80)
    print("BOUNCING BALL SIMULATION - Generated Code")
    print("=" * 80)
    print(code)
    print("=" * 80)
    
    # Execute the simulation
    print("\nExecuting simulation...\n")
    exec(code)
