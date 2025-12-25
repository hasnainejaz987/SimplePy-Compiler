"""
Code Generator and Interpreter
================================
Executes the AST using a tree-walking interpreter.

The interpreter:
1. Traverses the AST and executes each node
2. Maintains runtime environment for variables and functions
3. Captures output for display in the GUI
4. Handles function calls and returns
"""

from typing import Any, Dict, List, Optional
from io import StringIO
import sys
from .parser import *
from .errors import RuntimeError as CompilerRuntimeError


class ReturnValue(Exception):
    """Exception used to implement return statements."""
    def __init__(self, value):
        self.value = value


class Environment:
    """
    Runtime environment for storing variables and their values.
    
    Uses a stack of dictionaries to handle nested scopes.
    """
    
    def __init__(self, parent: Optional['Environment'] = None):
        """
        Initialize environment.
        
        Args:
            parent: Parent environment for nested scopes
        """
        self.values: Dict[str, Any] = {}
        self.parent = parent
    
    def define(self, name: str, value: Any):
        """Define a variable in this environment."""
        self.values[name] = value
    
    def get(self, name: str) -> Any:
        """Get a variable's value, searching parent scopes if needed."""
        if name in self.values:
            return self.values[name]
        
        if self.parent:
            return self.parent.get(name)
        
        raise KeyError(f"Undefined variable '{name}'")
    
    def assign(self, name: str, value: Any):
        """Assign a value to an existing variable."""
        if name in self.values:
            self.values[name] = value
            return
        
        if self.parent:
            self.parent.assign(name, value)
            return
        
        raise KeyError(f"Undefined variable '{name}'")


class Function:
    """Represents a user-defined function."""
    
    def __init__(self, declaration: FunctionDeclaration, closure: Environment):
        """
        Initialize function.
        
        Args:
            declaration: The function declaration AST node
            closure: The environment where the function was defined
        """
        self.declaration = declaration
        self.closure = closure
    
    def call(self, interpreter: 'CodeGenerator', arguments: List[Any]) -> Any:
        """
        Execute the function.
        
        Args:
            interpreter: The interpreter instance
            arguments: List of argument values
            
        Returns:
            The return value of the function
        """
        # Create new environment for function execution
        environment = Environment(self.closure)
        
        # Bind parameters to arguments
        for i, param in enumerate(self.declaration.parameters):
            environment.define(param, arguments[i])
        
        # Execute function body
        try:
            interpreter.execute_block(self.declaration.body.statements, environment)
        except ReturnValue as return_value:
            return return_value.value
        
        return None


class CodeGenerator:
    """
    Tree-walking interpreter that executes the AST.
    
    Usage:
        generator = CodeGenerator()
        output = generator.execute(ast)
    """
    
    def __init__(self):
        """Initialize the code generator."""
        self.globals = Environment()
        self.environment = self.globals
        self.output = StringIO()
        self.functions: Dict[str, Function] = {}
    
    def execute(self, node: ASTNode) -> str:
        """
        Execute the AST and return the output.
        
        Args:
            node: The root AST node (usually Program)
            
        Returns:
            The captured output as a string
        """
        self.output = StringIO()
        self.visit(node)
        return self.output.getvalue()
    
    def visit(self, node: ASTNode) -> Any:
        """
        Visit an AST node and dispatch to the appropriate method.
        
        This uses the visitor pattern to handle different node types.
        """
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        """Default visitor for nodes without specific handlers."""
        raise CompilerRuntimeError(f"No visitor method for {node.__class__.__name__}",
                                  node.line, node.column)
    
    # Visitor methods for each AST node type
    # ---------------------------------------
    
    def visit_Program(self, node: Program):
        """Visit program node."""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_VariableDeclaration(self, node: VariableDeclaration):
        """Visit variable declaration."""
        value = None
        if node.initializer:
            value = self.visit(node.initializer)
        
        self.environment.define(node.name, value)
    
    def visit_Assignment(self, node: Assignment):
        """Visit assignment statement."""
        value = self.visit(node.value)
        
        try:
            self.environment.assign(node.name, value)
        except KeyError as e:
            raise CompilerRuntimeError(str(e), node.line, node.column)
    
    def visit_IfStatement(self, node: IfStatement):
        """Visit if statement."""
        condition = self.visit(node.condition)
        
        if self.is_truthy(condition):
            self.visit(node.then_branch)
        elif node.else_branch:
            self.visit(node.else_branch)
    
    def visit_WhileStatement(self, node: WhileStatement):
        """Visit while statement."""
        while self.is_truthy(self.visit(node.condition)):
            self.visit(node.body)
    
    def visit_ForStatement(self, node: ForStatement):
        """Visit for statement."""
        # Create new environment for loop
        previous = self.environment
        self.environment = Environment(previous)
        
        try:
            # Initialize
            if node.initializer:
                self.visit(node.initializer)
            
            # Loop
            while True:
                # Check condition
                if node.condition:
                    if not self.is_truthy(self.visit(node.condition)):
                        break
                
                # Execute body
                self.visit(node.body)
                
                # Increment
                if node.increment:
                    self.visit(node.increment)
        finally:
            self.environment = previous
    
    def visit_FunctionDeclaration(self, node: FunctionDeclaration):
        """Visit function declaration."""
        function = Function(node, self.environment)
        self.functions[node.name] = function
    
    def visit_ReturnStatement(self, node: ReturnStatement):
        """Visit return statement."""
        value = None
        if node.value:
            value = self.visit(node.value)
        
        raise ReturnValue(value)
    
    def visit_PrintStatement(self, node: PrintStatement):
        """Visit print statement."""
        value = self.visit(node.expression)
        self.output.write(str(value) + '\n')
    
    def visit_Block(self, node: Block):
        """Visit block statement."""
        self.execute_block(node.statements, Environment(self.environment))
    
    def execute_block(self, statements: List[ASTNode], environment: Environment):
        """
        Execute a block of statements in a given environment.
        
        Args:
            statements: List of statements to execute
            environment: The environment to use
        """
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.visit(statement)
        finally:
            self.environment = previous
    
    def visit_ExpressionStatement(self, node: ExpressionStatement):
        """Visit expression statement."""
        self.visit(node.expression)
    
    def visit_BinaryOp(self, node: BinaryOp) -> Any:
        """Visit binary operation."""
        left = self.visit(node.left)
        right = self.visit(node.right)
        
        # Arithmetic operators
        if node.operator == '+':
            # Support string concatenation
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            return left + right
        elif node.operator == '-':
            return left - right
        elif node.operator == '*':
            return left * right
        elif node.operator == '/':
            if right == 0:
                raise CompilerRuntimeError("Division by zero", node.line, node.column)
            return left / right
        elif node.operator == '%':
            return left % right
        
        # Comparison operators
        elif node.operator == '==':
            return left == right
        elif node.operator == '!=':
            return left != right
        elif node.operator == '<':
            return left < right
        elif node.operator == '<=':
            return left <= right
        elif node.operator == '>':
            return left > right
        elif node.operator == '>=':
            return left >= right
        
        # Logical operators
        elif node.operator == '&&':
            return self.is_truthy(left) and self.is_truthy(right)
        elif node.operator == '||':
            return self.is_truthy(left) or self.is_truthy(right)
        
        raise CompilerRuntimeError(f"Unknown operator: {node.operator}", 
                                  node.line, node.column)
    
    def visit_UnaryOp(self, node: UnaryOp) -> Any:
        """Visit unary operation."""
        operand = self.visit(node.operand)
        
        if node.operator == '-':
            return -operand
        elif node.operator == '!':
            return not self.is_truthy(operand)
        
        raise CompilerRuntimeError(f"Unknown operator: {node.operator}",
                                  node.line, node.column)
    
    def visit_FunctionCall(self, node: FunctionCall) -> Any:
        """Visit function call."""
        # Get the function
        if node.name not in self.functions:
            raise CompilerRuntimeError(f"Undefined function '{node.name}'",
                                      node.line, node.column)
        
        function = self.functions[node.name]
        
        # Evaluate arguments
        arguments = [self.visit(arg) for arg in node.arguments]
        
        # Call the function
        return function.call(self, arguments)
    
    def visit_Variable(self, node: Variable) -> Any:
        """Visit variable reference."""
        try:
            return self.environment.get(node.name)
        except KeyError as e:
            raise CompilerRuntimeError(str(e), node.line, node.column)
    
    def visit_Literal(self, node: Literal) -> Any:
        """Visit literal value."""
        return node.value
    
    # Helper methods
    # --------------
    
    def is_truthy(self, value: Any) -> bool:
        """
        Determine if a value is truthy.
        
        False and None are falsy, everything else is truthy.
        """
        if value is None or value is False:
            return False
        return True
