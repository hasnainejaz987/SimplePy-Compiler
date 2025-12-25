"""
Error Handling Module
=====================
Defines custom exception classes for different compilation phases.
"""


class CompilerError(Exception):
    """Base class for all compiler errors."""
    
    def __init__(self, message, line=None, column=None):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(self.format_error())
    
    def format_error(self):
        """Format error message with line and column information."""
        if self.line is not None and self.column is not None:
            return f"Error at line {self.line}, column {self.column}: {self.message}"
        elif self.line is not None:
            return f"Error at line {self.line}: {self.message}"
        return f"Error: {self.message}"


class LexerError(CompilerError):
    """Raised during lexical analysis (tokenization)."""
    
    def __init__(self, message, line=None, column=None):
        super().__init__(f"Lexical Error - {message}", line, column)


class ParserError(CompilerError):
    """Raised during syntax analysis (parsing)."""
    
    def __init__(self, message, line=None, column=None):
        super().__init__(f"Syntax Error - {message}", line, column)


class SemanticError(CompilerError):
    """Raised during semantic analysis."""
    
    def __init__(self, message, line=None, column=None):
        super().__init__(f"Semantic Error - {message}", line, column)


class RuntimeError(CompilerError):
    """Raised during code execution."""
    
    def __init__(self, message, line=None, column=None):
        super().__init__(f"Runtime Error - {message}", line, column)
