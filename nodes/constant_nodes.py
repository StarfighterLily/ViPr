import random
import json
import pygame
import math
from nodes.base import Node
from constants import WHITE, INPUT_BOX_COLOR
from type_system import (
    IntType,
    FloatType,
    StringType,
    BoolType,
    ArrayType,
    DictType,
    TupleType,
    SetType,
    MatrixType,
    AnyType,
    TypedValue,
)
# Mathematical constants
class PiNode(Node):
    """Node for pi constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Pi")
        self.value = 3.141592653589793
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "pi"
    
    def get_code_comment(self):
        return "Pi constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: pi = 3.141592653589793"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class ENode(Node):
    """Node for e constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="E")
        self.value = 2.718281828459045
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "e"
    
    def get_code_comment(self):
        return "E constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: e = 2.718281828459045"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class GoldenNode(Node):
    """Node for golden ratio constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Golden Ratio")
        self.value = 1.618033988749895
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "golden_ratio"
    
    def get_code_comment(self):
        return "Golden ratio constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: golden_ratio = 1.618033988749895"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class PythagNode(Node):
    """Node for Pythagoras' Constant constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Pythagoras' Constant")
        self.value = 1.4142135623730951
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "pythagoras_constant"
    
    def get_code_comment(self):
        return "Pythagoras' constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: pythagoras_constant = 1.4142135623730951"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class EMNode(Node):
    """Node for Euler-Mascheroni constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Euler-Mascheroni Constant")
        self.value = 0.5772156649015329
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "euler_mascheroni"
    
    def get_code_comment(self):
        return "Euler-Mascheroni constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: euler_mascheroni = 0.5772156649015329"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class FeigenNode(Node):
    """Node for Feigenbaum constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Feigenbaum Constant")
        self.value = 4.669201609102990
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "feigenbaum_constant"
    
    def get_code_comment(self):
        return "Feigenbaum constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: feigenbaum_constant = 4.669201609102990"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

class AperyNode(Node):
    """Node for Apery's constant value"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Apery's Constant")
        self.value = 1.202056903159594
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.set_output_safely("out", self.value, FloatType())

    def get_code_variable_name(self):
        return "apery_constant"
    
    def get_code_comment(self):
        return "Apery's constant"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: apery_constant = 1.202056903159594"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

# Integer sequences
class FibonacciNode(Node):
    """Node for OEIS:A000045 Fibonacci sequence"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Fibonacci Sequence")
        self.value = []
        self.add_output("out", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        fib = [0, 1]
        for i in range(2, 1000):
            fib.append(fib[i-1] + fib[i-2])
        self.value = fib
        self.set_output_safely("out", self.value, ArrayType())

    def get_code_variable_name(self):
        return "fibonacci_sequence"
    
    def get_code_comment(self):
        return "Generate Fibonacci sequence"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Fibonacci sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = [0, 1]\n"
        code += f"{indent}for i in range(2, 1000):\n"
        code += f"{indent}    {output_var}.append({output_var}[i-1] + {output_var}[i-2])"
        return code

    def get_code_variable_name(self):
        return "fibonacci_sequence"
    
    def get_code_comment(self):
        return "Generate Fibonacci sequence"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Fibonacci sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = [0, 1]\n"
        code += f"{indent}for i in range(2, 1000):\n"
        code += f"{indent}    {output_var}.append({output_var}[i-1] + {output_var}[i-2])"
        return code

class PrimesNode(Node):
    """Node for OEIS:A000040 Prime numbers sequence"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, len(str(value)) + 100, 60, title="Primes Sequence")
        self.value = []
        self.add_output("out", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        primes = []
        num = 2
        while len(primes) < 1000:
            is_prime = True
            for p in primes:
                if p * p > num:
                    break
                if num % p == 0:
                    is_prime = False
                    break
            if is_prime:
                primes.append(num)
            num += 1
        self.value = primes
        self.set_output_safely("out", self.value, ArrayType())

    def get_code_variable_name(self):
        return "primes_sequence"
    
    def get_code_comment(self):
        return "Generate prime numbers sequence"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for prime numbers sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = []\n"
        code += f"{indent}num = 2\n"
        code += f"{indent}while len({output_var}) < 1000:\n"
        code += f"{indent}    is_prime = True\n"
        code += f"{indent}    for p in {output_var}:\n"
        code += f"{indent}        if p * p > num:\n"
        code += f"{indent}            break\n"
        code += f"{indent}        if num % p == 0:\n"
        code += f"{indent}            is_prime = False\n"
        code += f"{indent}            break\n"
        code += f"{indent}    if is_prime:\n"
        code += f"{indent}        {output_var}.append(num)\n"
        code += f"{indent}    num += 1"
        return code

    def get_code_variable_name(self):
        return "primes_sequence"
    
    def get_code_comment(self):
        return "Generate prime numbers sequence"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for prime numbers sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = []\n"
        code += f"{indent}num = 2\n"
        code += f"{indent}while len({output_var}) < 1000:\n"
        code += f"{indent}    is_prime = True\n"
        code += f"{indent}    for p in {output_var}:\n"
        code += f"{indent}        if p * p > num:\n"
        code += f"{indent}            break\n"
        code += f"{indent}        if num % p == 0:\n"
        code += f"{indent}            is_prime = False\n"
        code += f"{indent}            break\n"
        code += f"{indent}    if is_prime:\n"
        code += f"{indent}        {output_var}.append(num)\n"
        code += f"{indent}    num += 1"
        return code