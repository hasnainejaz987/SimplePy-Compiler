"""
Semantic Analyzer
=================
Performs semantic analysis on the AST.

The semantic analyzer:
1. Builds and maintains symbol tables for variable/function scopes
2. Checks for undefined variables and functions
3. Validates function calls (correct number of arguments)
4. Detects variable redeclaration in the same scope
"""

from typing import Dict, List, Optional, Any
from .parser import *
from .errors import SemanticError


class SymbolTable:
    """
    Symbol table for managing variable and function scopes.
    
    Uses a stack of dictionaries to handle nested scopes.
    """
    
    def __init__(self):
        """Initialize with global scope."""
        self.scopes: List[Dict[str, Any]] = [{}]  # Stack of scopes
    
    def enter_scope(self):
        """Enter a new scope (e.g., function or block)."""
        self.scopes.append({})
    
    def exit_scope(self):
        """Exit the current scope."""
        if len(self.scopes) > 1:
            self.scopes.pop()
    
    def define(self, name: str, value: Any = None):
        """Define a variable in the current scope."""
        self.scopes[-1][name] = value
    
    def get(self, name: str) -> Optional[Any]:
        """Look up a variable in all scopes (from innermost to outermost)."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None
    
    def exists(self, name: str) -> bool:
        """Check if a variable exists in any scope."""
        for scope in reversed(self.scopes):
            if name in scope:
                return True
        return False
    
    def exists_in_current_scope(self, name: str) -> bool:
        """Check if a variable exists in the current scope only."""
        return name in self.scopes[-1]


class SemanticAnalyzer:
    """
    Performs semantic analysis on the AST.
    
    Usage:
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
    """
    
    def __init__(self):
        """Initialize the semantic analyzer."""
        self.symbol_table = SymbolTable()
        self.functions: Dict[str, int] = {}  # function_name -> parameter_count
        self.in_function = False
        self.in_loop = False
    
    def analyze(self, node: ASTNode):
        """
        Analyze the AST starting from the given node.
        
        Args:
            node: The root AST node (usually Program)
        """
        self.visit(node)
    
    def get_display_table(self):
        """
        Get a display-friendly version of the symbol table.
        This includes both the current symbol table state and registered functions.
        
        Returns:
            A SymbolTable-like object for display purposes
        """
        # Create a copy of the symbol table for display
        display_table = SymbolTable()
        
        # Copy global variables from the actual symbol table
        if self.symbol_table.scopes:
            for var_name, var_value in self.symbol_table.scopes[0].items():
                display_table.scopes[0][var_name] = var_value if var_value is not None else "<declared>"
        
        # Add all functions to the global scope
        for func_name, param_count in self.functions.items():
            display_table.scopes[0][func_name] = f"<function with {param_count} parameters>"
        
        return display_table
    
    def visit(self, node: ASTNode):
        """
        Visit an AST node and dispatch to the appropriate method.
        
        This uses the visitor pattern to handle different node types.
        """
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        """Default visitor for nodes without specific handlers."""
        raise SemanticError(f"No visitor method for {node.__class__.__name__}",
                          node.line, node.column)
    
    # Visitor methods for each AST node type
    # ---------------------------------------
    
    def visit_Program(self, node: Program):
        """Visit program node."""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_VariableDeclaration(self, node: VariableDeclaration):
        """Visit variable declaration."""
        # Check if variable already exists in current scope
        if self.symbol_table.exists_in_current_scope(node.name):
            raise SemanticError(f"Variable '{node.name}' already declared in this scope",
                              node.line, node.column)
        
        # Visit initializer if present
        if node.initializer:
            self.visit(node.initializer)
        
        # Add to symbol table
        self.symbol_table.define(node.name)
    
    def visit_Assignment(self, node: Assignment):
        """Visit assignment statement."""
        # Check if variable exists
        if not self.symbol_table.exists(node.name):
            raise SemanticError(f"Undefined variable '{node.name}'",
                              node.line, node.column)
        
        # Visit the value expression
        self.visit(node.value)
    
    def visit_IfStatement(self, node: IfStatement):
        """Visit if statement."""
        self.visit(node.condition)
        self.visit(node.then_branch)
        
        if node.else_branch:
            self.visit(node.else_branch)
    
    def visit_WhileStatement(self, node: WhileStatement):
        """Visit while statement."""
        self.visit(node.condition)
        
        # Mark that we're in a loop
        old_in_loop = self.in_loop
        self.in_loop = True
        self.visit(node.body)
        self.in_loop = old_in_loop
    
    def visit_ForStatement(self, node: ForStatement):
        """Visit for statement."""
        # Enter new scope for loop variable
        self.symbol_table.enter_scope()
        
        if node.initializer:
            self.visit(node.initializer)
        
        if node.condition:
            self.visit(node.condition)
        
        if node.increment:
            self.visit(node.increment)
        
        # Mark that we're in a loop
        old_in_loop = self.in_loop
        self.in_loop = True
        self.visit(node.body)
        self.in_loop = old_in_loop
        
        self.symbol_table.exit_scope()
    
    def visit_FunctionDeclaration(self, node: FunctionDeclaration):
        """Visit function declaration."""
        # Check if function already exists
        if node.name in self.functions:
            raise SemanticError(f"Function '{node.name}' already declared",
                              node.line, node.column)
        
        # Register function
        self.functions[node.name] = len(node.parameters)
        
        # Enter new scope for function
        self.symbol_table.enter_scope()
        
        # Add parameters to symbol table
        for param in node.parameters:
            if self.symbol_table.exists_in_current_scope(param):
                raise SemanticError(f"Duplicate parameter '{param}'",
                                  node.line, node.column)
            self.symbol_table.define(param)
        
        # Visit function body
        old_in_function = self.in_function
        self.in_function = True
        self.visit(node.body)
        self.in_function = old_in_function
        
        self.symbol_table.exit_scope()
    
    def visit_ReturnStatement(self, node: ReturnStatement):
        """Visit return statement."""
        # Check if we're inside a function
        if not self.in_function:
            raise SemanticError("Return statement outside of function",
                              node.line, node.column)
        
        if node.value:
            self.visit(node.value)
    
    def visit_PrintStatement(self, node: PrintStatement):
        """Visit print statement."""
        self.visit(node.expression)
    
    def visit_Block(self, node: Block):
        """Visit block statement."""
        self.symbol_table.enter_scope()
        
        for statement in node.statements:
            self.visit(statement)
        
        self.symbol_table.exit_scope()
    
    def visit_ExpressionStatement(self, node: ExpressionStatement):
        """Visit expression statement."""
        self.visit(node.expression)
    
    def visit_BinaryOp(self, node: BinaryOp):
        """Visit binary operation."""
        self.visit(node.left)
        self.visit(node.right)
    
    def visit_UnaryOp(self, node: UnaryOp):
        """Visit unary operation."""
        self.visit(node.operand)
    
    def visit_FunctionCall(self, node: FunctionCall):
        """Visit function call."""
        # Check if function exists
        if node.name not in self.functions:
            raise SemanticError(f"Undefined function '{node.name}'",
                              node.line, node.column)
        
        # Check argument count
        expected_args = self.functions[node.name]
        actual_args = len(node.arguments)
        
        if actual_args != expected_args:
            raise SemanticError(
                f"Function '{node.name}' expects {expected_args} arguments, got {actual_args}",
                node.line, node.column
            )
        
        # Visit all arguments
        for arg in node.arguments:
            self.visit(arg)
    
    def visit_Variable(self, node: Variable):
        """Visit variable reference."""
        # Check if variable exists
        if not self.symbol_table.exists(node.name):
            raise SemanticError(f"Undefined variable '{node.name}'",
                              node.line, node.column)
    
    def visit_Literal(self, node: Literal):
        """Visit literal value."""
        # Literals don't need semantic checking
        pass
