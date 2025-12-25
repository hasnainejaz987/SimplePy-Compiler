"""
Compiler Construction - Semester Project
=========================================
Main entry point for the compiler GUI application.

Usage:
    python main.py
"""

import tkinter as tk
from gui import CompilerGUI


def main():
    """Main function to start the application."""
    root = tk.Tk()
    app = CompilerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
