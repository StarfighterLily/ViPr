"""
LISP Programming Language Nodes - Educational LISP interpreter and utilities

These nodes implement a small subset of LISP (List Processing) for visual programming
education and functional programming exploration.

LISP Basics:
- Atoms: Numbers, strings, symbols (identifiers)
- Lists: Quoted data structures like '(1 2 3)
- S-expressions: Prefix notation like (+ 1 2)
- Symbols: Variable names and function names
- Lambda: Anonymous functions (lambda (x) (+ x 1))
- Quote: Prevent evaluation with '
- Car/Cdr: Head/tail list operations
- Cons: Construct lists
"""

from nodes.base import Node
from type_system import (
    StringType, IntType, FloatType, ArrayType, BoolType, 
    AnyType, create_error_value, TypedValue
)
import re
from typing import Any, List, Tuple, Optional


# Simple LISP atom and expression types
class LispAtom:
    """Represents a LISP atom (number, string, or symbol)"""
    def __init__(self, value):
        self.value = value
    
    def __repr__(self):
        if isinstance(self.value, str) and not self.value.replace('-', '').replace('+', '').isdigit():
            return self.value  # Symbol
        return str(self.value)


class LispList:
    """Represents a LISP list"""
    def __init__(self, elements):
        self.elements = elements
    
    def __repr__(self):
        return f"({' '.join(repr(e) for e in self.elements)})"


class LispQuote:
    """Represents a quoted expression (prevents evaluation)"""
    def __init__(self, expr):
        self.expr = expr
    
    def __repr__(self):
        return f"'{self.expr}"


class LispLambda:
    """Represents a lambda function"""
    def __init__(self, params, body):
        self.params = params  # List of parameter names
        self.body = body      # Expression to evaluate


# LISP Parser and Evaluator
def tokenize_lisp(code: str) -> List[str]:
    """Tokenize LISP code"""
    # Replace parentheses with space-padded versions
    code = code.replace('(', ' ( ').replace(')', ' ) ').replace("'", " ' ")
    # Split by whitespace and filter empty tokens
    return [tok for tok in code.split() if tok]


def parse_lisp(tokens: List[str]) -> Tuple[Any, int]:
    """Parse LISP tokens into expression tree
    
    Returns: (expression, tokens_consumed)
    """
    if not tokens:
        raise ValueError("Empty token stream")
    
    token = tokens[0]
    
    # Quote
    if token == "'":
        expr, consumed = parse_lisp(tokens[1:])
        return LispQuote(expr), consumed + 1
    
    # List
    if token == "(":
        elements = []
        idx = 1
        while idx < len(tokens) and tokens[idx] != ")":
            expr, consumed = parse_lisp(tokens[idx:])
            elements.append(expr)
            idx += consumed
        
        if idx >= len(tokens):
            raise ValueError("Unmatched opening parenthesis")
        
        return LispList(elements), idx + 1
    
    # Atom (number or symbol)
    try:
        if '.' in token:
            return LispAtom(float(token)), 1
        else:
            return LispAtom(int(token)), 1
    except ValueError:
        return LispAtom(token), 1


def evaluate_lisp(expr: Any, env: dict = None) -> Any:
    """Evaluate a LISP expression with extensive operations
    
    Supports: 
    - Arithmetic: +, -, *, /, mod, abs, max, min, expt
    - Comparison: <, >, =, <=, >=, not
    - List: quote, list, car, cdr, cons, length, null?, append, reverse
    - String: string-append, string-length, upcase, downcase
    - Type checking: atom?, list?, number?, string?, symbol?
    - Control: lambda, if, let, let*, letrec
    """
    if env is None:
        env = {}
    
    # Quoted expression - return as-is
    if isinstance(expr, LispQuote):
        return expr.expr
    
    # Atom - look up in environment or return value
    if isinstance(expr, LispAtom):
        if expr.value in env:
            return env[expr.value]
        try:
            return int(expr.value)
        except ValueError:
            try:
                return float(expr.value)
            except ValueError:
                return expr.value
    
    # Lambda - return as-is (not invoked)
    if isinstance(expr, LispLambda):
        return expr
    
    # List - evaluate as function call
    if isinstance(expr, LispList):
        if not expr.elements:
            return LispList([])
        
        head = expr.elements[0]
        args = expr.elements[1:]
        
        # Special forms (don't evaluate all arguments)
        if isinstance(head, LispAtom):
            op = head.value
            
            if op == "quote":
                return args[0] if args else LispList([])
            
            if op == "list":
                return LispList([evaluate_lisp(arg, env) for arg in args])
            
            if op == "lambda":
                if len(args) < 2:
                    raise ValueError("lambda requires (params body)")
                params_expr = args[0]
                body = args[1] if len(args) >= 2 else LispList([])
                
                if isinstance(params_expr, LispList):
                    params = [p.value if isinstance(p, LispAtom) else str(p) 
                             for p in params_expr.elements]
                else:
                    params = [params_expr.value if isinstance(params_expr, LispAtom) else str(params_expr)]
                
                return LispLambda(params, body)
            
            if op == "if":
                if len(args) >= 3:
                    condition = evaluate_lisp(args[0], env)
                    if condition:
                        return evaluate_lisp(args[1], env)
                    else:
                        return evaluate_lisp(args[2], env)
                raise ValueError("if requires 3 arguments")
            
            if op == "let":
                if len(args) < 2:
                    raise ValueError("let requires (bindings body)")
                bindings = args[0]
                body = args[1] if len(args) >= 2 else LispList([])
                
                new_env = env.copy()
                if isinstance(bindings, LispList):
                    for binding in bindings.elements:
                        if isinstance(binding, LispList) and len(binding.elements) >= 2:
                            var_name = binding.elements[0]
                            var_value = evaluate_lisp(binding.elements[1], env)
                            if isinstance(var_name, LispAtom):
                                new_env[var_name.value] = var_value
                
                return evaluate_lisp(body, new_env)
            
            # Arithmetic and comparison operations (evaluate args first)
            evaluated_args = [evaluate_lisp(arg, env) for arg in args]
            
            try:
                if op == "+":
                    return sum(evaluated_args)
                elif op == "-":
                    if not evaluated_args:
                        return 0
                    result = evaluated_args[0]
                    for val in evaluated_args[1:]:
                        result -= val
                    return result
                elif op == "*":
                    result = 1
                    for val in evaluated_args:
                        result *= val
                    return result
                elif op == "/":
                    if not evaluated_args:
                        raise ValueError("/ requires at least one argument")
                    result = evaluated_args[0]
                    for val in evaluated_args[1:]:
                        if val == 0:
                            raise ValueError("Division by zero")
                        result /= val
                    return result
                elif op == "mod":
                    if len(evaluated_args) >= 2:
                        return evaluated_args[0] % evaluated_args[1]
                    raise ValueError("mod requires 2 arguments")
                elif op == "abs":
                    if evaluated_args:
                        return abs(evaluated_args[0])
                    raise ValueError("abs requires 1 argument")
                elif op == "max":
                    if evaluated_args:
                        return max(evaluated_args)
                    raise ValueError("max requires at least 1 argument")
                elif op == "min":
                    if evaluated_args:
                        return min(evaluated_args)
                    raise ValueError("min requires at least 1 argument")
                elif op == "expt":
                    if len(evaluated_args) >= 2:
                        return evaluated_args[0] ** evaluated_args[1]
                    raise ValueError("expt requires 2 arguments")
                elif op == "<":
                    return all(evaluated_args[i] < evaluated_args[i+1] 
                              for i in range(len(evaluated_args)-1))
                elif op == ">":
                    return all(evaluated_args[i] > evaluated_args[i+1] 
                              for i in range(len(evaluated_args)-1))
                elif op == "<=":
                    return all(evaluated_args[i] <= evaluated_args[i+1] 
                              for i in range(len(evaluated_args)-1))
                elif op == ">=":
                    return all(evaluated_args[i] >= evaluated_args[i+1] 
                              for i in range(len(evaluated_args)-1))
                elif op == "=":
                    return all(v == evaluated_args[0] for v in evaluated_args)
                elif op == "not":
                    return not evaluated_args[0] if evaluated_args else True
                elif op == "car":
                    if evaluated_args and isinstance(evaluated_args[0], LispList):
                        return evaluated_args[0].elements[0] if evaluated_args[0].elements else LispList([])
                    raise ValueError("car requires a list")
                elif op == "cdr":
                    if evaluated_args and isinstance(evaluated_args[0], LispList):
                        return LispList(evaluated_args[0].elements[1:])
                    raise ValueError("cdr requires a list")
                elif op == "cons":
                    if len(evaluated_args) >= 2:
                        item = evaluated_args[0]
                        lst = evaluated_args[1]
                        if isinstance(lst, LispList):
                            return LispList([item] + lst.elements)
                        return LispList([item, lst])
                    raise ValueError("cons requires 2 arguments")
                elif op == "length":
                    if evaluated_args and isinstance(evaluated_args[0], LispList):
                        return len(evaluated_args[0].elements)
                    raise ValueError("length requires a list")
                elif op == "null?":
                    if evaluated_args:
                        lst = evaluated_args[0]
                        if isinstance(lst, LispList):
                            return len(lst.elements) == 0
                        return lst is None or lst == []
                    return True
                elif op == "append":
                    result = []
                    for lst in evaluated_args:
                        if isinstance(lst, LispList):
                            result.extend(lst.elements)
                        elif isinstance(lst, list):
                            result.extend(lst)
                    return LispList(result)
                elif op == "reverse":
                    if evaluated_args and isinstance(evaluated_args[0], LispList):
                        return LispList(list(reversed(evaluated_args[0].elements)))
                    raise ValueError("reverse requires a list")
                elif op == "atom?":
                    return not isinstance(evaluated_args[0], LispList) if evaluated_args else True
                elif op == "list?":
                    return isinstance(evaluated_args[0], LispList) if evaluated_args else False
                elif op == "number?":
                    return isinstance(evaluated_args[0], (int, float)) if evaluated_args else False
                elif op == "string?":
                    val = evaluated_args[0] if evaluated_args else None
                    return isinstance(val, str) and not (val in env or val.replace('-', '').replace('+', '').isdigit())
                elif op == "symbol?":
                    val = evaluated_args[0] if evaluated_args else None
                    return isinstance(val, str)
                elif op == "string-append":
                    return ''.join(str(v) for v in evaluated_args)
                elif op == "string-length":
                    if evaluated_args:
                        return len(str(evaluated_args[0]))
                    raise ValueError("string-length requires 1 argument")
                elif op == "upcase":
                    if evaluated_args:
                        return str(evaluated_args[0]).upper()
                    raise ValueError("upcase requires 1 argument")
                elif op == "downcase":
                    if evaluated_args:
                        return str(evaluated_args[0]).lower()
                    raise ValueError("downcase requires 1 argument")
            except Exception as e:
                raise ValueError(f"Operation {op} error: {str(e)}")
        
        # Function call (user-defined lambda)
        func = evaluate_lisp(head, env)
        evaluated_args = [evaluate_lisp(arg, env) for arg in args]
        if isinstance(func, LispLambda):
            if len(evaluated_args) != len(func.params):
                raise ValueError(f"Function expects {len(func.params)} args, got {len(evaluated_args)}")
            
            # Create new environment with parameters bound
            new_env = env.copy()
            for param, arg in zip(func.params, evaluated_args):
                new_env[param] = arg
            
            return evaluate_lisp(func.body, new_env)
        
        raise ValueError(f"Cannot call {head}")
    
    return expr


class LispInterpreterNode(Node):
    """Execute LISP code with basic interpreter
    
    Supports: arithmetic (+, -, *, /), comparison (<, >, =),
    list operations (list, car, cdr, cons), quote, lambda, if
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="LISP Interpreter")
        self.add_input("code", [StringType()])
        self.add_output("result", [StringType()])
        self.add_output("value", [AnyType()])
        self.add_output("error", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, code = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["result"] = error
            self.values["value"] = error
            self.values["error"] = error
            return
        
        try:
            code_str = str(code).strip()
            if not code_str:
                self.set_output_safely("result", "", StringType())
                self.set_output_safely("value", None, AnyType())
                self.set_output_safely("error", "", StringType())
                return
            
            # Parse and evaluate
            tokens = tokenize_lisp(code_str)
            expr, _ = parse_lisp(tokens)
            result = evaluate_lisp(expr)
            
            # Format result
            if isinstance(result, bool):
                result_str = "#t" if result else "#f"
            elif isinstance(result, (int, float)):
                result_str = str(result)
            elif isinstance(result, str):
                result_str = f'"{result}"'
            elif isinstance(result, (LispList, LispQuote, LispLambda)):
                result_str = repr(result)
            else:
                result_str = str(result)
            
            self.set_output_safely("result", result_str, StringType())
            self.set_output_safely("value", self._to_python_value(result), AnyType())
            self.set_output_safely("error", "", StringType())
        
        except Exception as e:
            error_val = create_error_value(f"LISP error: {str(e)}", self)
            self.values["result"] = error_val
            self.values["value"] = error_val
            self.values["error"] = error_val
    
    def _to_python_value(self, lisp_val):
        """Convert LISP value to Python value for output"""
        if isinstance(lisp_val, LispList):
            return [self._to_python_value(e) for e in lisp_val.elements]
        elif isinstance(lisp_val, LispQuote):
            return self._to_python_value(lisp_val.expr)
        elif isinstance(lisp_val, (int, float, str, bool)):
            return lisp_val
        else:
            return str(lisp_val)
    
    def get_code_variable_name(self):
        return "lisp_result"
    
    def generate_code(self, indent_level, variable_map):
        code_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f"{indent}# Note: LISP interpreter requires runtime evaluation\n" \
               f"{indent}# Cannot generate static code\n" \
               f"{indent}{output_var} = evaluate_lisp(parse_lisp(tokenize_lisp({code_var}))[0])"


class LispParserNode(Node):
    """Parse LISP code into abstract syntax tree
    
    Output: String representation of the AST
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="LISP Parser")
        self.add_input("code", [StringType()])
        self.add_output("ast", [StringType()])
        self.add_output("error", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, code = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["ast"] = error
            self.values["error"] = error
            return
        
        try:
            code_str = str(code).strip()
            if not code_str:
                self.set_output_safely("ast", "", StringType())
                self.set_output_safely("error", "", StringType())
                return
            
            tokens = tokenize_lisp(code_str)
            expr, _ = parse_lisp(tokens)
            ast_str = repr(expr)
            
            self.set_output_safely("ast", ast_str, StringType())
            self.set_output_safely("error", "", StringType())
        except Exception as e:
            error_val = create_error_value(f"Parse error: {str(e)}", self)
            self.values["ast"] = error_val
            self.values["error"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        code_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = repr(parse_lisp(tokenize_lisp({code_var}))[0])"


class LispCarNode(Node):
    """Get first element (car) of a list - (car '(1 2 3)) → 1"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="CAR (Head)")
        self.add_input("list", [ArrayType(), StringType()])
        self.add_output("element", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lst = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["element"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = lst[0] if lst else None
            else:
                # Parse LISP list string
                tokens = tokenize_lisp(str(lst))
                expr, _ = parse_lisp(tokens)
                if isinstance(expr, LispList) and expr.elements:
                    result = self._to_python_value(expr.elements[0])
                else:
                    result = None
            
            self.set_output_safely("element", result, AnyType())
        except Exception as e:
            error_val = create_error_value(f"CAR error: {str(e)}", self)
            self.values["element"] = error_val
    
    def _to_python_value(self, val):
        if isinstance(val, (int, float, str, bool)):
            return val
        elif isinstance(val, LispList):
            return [self._to_python_value(e) for e in val.elements]
        else:
            return str(val)
    
    def generate_code(self, indent_level, variable_map):
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {list_var}[0] if {list_var} else None"


class LispCdrNode(Node):
    """Get rest of list (cdr) - (cdr '(1 2 3)) → (2 3)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="CDR (Tail)")
        self.add_input("list", [ArrayType(), StringType()])
        self.add_output("rest", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lst = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["rest"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = lst[1:]
            else:
                # Parse LISP list string
                tokens = tokenize_lisp(str(lst))
                expr, _ = parse_lisp(tokens)
                if isinstance(expr, LispList):
                    result = [self._to_python_value(e) for e in expr.elements[1:]]
                else:
                    result = []
            
            self.set_output_safely("rest", result, ArrayType())
        except Exception as e:
            error_val = create_error_value(f"CDR error: {str(e)}", self)
            self.values["rest"] = error_val
    
    def _to_python_value(self, val):
        if isinstance(val, (int, float, str, bool)):
            return val
        elif isinstance(val, LispList):
            return [self._to_python_value(e) for e in val.elements]
        else:
            return str(val)
    
    def generate_code(self, indent_level, variable_map):
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {list_var}[1:]"


class LispConsNode(Node):
    """Construct list by prepending element - (cons 1 '(2 3)) → (1 2 3)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="CONS (Construct)")
        self.add_input("element", [AnyType()])
        self.add_input("list", [ArrayType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, elem, lst = self.get_inputs_safely(0, 1, defaults=[None, []])
        if error:
            self.values["result"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = [elem] + lst
            else:
                result = [elem]
            
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            error_val = create_error_value(f"CONS error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        elem_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        list_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = [{elem_var}] + {list_var}"


class LispQuoteNode(Node):
    """Quote an expression to prevent evaluation - 'x returns the symbol x, not its value"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Quote")
        self.add_input("expression", [StringType()])
        self.add_output("quoted", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, expr = self.get_inputs_safely(0, defaults=["x"])
        if error:
            self.values["quoted"] = error
            return
        
        # Simply prepend quote to expression
        quoted = f"'{expr}"
        self.set_output_safely("quoted", quoted, StringType())
    
    def generate_code(self, indent_level, variable_map):
        expr_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = f\"'{expr_var}\""


class LispListBuilderNode(Node):
    """Build a LISP list from array elements - (list 1 2 3) → (1 2 3)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP List Builder")
        self.add_input("elements", [ArrayType()])
        self.add_output("list", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, elements = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["list"] = error
            return
        
        try:
            if isinstance(elements, list):
                elem_strs = []
                for elem in elements:
                    if isinstance(elem, str):
                        elem_strs.append(f'"{elem}"')
                    else:
                        elem_strs.append(str(elem))
                
                result = f"({' '.join(elem_strs)})"
            else:
                result = f"({elements})"
            
            self.set_output_safely("list", result, StringType())
        except Exception as e:
            error_val = create_error_value(f"List builder error: {str(e)}", self)
            self.values["list"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        elements_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = '(' + ' '.join(str(e) for e in {elements_var}) + ')'"


class LispLambdaBuilderNode(Node):
    """Build a LISP lambda function - (lambda (x) (+ x 1))"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="LISP Lambda")
        self.add_input("params", [StringType()])
        self.add_input("body", [StringType()])
        self.add_output("lambda", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, params, body = self.get_inputs_safely(0, 1, defaults=["x", "x"])
        if error:
            self.values["lambda"] = error
            return
        
        try:
            # params can be space-separated like "x y z" or single param
            params_str = str(params).strip()
            if not params_str.startswith("("):
                # Convert to LISP list format
                param_list = f"({params_str})"
            else:
                param_list = params_str
            
            result = f"(lambda {param_list} {body})"
            self.set_output_safely("lambda", result, StringType())
        except Exception as e:
            error_val = create_error_value(f"Lambda builder error: {str(e)}", self)
            self.values["lambda"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        params_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        body_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"x"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = f'(lambda ({params_var}) {body_var})'"


class LispLengthNode(Node):
    """Get length of a list - (length '(1 2 3)) → 3"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Length")
        self.add_input("list", [ArrayType(), StringType()])
        self.add_output("length", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lst = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["length"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = len(lst)
            else:
                tokens = tokenize_lisp(str(lst))
                expr, _ = parse_lisp(tokens)
                if isinstance(expr, LispList):
                    result = len(expr.elements)
                else:
                    result = 0
            
            self.set_output_safely("length", result, IntType())
        except Exception as e:
            error_val = create_error_value(f"Length error: {str(e)}", self)
            self.values["length"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = len({list_var})"


class LispNullCheckNode(Node):
    """Check if list is empty - (null? '()) → #t"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Null?")
        self.add_input("list", [ArrayType(), StringType()])
        self.add_output("is_null", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lst = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["is_null"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = len(lst) == 0
            elif lst is None:
                result = True
            else:
                tokens = tokenize_lisp(str(lst))
                expr, _ = parse_lisp(tokens)
                if isinstance(expr, LispList):
                    result = len(expr.elements) == 0
                else:
                    result = False
            
            self.set_output_safely("is_null", result, BoolType())
        except Exception as e:
            error_val = create_error_value(f"Null check error: {str(e)}", self)
            self.values["is_null"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = len({list_var}) == 0"


class LispAppendNode(Node):
    """Append multiple lists - (append '(1 2) '(3 4)) → (1 2 3 4)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="LISP Append")
        self.add_input("list1", [ArrayType()])
        self.add_input("list2", [ArrayType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, list1, list2 = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = []
            for lst in [list1, list2]:
                if isinstance(lst, list):
                    result.extend(lst)
            
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            error_val = create_error_value(f"Append error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        list1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        list2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {list1_var} + {list2_var}"


class LispReverseNode(Node):
    """Reverse a list - (reverse '(1 2 3)) → (3 2 1)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Reverse")
        self.add_input("list", [ArrayType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lst = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        
        try:
            if isinstance(lst, list):
                result = list(reversed(lst))
            else:
                result = []
            
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            error_val = create_error_value(f"Reverse error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = list(reversed({list_var}))"


class LispAtomCheckNode(Node):
    """Check if value is an atom (not a list) - (atom? 5) → #t"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Atom?")
        self.add_input("value", [AnyType()])
        self.add_output("is_atom", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["is_atom"] = error
            return
        
        result = not isinstance(val, list)
        self.set_output_safely("is_atom", result, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = not isinstance({val_var}, list)"


class LispListCheckNode(Node):
    """Check if value is a list - (list? '(1 2)) → #t"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP List?")
        self.add_input("value", [AnyType()])
        self.add_output("is_list", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["is_list"] = error
            return
        
        result = isinstance(val, list)
        self.set_output_safely("is_list", result, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = isinstance({val_var}, list)"


class LispNumberCheckNode(Node):
    """Check if value is a number - (number? 42) → #t"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Number?")
        self.add_input("value", [AnyType()])
        self.add_output("is_number", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["is_number"] = error
            return
        
        result = isinstance(val, (int, float)) and not isinstance(val, bool)
        self.set_output_safely("is_number", result, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = isinstance({val_var}, (int, float)) and not isinstance({val_var}, bool)"


class LispStringCheckNode(Node):
    """Check if value is a string - (string? "hello") → #t"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP String?")
        self.add_input("value", [AnyType()])
        self.add_output("is_string", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["is_string"] = error
            return
        
        result = isinstance(val, str)
        self.set_output_safely("is_string", result, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = isinstance({val_var}, str)"


class LispStringAppendNode(Node):
    """Concatenate strings - (string-append "hello" " " "world") → "hello world\""""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="LISP String-Append")
        self.add_input("str1", [StringType()])
        self.add_input("str2", [StringType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, str1, str2 = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = str(str1) + str(str2)
            self.set_output_safely("result", result, StringType())
        except Exception as e:
            error_val = create_error_value(f"String append error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        str1_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        str2_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {str1_var} + {str2_var}"


class LispStringLengthNode(Node):
    """Get string length - (string-length "hello") → 5"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="LISP String-Length")
        self.add_input("string", [StringType()])
        self.add_output("length", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, string = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["length"] = error
            return
        
        try:
            result = len(str(string))
            self.set_output_safely("length", result, IntType())
        except Exception as e:
            error_val = create_error_value(f"String length error: {str(e)}", self)
            self.values["length"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = len({str_var})"


class LispStringUpcaseNode(Node):
    """Convert string to uppercase - (upcase "hello") → "HELLO\""""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Upcase")
        self.add_input("string", [StringType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, string = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = str(string).upper()
            self.set_output_safely("result", result, StringType())
        except Exception as e:
            error_val = create_error_value(f"Upcase error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {str_var}.upper()"


class LispStringDowncaseNode(Node):
    """Convert string to lowercase - (downcase "HELLO") → "hello\""""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Downcase")
        self.add_input("string", [StringType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, string = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = str(string).lower()
            self.set_output_safely("result", result, StringType())
        except Exception as e:
            error_val = create_error_value(f"Downcase error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {str_var}.lower()"


class LispAbsNode(Node):
    """Absolute value - (abs -5) → 5"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Abs")
        self.add_input("number", [IntType(), FloatType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, num = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = abs(num)
            self.set_output_safely("result", float(result), FloatType())
        except Exception as e:
            error_val = create_error_value(f"Abs error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        num_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = abs({num_var})"


class LispMaxNode(Node):
    """Maximum of two numbers - (max 5 3) → 5"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Max")
        self.add_input("num1", [IntType(), FloatType()])
        self.add_input("num2", [IntType(), FloatType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, num1, num2 = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = max(num1, num2)
            self.set_output_safely("result", float(result), FloatType())
        except Exception as e:
            error_val = create_error_value(f"Max error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        num1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        num2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = max({num1_var}, {num2_var})"


class LispMinNode(Node):
    """Minimum of two numbers - (min 5 3) → 3"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Min")
        self.add_input("num1", [IntType(), FloatType()])
        self.add_input("num2", [IntType(), FloatType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, num1, num2 = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = min(num1, num2)
            self.set_output_safely("result", float(result), FloatType())
        except Exception as e:
            error_val = create_error_value(f"Min error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        num1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        num2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = min({num1_var}, {num2_var})"


class LispExptNode(Node):
    """Exponentiation - (expt 2 3) → 8"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Expt")
        self.add_input("base", [IntType(), FloatType()])
        self.add_input("exponent", [IntType(), FloatType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, base, exp = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["result"] = error
            return
        
        try:
            result = base ** exp
            self.set_output_safely("result", float(result), FloatType())
        except Exception as e:
            error_val = create_error_value(f"Expt error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        base_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        exp_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {base_var} ** {exp_var}"


class LispModNode(Node):
    """Modulo operation - (mod 10 3) → 1"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="LISP Mod")
        self.add_input("dividend", [IntType(), FloatType()])
        self.add_input("divisor", [IntType(), FloatType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, dividend, divisor = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["result"] = error
            return
        
        try:
            if divisor == 0:
                error_val = create_error_value("Division by zero", self)
                self.values["result"] = error_val
                return
            result = dividend % divisor
            self.set_output_safely("result", float(result), FloatType())
        except Exception as e:
            error_val = create_error_value(f"Mod error: {str(e)}", self)
            self.values["result"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        dividend_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        divisor_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {dividend_var} % {divisor_var}"
