"""
Visualizer Widget
=================
Displays tokens, AST, and symbol table in a tabbed interface.
"""

import tkinter as tk
from tkinter import ttk
from .theme import Colors, Fonts, Styles


class Visualizer(tk.Frame):
    """
    Tabbed widget for displaying compilation artifacts.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the visualizer.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent, **Styles.FRAME)
        
        # Create notebook (tabbed interface)
        style = ttk.Style()
        style.theme_use('default')
        
        # Configure notebook style
        style.configure('TNotebook', background=Colors.BG_MEDIUM, borderwidth=0)
        style.configure('TNotebook.Tab', 
                       background=Colors.BG_LIGHT,
                       foreground=Colors.TEXT_PRIMARY,
                       padding=[10, 5],
                       font=(Fonts.UI_FONT, Fonts.UI_SIZE))
        style.map('TNotebook.Tab',
                 background=[('selected', Colors.BG_MEDIUM)],
                 foreground=[('selected', Colors.ACCENT_BLUE)])
        
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.create_tokens_tab()
        self.create_ast_tab()
        self.create_symbols_tab()
    
    def create_tokens_tab(self):
        """Create the tokens display tab."""
        frame = tk.Frame(self.notebook, **Styles.FRAME)
        
        # Create treeview for tokens
        columns = ('Type', 'Value', 'Line', 'Column')
        self.tokens_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.tokens_tree.heading('Type', text='Token Type')
        self.tokens_tree.heading('Value', text='Value')
        self.tokens_tree.heading('Line', text='Line')
        self.tokens_tree.heading('Column', text='Column')
        
        self.tokens_tree.column('Type', width=150)
        self.tokens_tree.column('Value', width=200)
        self.tokens_tree.column('Line', width=60)
        self.tokens_tree.column('Column', width=60)
        
        # Style treeview
        style = ttk.Style()
        style.configure('Treeview',
                       background=Colors.BG_DARK,
                       foreground=Colors.TEXT_PRIMARY,
                       fieldbackground=Colors.BG_DARK,
                       borderwidth=0,
                       font=(Fonts.EDITOR_FONT, Fonts.UI_SIZE))
        style.configure('Treeview.Heading',
                       background=Colors.BG_LIGHT,
                       foreground=Colors.TEXT_PRIMARY,
                       borderwidth=0,
                       font=(Fonts.UI_FONT, Fonts.UI_SIZE, 'bold'))
        style.map('Treeview',
                 background=[('selected', Colors.SELECTION)],
                 foreground=[('selected', Colors.TEXT_PRIMARY)])
        
        # Scrollbar
        scrollbar = tk.Scrollbar(frame, orient='vertical', command=self.tokens_tree.yview)
        self.tokens_tree.config(yscrollcommand=scrollbar.set)
        
        # Layout
        self.tokens_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.notebook.add(frame, text='Tokens')
    
    def create_ast_tab(self):
        """Create the AST display tab."""
        frame = tk.Frame(self.notebook, **Styles.FRAME)
        
        # Create text widget for AST
        self.ast_text = tk.Text(frame, **Styles.CONSOLE, wrap='none')
        
        # Scrollbars
        v_scrollbar = tk.Scrollbar(frame, orient='vertical', command=self.ast_text.yview)
        h_scrollbar = tk.Scrollbar(frame, orient='horizontal', command=self.ast_text.xview)
        self.ast_text.config(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Layout
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')
        self.ast_text.pack(side='left', fill='both', expand=True)
        
        self.notebook.add(frame, text='AST')
    
    def create_symbols_tab(self):
        """Create the symbol table display tab."""
        frame = tk.Frame(self.notebook, **Styles.FRAME)
        
        # Create text widget for symbol table
        self.symbols_text = tk.Text(frame, **Styles.CONSOLE, wrap='none')
        
        # Scrollbars
        v_scrollbar = tk.Scrollbar(frame, orient='vertical', command=self.symbols_text.yview)
        h_scrollbar = tk.Scrollbar(frame, orient='horizontal', command=self.symbols_text.xview)
        self.symbols_text.config(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Layout
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')
        self.symbols_text.pack(side='left', fill='both', expand=True)
        
        self.notebook.add(frame, text='Symbol Table')
    
    def display_tokens(self, tokens):
        """
        Display tokens in the treeview.
        
        Args:
            tokens: List of Token objects
        """
        # Clear existing items
        for item in self.tokens_tree.get_children():
            self.tokens_tree.delete(item)
        
        # Add tokens
        for token in tokens:
            self.tokens_tree.insert('', 'end', values=(
                token.type.name,
                str(token.value),
                token.line,
                token.column
            ))
    
    def display_ast(self, ast_node):
        """
        Display AST in the text widget.
        
        Args:
            ast_node: Root AST node
        """
        self.ast_text.delete('1.0', 'end')
        ast_str = self._format_ast(ast_node)
        self.ast_text.insert('1.0', ast_str)
    
    def _format_ast(self, node, indent=0):
        """
        Format AST node as a string with indentation.
        
        Args:
            node: AST node
            indent: Current indentation level
            
        Returns:
            Formatted string representation
        """
        if node is None:
            return '  ' * indent + 'None\n'
        
        result = '  ' * indent + f'{node.__class__.__name__}\n'
        
        # Get all attributes except line and column
        for attr_name in dir(node):
            if attr_name.startswith('_') or attr_name in ['line', 'column']:
                continue
            
            attr_value = getattr(node, attr_name)
            
            # Skip methods
            if callable(attr_value):
                continue
            
            # Handle lists
            if isinstance(attr_value, list):
                if attr_value:
                    result += '  ' * (indent + 1) + f'{attr_name}:\n'
                    for item in attr_value:
                        if hasattr(item, '__class__') and hasattr(item, 'line'):
                            result += self._format_ast(item, indent + 2)
                        else:
                            result += '  ' * (indent + 2) + f'{item}\n'
            # Handle AST nodes
            elif hasattr(attr_value, '__class__') and hasattr(attr_value, 'line'):
                result += '  ' * (indent + 1) + f'{attr_name}:\n'
                result += self._format_ast(attr_value, indent + 2)
            # Handle simple values
            elif attr_value is not None:
                result += '  ' * (indent + 1) + f'{attr_name}: {attr_value}\n'
        
        return result
    
    def display_symbols(self, symbol_table):
        """
        Display symbol table.
        
        Args:
            symbol_table: SymbolTable object
        """
        self.symbols_text.delete('1.0', 'end')
        
        output = "Symbol Table\n"
        output += "=" * 50 + "\n\n"
        
        for i, scope in enumerate(symbol_table.scopes):
            output += f"Scope {i} (depth {i}):\n"
            output += "-" * 50 + "\n"
            
            if scope:
                for name, value in scope.items():
                    output += f"  {name}: {value}\n"
            else:
                output += "  (empty)\n"
            
            output += "\n"
        
        self.symbols_text.insert('1.0', output)
    
    def clear(self):
        """Clear all displays."""
        # Clear tokens
        for item in self.tokens_tree.get_children():
            self.tokens_tree.delete(item)
        
        # Clear AST
        self.ast_text.delete('1.0', 'end')
        
        # Clear symbols
        self.symbols_text.delete('1.0', 'end')
