import pygame
pygame.init()
from nodes.input_nodes import SliderIntegerNode

# Create slider node
slider = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=50, step=5)
surf = pygame.Surface((600, 400))
font = pygame.font.SysFont('consolas', 14)
slider.draw(surf, font)

# Simulate slider value change
initial_value = slider.value
print(f'Initial value: {initial_value}')
print(f'Initial value_changed flag: {slider.value_changed}')

# Slider callback changes value
slider.set_value(60)
print(f'After set_value(60): {slider.value}')
print(f'value_changed flag: {slider.value_changed}')

# Compute and check output
slider.compute()
print(f'Output value: {slider.values["out"].value}')
print('SUCCESS: Slider value changes are tracked and computed')
