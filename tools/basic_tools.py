import math
from core.tools import register_tool

@register_tool
def add_numbers(a: float, b: float) -> float:
    """Adds two numbers together."""
    return a + b

@register_tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiplies two numbers together."""
    return a * b
    
@register_tool
def calculate_area_of_circle(radius: float) -> float:
    """Calculates the area of a circle given its radius."""
    return math.pi * (radius ** 2)
