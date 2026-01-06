import pygame
pygame.init()
from nodes.input_nodes import SliderFloatNode
from type_system import FloatType

# Create slider node with default 0.0-1.0 range
slider = SliderFloatNode(100, 100, min_value=0.0, max_value=1.0, value=0.5, step=0.01)
surf = pygame.Surface((600, 400))
font = pygame.font.SysFont('consolas', 14)
slider.draw(surf, font)

print(f'Initial value: {slider.value}')
print(f'Initial value_changed flag: {slider.value_changed}')

# Slider callback changes value
slider.set_value(0.75)
print(f'After set_value(0.75): {slider.value}')
print(f'value_changed flag: {slider.value_changed}')

# Compute and check output
slider.compute()
output = slider.values["out"]
print(f'Output value: {output.value}')
print(f'Output type: {output.type}')
assert isinstance(output.type, FloatType)
assert output.value == 0.75

# Test with larger range
slider2 = SliderFloatNode(100, 200, min_value=-10.0, max_value=10.0, value=0.0, step=0.1)
slider2.set_value(5.7)
slider2.compute()
print(f'\nSlider with -10 to 10 range: {slider2.values["out"].value}')

print('\nSUCCESS: SliderFloatNode works perfectly!')
