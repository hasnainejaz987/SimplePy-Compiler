"""
GUI Package
===========
Graphical user interface for the compiler.

Modules:
    - theme: UI theme and styling
    - editor: Code editor widget with syntax highlighting
    - visualizer: Token and AST visualization
    - main_window: Main application window
"""

from .main_window import CompilerGUI

__all__ = ['CompilerGUI']
