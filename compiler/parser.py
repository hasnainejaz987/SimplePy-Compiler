"""
Parser and Abstract Syntax Tree (AST)
======================================
Performs syntax analysis and builds an Abstract Syntax Tree.

The parser takes tokens from the lexer and:
1. Checks if the token sequence follows the grammar rules
2. Builds a tree structure representing the program
3. Reports syntax errors with helpful messages
"""

from typing import List, Optional, Union
from dataclasses import dataclass
from .lexer import Token, TokenType
from .errors import ParserError


# ============================================================================
# AST Node Definitions
# ============================================================================

@dataclass
class ASTNode:
    """Base class for all AST nodes."""
    line: int
    column: int


# Program and Statements
# ----------------------

@dataclass
class Program(ASTNode):
    """Root node representing the entire program."""
    statements: List[ASTNode]


@dataclass
class VariableDeclaration(ASTNode):
    """Variable declaration: let x = 5;"""
    name: str
    initializer: Optional[ASTNode]


@dataclass
class Assignment(ASTNode):
    """Assignment statement: x = 10;"""
    name: str
    value: ASTNode


@dataclass
class IfStatement(ASTNode):
    """If-else statement."""
    condition: ASTNode
    then_branch: ASTNode
    else_branch: Optional[ASTNode]


@dataclass
class WhileStatement(ASTNode):
    """While loop."""
    condition: ASTNode
    body: ASTNode


@dataclass
class ForStatement(ASTNode):
    """For loop: for (init; condition; update) { body }"""
    initializer: Optional[ASTNode]
    condition: Optional[ASTNode]
    increment: Optional[ASTNode]
    body: ASTNode


@dataclass
class FunctionDeclaration(ASTNode):
    """Function declaration."""
    name: str
    parameters: List[str]
    body: ASTNode


@dataclass
class ReturnStatement(ASTNode):
    """Return statement."""
    value: Optional[ASTNode]


@dataclass
class PrintStatement(ASTNode):
    """Print statement."""
    expression: ASTNode


@dataclass
class Block(ASTNode):
    """Block of statements: { ... }"""
    statements: List[ASTNode]


@dataclass
class ExpressionStatement(ASTNode):
    """Expression used as a statement."""
    expression: ASTNode


# Expressions
# -----------

@dataclass
class BinaryOp(ASTNode):
    """Binary operation: left op right"""
    left: ASTNode
    operator: str
    right: ASTNode


@dataclass
class UnaryOp(ASTNode):
    """Unary operation: op operand"""
    operator: str
    operand: ASTNode


@dataclass
class FunctionCall(ASTNode):
    """Function call: func(args)"""
    name: str
    arguments: List[ASTNode]


@dataclass
class Variable(ASTNode):
    """Variable reference."""
    name: str


@dataclass
class Literal(ASTNode):
    """Literal value (number, string, boolean)."""
    value: Union[int, float, str, bool]


# ============================================================================
# Parser
# ============================================================================

class Parser:
    """
    Recursive descent parser for the custom language.
    
    Grammar (simplified):
        program         → statement* EOF
        statement       → varDecl | assignment | ifStmt | whileStmt | forStmt
                        | functionDecl | returnStmt | printStmt | block | exprStmt
        varDecl         → "let" IDENTIFIER ("=" expression)? ";"
        assignment      → IDENTIFIER "=" expression ";"
        ifStmt          → "if" "(" expression ")" statement ("else" statement)?
        whileStmt       → "while" "(" expression ")" statement
        forStmt         → "for" "(" (varDecl | exprStmt | ";") expression? ";" expression? ")" statement
        functionDecl    → "function" IDENTIFIER "(" parameters? ")" block
        returnStmt      → "return" expression? ";"
        printStmt       → "print" "(" expression ")" ";"
        block           → "{" statement* "}"
        exprStmt        → expression ";"
        expression      → logicalOr
        logicalOr       → logicalAnd ("||" logicalAnd)*
        logicalAnd      → equality ("&&" equality)*
        equality        → comparison (("==" | "!=") comparison)*
        comparison      → term (("<" | "<=" | ">" | ">=") term)*
        term            → factor (("+" | "-") factor)*
        factor          → unary (("*" | "/" | "%") unary)*
        unary           → ("!" | "-") unary | call
        call            → primary ("(" arguments? ")")?
        primary         → NUMBER | STRING | "true" | "false" | IDENTIFIER | "(" expression ")"
    """
    
    def __init__(self, tokens: List[Token]):
        """Initialize parser with token list."""
        self.tokens = tokens
        self.current = 0
    
    # Helper methods
    # --------------
    
    def is_at_end(self) -> bool:
        """Check if we've reached the end of tokens."""
        return self.peek().type == TokenType.EOF
    
    def peek(self) -> Token:
        """Get current token without advancing."""
        return self.tokens[self.current]
    
    def previous(self) -> Token:
        """Get the previous token."""
        return self.tokens[self.current - 1]
    
    def advance(self) -> Token:
        """Consume and return current token."""
        if not self.is_at_end():
            self.current += 1
        return self.previous()
    
    def check(self, token_type: TokenType) -> bool:
        """Check if current token is of given type."""
        if self.is_at_end():
            return False
        return self.peek().type == token_type
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types and advance if so."""
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False
    
    def consume(self, token_type: TokenType, message: str) -> Token:
        """Consume a token of the expected type or raise error."""
        if self.check(token_type):
            return self.advance()
        
        current = self.peek()
        raise ParserError(message, current.line, current.column)
    
    def skip_newlines(self):
        """Skip newline tokens."""
        while self.match(TokenType.NEWLINE):
            pass
    
    # Parsing methods
    # ---------------
    
    def parse(self) -> Program:
        """Parse the entire program."""
        statements = []
        
        while not self.is_at_end():
            self.skip_newlines()
            if not self.is_at_end():
                statements.append(self.statement())
            self.skip_newlines()
        
        return Program(statements=statements, line=1, column=1)
    
    def statement(self) -> ASTNode:
        """Parse a statement."""
        self.skip_newlines()
        
        if self.match(TokenType.LET):
            return self.var_declaration()
        if self.match(TokenType.IF):
            return self.if_statement()
        if self.match(TokenType.WHILE):
            return self.while_statement()
        if self.match(TokenType.FOR):
            return self.for_statement()
        if self.match(TokenType.FUNCTION):
            return self.function_declaration()
        if self.match(TokenType.RETURN):
            return self.return_statement()
        if self.match(TokenType.PRINT):
            return self.print_statement()
        if self.check(TokenType.LBRACE):
            return self.block()
        
        # Check for assignment
        if self.check(TokenType.IDENTIFIER):
            # Look ahead to see if it's an assignment
            if self.current + 1 < len(self.tokens) and self.tokens[self.current + 1].type == TokenType.ASSIGN:
                return self.assignment()
        
        return self.expression_statement()
    
    def var_declaration(self) -> VariableDeclaration:
        """Parse variable declaration: let x = 5;"""
        token = self.consume(TokenType.IDENTIFIER, "Expected variable name")
        name = token.value
        
        initializer = None
        if self.match(TokenType.ASSIGN):
            initializer = self.expression()
        
        self.consume(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        return VariableDeclaration(name=name, initializer=initializer, 
                                  line=token.line, column=token.column)
    
    def assignment(self) -> Assignment:
        """Parse assignment: x = 10;"""
        token = self.consume(TokenType.IDENTIFIER, "Expected variable name")
        name = token.value
        
        self.consume(TokenType.ASSIGN, "Expected '='")
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expected ';' after assignment")
        
        return Assignment(name=name, value=value, line=token.line, column=token.column)
    
    def if_statement(self) -> IfStatement:
        """Parse if statement."""
        token = self.previous()
        
        self.consume(TokenType.LPAREN, "Expected '(' after 'if'")
        condition = self.expression()
        self.consume(TokenType.RPAREN, "Expected ')' after condition")
        
        then_branch = self.statement()
        else_branch = None
        
        if self.match(TokenType.ELSE):
            else_branch = self.statement()
        
        return IfStatement(condition=condition, then_branch=then_branch,
                          else_branch=else_branch, line=token.line, column=token.column)
    
    def while_statement(self) -> WhileStatement:
        """Parse while loop."""
        token = self.previous()
        
        self.consume(TokenType.LPAREN, "Expected '(' after 'while'")
        condition = self.expression()
        self.consume(TokenType.RPAREN, "Expected ')' after condition")
        
        body = self.statement()
        
        return WhileStatement(condition=condition, body=body, 
                            line=token.line, column=token.column)
    
    def for_statement(self) -> ForStatement:
        """Parse for loop."""
        token = self.previous()
        
        self.consume(TokenType.LPAREN, "Expected '(' after 'for'")
        
        # Initializer
        initializer = None
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.LET):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()
        
        # Condition
        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expected ';' after loop condition")
        
        # Increment
        increment = None
        if not self.check(TokenType.RPAREN):
            increment = self.expression()
        self.consume(TokenType.RPAREN, "Expected ')' after for clauses")
        
        body = self.statement()
        
        return ForStatement(initializer=initializer, condition=condition,
                          increment=increment, body=body,
                          line=token.line, column=token.column)
    
    def function_declaration(self) -> FunctionDeclaration:
        """Parse function declaration."""
        token = self.previous()
        
        name_token = self.consume(TokenType.IDENTIFIER, "Expected function name")
        name = name_token.value
        
        self.consume(TokenType.LPAREN, "Expected '(' after function name")
        
        parameters = []
        if not self.check(TokenType.RPAREN):
            parameters.append(self.consume(TokenType.IDENTIFIER, "Expected parameter name").value)
            while self.match(TokenType.COMMA):
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expected parameter name").value)
        
        self.consume(TokenType.RPAREN, "Expected ')' after parameters")
        
        body = self.block()
        
        return FunctionDeclaration(name=name, parameters=parameters, body=body,
                                  line=token.line, column=token.column)
    
    def return_statement(self) -> ReturnStatement:
        """Parse return statement."""
        token = self.previous()
        
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()
        
        self.consume(TokenType.SEMICOLON, "Expected ';' after return value")
        return ReturnStatement(value=value, line=token.line, column=token.column)
    
    def print_statement(self) -> PrintStatement:
        """Parse print statement."""
        token = self.previous()
        
        self.consume(TokenType.LPAREN, "Expected '(' after 'print'")
        expression = self.expression()
        self.consume(TokenType.RPAREN, "Expected ')' after expression")
        self.consume(TokenType.SEMICOLON, "Expected ';' after print statement")
        
        return PrintStatement(expression=expression, line=token.line, column=token.column)
    
    def block(self) -> Block:
        """Parse block statement."""
        token = self.consume(TokenType.LBRACE, "Expected '{'")
        
        statements = []
        while not self.check(TokenType.RBRACE) and not self.is_at_end():
            self.skip_newlines()
            if not self.check(TokenType.RBRACE):
                statements.append(self.statement())
            self.skip_newlines()
        
        self.consume(TokenType.RBRACE, "Expected '}' after block")
        return Block(statements=statements, line=token.line, column=token.column)
    
    def expression_statement(self) -> ExpressionStatement:
        """Parse expression statement."""
        expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expected ';' after expression")
        return ExpressionStatement(expression=expr, line=expr.line, column=expr.column)
    
    # Expression parsing (precedence climbing)
    # ----------------------------------------
    
    def expression(self) -> ASTNode:
        """Parse expression."""
        return self.logical_or()
    
    def logical_or(self) -> ASTNode:
        """Parse logical OR expression."""
        expr = self.logical_and()
        
        while self.match(TokenType.OR):
            operator = self.previous().value
            right = self.logical_and()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def logical_and(self) -> ASTNode:
        """Parse logical AND expression."""
        expr = self.equality()
        
        while self.match(TokenType.AND):
            operator = self.previous().value
            right = self.equality()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def equality(self) -> ASTNode:
        """Parse equality expression."""
        expr = self.comparison()
        
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            operator = self.previous().value
            right = self.comparison()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def comparison(self) -> ASTNode:
        """Parse comparison expression."""
        expr = self.term()
        
        while self.match(TokenType.LESS_THAN, TokenType.LESS_EQUAL,
                         TokenType.GREATER_THAN, TokenType.GREATER_EQUAL):
            operator = self.previous().value
            right = self.term()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def term(self) -> ASTNode:
        """Parse addition/subtraction expression."""
        expr = self.factor()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous().value
            right = self.factor()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def factor(self) -> ASTNode:
        """Parse multiplication/division expression."""
        expr = self.unary()
        
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            operator = self.previous().value
            right = self.unary()
            expr = BinaryOp(left=expr, operator=operator, right=right,
                          line=expr.line, column=expr.column)
        
        return expr
    
    def unary(self) -> ASTNode:
        """Parse unary expression."""
        if self.match(TokenType.NOT, TokenType.MINUS):
            operator = self.previous().value
            operand = self.unary()
            return UnaryOp(operator=operator, operand=operand,
                         line=self.previous().line, column=self.previous().column)
        
        return self.call()
    
    def call(self) -> ASTNode:
        """Parse function call."""
        expr = self.primary()
        
        if self.match(TokenType.LPAREN):
            arguments = []
            
            if not self.check(TokenType.RPAREN):
                arguments.append(self.expression())
                while self.match(TokenType.COMMA):
                    arguments.append(self.expression())
            
            self.consume(TokenType.RPAREN, "Expected ')' after arguments")
            
            if isinstance(expr, Variable):
                return FunctionCall(name=expr.name, arguments=arguments,
                                  line=expr.line, column=expr.column)
            else:
                raise ParserError("Can only call functions", expr.line, expr.column)
        
        return expr
    
    def primary(self) -> ASTNode:
        """Parse primary expression."""
        # Boolean literals
        if self.match(TokenType.TRUE):
            token = self.previous()
            return Literal(value=True, line=token.line, column=token.column)
        
        if self.match(TokenType.FALSE):
            token = self.previous()
            return Literal(value=False, line=token.line, column=token.column)
        
        # Number literal
        if self.match(TokenType.NUMBER):
            token = self.previous()
            return Literal(value=token.value, line=token.line, column=token.column)
        
        # String literal
        if self.match(TokenType.STRING):
            token = self.previous()
            return Literal(value=token.value, line=token.line, column=token.column)
        
        # Identifier
        if self.match(TokenType.IDENTIFIER):
            token = self.previous()
            return Variable(name=token.value, line=token.line, column=token.column)
        
        # Grouped expression
        if self.match(TokenType.LPAREN):
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression")
            return expr
        
        token = self.peek()
        raise ParserError(f"Unexpected token: {token.type.name}", token.line, token.column)
