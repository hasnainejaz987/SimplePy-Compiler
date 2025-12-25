"""
Code Editor Widget
==================
Custom text editor with syntax highlighting and line numbers.
"""

import tkinter as tk
from tkinter import font as tkfont
import re
from .theme import Colors, Fonts, Styles, SYNTAX_TAGS


class LineNumbers(tk.Canvas):
    """
    Line number display for the code editor.
    """
    
    def __init__(self, parent, text_widget, **kwargs):
        """
        Initialize line numbers.
        
        Args:
            parent: Parent widget
            text_widget: The text widget to track
        """
        super().__init__(parent, **kwargs)
        self.text_widget = text_widget
        self.config(bg=Colors.LINE_NUMBER_BG, width=50, relief='flat', borderwidth=0)
    
    def redraw(self, *args):
        """Redraw line numbers."""
        self.delete('all')
        
        # Get the line number of the first visible line
        i = self.text_widget.index('@0,0')
        
        while True:
            dline = self.text_widget.dlineinfo(i)
            if dline is None:
                break
            
            y = dline[1]
            linenum = str(i).split('.')[0]
            self.create_text(
                2, y,
                anchor='nw',
                text=linenum,
                fill=Colors.LINE_NUMBER_FG,
                font=(Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE)
            )
            i = self.text_widget.index(f'{i}+1line')


class CodeEditor(tk.Frame):
    """
    Code editor with syntax highlighting and line numbers.
    """
    
    # Keywords for syntax highlighting
    KEYWORDS = [
        'let', 'if', 'else', 'while', 'for', 'function', 'return', 'print',
        'true', 'false'
    ]
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the code editor.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent, bg=Colors.BG_DARK)
        
        # Create text widget
        self.text = tk.Text(self, **Styles.EDITOR, undo=True, wrap='none')
        
        # Create line numbers
        self.line_numbers = LineNumbers(self, self.text, width=50)
        
        # Create scrollbars
        self.v_scrollbar = tk.Scrollbar(self, orient='vertical', command=self.text.yview)
        self.h_scrollbar = tk.Scrollbar(self, orient='horizontal', command=self.text.xview)
        
        self.text.config(
            yscrollcommand=self.on_text_scroll,
            xscrollcommand=self.h_scrollbar.set
        )
        
        # Layout
        self.line_numbers.pack(side='left', fill='y')
        self.v_scrollbar.pack(side='right', fill='y')
        self.h_scrollbar.pack(side='bottom', fill='x')
        self.text.pack(side='left', fill='both', expand=True)
        
        # Configure syntax highlighting tags
        for tag, style in SYNTAX_TAGS.items():
            self.text.tag_config(tag, **style)
        
        # Bind events
        self.text.bind('<KeyRelease>', self.on_key_release)
        self.text.bind('<Return>', self.on_return)
        self.text.bind('<Tab>', self.on_tab)
        
        # Initial highlight
        self.highlight_syntax()
    
    def on_text_scroll(self, *args):
        """Handle text scrolling."""
        self.v_scrollbar.set(*args)
        self.line_numbers.redraw()
    
    def on_key_release(self, event=None):
        """Handle key release events."""
        self.highlight_syntax()
        self.line_numbers.redraw()
    
    def on_return(self, event=None):
        """Handle return key for auto-indentation."""
        # Get current line
        current_line = self.text.get('insert linestart', 'insert lineend')
        
        # Count leading spaces
        indent = len(current_line) - len(current_line.lstrip())
        
        # Check if line ends with { to increase indent
        if current_line.rstrip().endswith('{'):
            indent += 4
        
        # Insert newline and indentation
        self.text.insert('insert', '\n' + ' ' * indent)
        
        return 'break'  # Prevent default behavior
    
    def on_tab(self, event=None):
        """Handle tab key to insert spaces."""
        self.text.insert('insert', '    ')  # 4 spaces
        return 'break'  # Prevent default behavior
    
    def highlight_syntax(self):
        """Apply syntax highlighting to the entire text."""
        # Remove all existing tags
        for tag in SYNTAX_TAGS.keys():
            self.text.tag_remove(tag, '1.0', 'end')
        
        content = self.text.get('1.0', 'end-1c')
        
        # Highlight comments (must be done first to avoid conflicts)
        # Single-line comments
        for match in re.finditer(r'//.*', content):
            start_idx = f'1.0+{match.start()}c'
            end_idx = f'1.0+{match.end()}c'
            self.text.tag_add('comment', start_idx, end_idx)
        
        # Multi-line comments
        for match in re.finditer(r'/\*.*?\*/', content, re.DOTALL):
            start_idx = f'1.0+{match.start()}c'
            end_idx = f'1.0+{match.end()}c'
            self.text.tag_add('comment', start_idx, end_idx)
        
        # Highlight strings
        for match in re.finditer(r'"[^"]*"', content):
            start_idx = f'1.0+{match.start()}c'
            end_idx = f'1.0+{match.end()}c'
            self.text.tag_add('string', start_idx, end_idx)
        
        for match in re.finditer(r"'[^']*'", content):
            start_idx = f'1.0+{match.start()}c'
            end_idx = f'1.0+{match.end()}c'
            self.text.tag_add('string', start_idx, end_idx)
        
        # Highlight numbers
        for match in re.finditer(r'\b\d+\.?\d*\b', content):
            start_idx = f'1.0+{match.start()}c'
            end_idx = f'1.0+{match.end()}c'
            self.text.tag_add('number', start_idx, end_idx)
        
        # Highlight keywords
        for keyword in self.KEYWORDS:
            pattern = r'\b' + keyword + r'\b'
            for match in re.finditer(pattern, content):
                start_idx = f'1.0+{match.start()}c'
                end_idx = f'1.0+{match.end()}c'
                self.text.tag_add('keyword', start_idx, end_idx)
        
        # Highlight function calls
        for match in re.finditer(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(', content):
            start_idx = f'1.0+{match.start(1)}c'
            end_idx = f'1.0+{match.end(1)}c'
            self.text.tag_add('function', start_idx, end_idx)
        
        # Highlight operators
        operators = [r'\+', r'-', r'\*', r'/', r'%', r'=', r'==', r'!=', 
                    r'<', r'<=', r'>', r'>=', r'&&', r'\|\|', r'!']
        for op in operators:
            for match in re.finditer(op, content):
                start_idx = f'1.0+{match.start()}c'
                end_idx = f'1.0+{match.end()}c'
                self.text.tag_add('operator', start_idx, end_idx)
    
    def get_text(self):
        """Get the text content."""
        return self.text.get('1.0', 'end-1c')
    
    def set_text(self, content):
        """Set the text content."""
        self.text.delete('1.0', 'end')
        self.text.insert('1.0', content)
        self.highlight_syntax()
        self.line_numbers.redraw()
    
    def clear(self):
        """Clear the editor."""
        self.text.delete('1.0', 'end')
        self.line_numbers.redraw()
