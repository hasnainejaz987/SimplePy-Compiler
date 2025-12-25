"""
Main Window
===========
Main application window with menu, toolbar, and panels.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import os
from .editor import CodeEditor
from .visualizer import Visualizer
from .theme import Colors, Fonts, Styles
from compiler import Lexer, Parser, SemanticAnalyzer, CodeGenerator
from compiler.errors import CompilerError


class CompilerGUI:
    """
    Main GUI application for the compiler.
    """
    
    def __init__(self, root):
        """
        Initialize the main window.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title('Compiler')
        self.root.geometry('1400x900')
        self.root.configure(bg=Colors.BG_MEDIUM)
        
        # Current file path
        self.current_file = None
        
        # Create menu bar
        self.create_menu()
        
        # Create toolbar
        self.create_toolbar()
        
        # Create main layout
        self.create_layout()
        
        # Status bar
        self.create_status_bar()
        
        # Bind keyboard shortcuts
        self.bind_shortcuts()
    
    def create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label='New', command=self.new_file, accelerator='Ctrl+N')
        file_menu.add_command(label='Open...', command=self.open_file, accelerator='Ctrl+O')
        file_menu.add_command(label='Save', command=self.save_file, accelerator='Ctrl+S')
        file_menu.add_command(label='Save As...', command=self.save_file_as, accelerator='Ctrl+Shift+S')
        file_menu.add_separator()
        file_menu.add_command(label='Exit', command=self.root.quit)
        menubar.add_cascade(label='File', menu=file_menu)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label='Undo', command=lambda: self.editor.text.edit_undo(), accelerator='Ctrl+Z')
        edit_menu.add_command(label='Redo', command=lambda: self.editor.text.edit_redo(), accelerator='Ctrl+Y')
        edit_menu.add_separator()
        edit_menu.add_command(label='Cut', command=lambda: self.editor.text.event_generate('<<Cut>>'), accelerator='Ctrl+X')
        edit_menu.add_command(label='Copy', command=lambda: self.editor.text.event_generate('<<Copy>>'), accelerator='Ctrl+C')
        edit_menu.add_command(label='Paste', command=lambda: self.editor.text.event_generate('<<Paste>>'), accelerator='Ctrl+V')
        menubar.add_cascade(label='Edit', menu=edit_menu)
        
        # Run menu
        run_menu = tk.Menu(menubar, tearoff=0)
        run_menu.add_command(label='Compile', command=self.compile_code, accelerator='F5')
        run_menu.add_command(label='Run', command=self.run_code, accelerator='F6')
        run_menu.add_command(label='Compile & Run', command=self.compile_and_run, accelerator='Ctrl+F5')
        menubar.add_cascade(label='Run', menu=run_menu)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label='About', command=self.show_about)
        help_menu.add_command(label='Language Reference', command=self.show_language_reference)
        menubar.add_cascade(label='Help', menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def create_toolbar(self):
        """Create the toolbar."""
        toolbar = tk.Frame(self.root, **Styles.FRAME, height=40)
        toolbar.pack(side='top', fill='x', padx=5, pady=5)
        
        # Buttons
        btn_new = tk.Button(toolbar, text='📄 New', command=self.new_file, **Styles.BUTTON)
        btn_new.pack(side='left', padx=2)
        
        btn_open = tk.Button(toolbar, text='📁 Open', command=self.open_file, **Styles.BUTTON)
        btn_open.pack(side='left', padx=2)
        
        btn_save = tk.Button(toolbar, text='💾 Save', command=self.save_file, **Styles.BUTTON)
        btn_save.pack(side='left', padx=2)
        
        # Separator
        tk.Frame(toolbar, bg=Colors.BORDER, width=2, height=30).pack(side='left', padx=10)
        
        btn_compile = tk.Button(toolbar, text='🔨 Compile', command=self.compile_code, **Styles.BUTTON)
        btn_compile.pack(side='left', padx=2)
        
        btn_run = tk.Button(toolbar, text='▶️ Run', command=self.run_code, **Styles.BUTTON)
        btn_run.pack(side='left', padx=2)
        
        btn_compile_run = tk.Button(toolbar, text='⚡ Compile & Run', command=self.compile_and_run, **Styles.BUTTON)
        btn_compile_run.pack(side='left', padx=2)
        
        # Separator
        tk.Frame(toolbar, bg=Colors.BORDER, width=2, height=30).pack(side='left', padx=10)
        
        btn_clear = tk.Button(toolbar, text='🗑️ Clear Output', command=self.clear_output, **Styles.BUTTON)
        btn_clear.pack(side='left', padx=2)
    
    def create_layout(self):
        """Create the main layout with panels."""
        # Main container
        main_container = tk.Frame(self.root, **Styles.FRAME)
        main_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Left panel (Editor)
        left_panel = tk.Frame(main_container, **Styles.FRAME)
        left_panel.pack(side='left', fill='both', expand=True)
        
        # Editor label
        editor_label = tk.Label(left_panel, text='Code Editor',
                               bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY,
                               font=(Fonts.UI_FONT, Fonts.UI_LARGE, 'bold'))
        editor_label.pack(anchor='w', pady=(0, 5))
        
        # Code editor
        self.editor = CodeEditor(left_panel)
        self.editor.pack(fill='both', expand=True)
        
        # Right panel (Visualizer and Output)
        right_panel = tk.Frame(main_container, **Styles.FRAME, width=600)
        right_panel.pack(side='right', fill='both', padx=(10, 0))
        right_panel.pack_propagate(False)
        
        # Visualizer
        visualizer_label = tk.Label(right_panel, text='Compilation Details',
                                    bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY,
                                    font=(Fonts.UI_FONT, Fonts.UI_LARGE, 'bold'))
        visualizer_label.pack(anchor='w', pady=(0, 5))
        
        # Visualizer frame with fixed height
        visualizer_frame = tk.Frame(right_panel, **Styles.FRAME, height=300)
        visualizer_frame.pack(fill='both')
        visualizer_frame.pack_propagate(False)
        
        self.visualizer = Visualizer(visualizer_frame)
        self.visualizer.pack(fill='both', expand=True)
        
        # Output console
        output_label = tk.Label(right_panel, text='Output Console',
                               bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY,
                               font=(Fonts.UI_FONT, Fonts.UI_LARGE, 'bold'))
        output_label.pack(anchor='w', pady=(10, 5))
        
        output_frame = tk.Frame(right_panel, **Styles.FRAME)
        output_frame.pack(fill='both', expand=True)
        
        self.output_text = tk.Text(output_frame, **Styles.CONSOLE, wrap='word')
        output_scrollbar = tk.Scrollbar(output_frame, orient='vertical', command=self.output_text.yview)
        self.output_text.config(yscrollcommand=output_scrollbar.set)
        
        self.output_text.pack(side='left', fill='both', expand=True)
        output_scrollbar.pack(side='right', fill='y')
    
    def create_status_bar(self):
        """Create the status bar."""
        self.status_bar = tk.Label(self.root, text='Ready', 
                                  bg=Colors.BG_MEDIUM, fg=Colors.TEXT_PRIMARY,
                                  font=(Fonts.UI_FONT, Fonts.UI_SIZE),
                                  anchor='w', relief='sunken')
        self.status_bar.pack(side='bottom', fill='x')
    
    def bind_shortcuts(self):
        """Bind keyboard shortcuts."""
        self.root.bind('<Control-n>', lambda e: self.new_file())
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-Shift-S>', lambda e: self.save_file_as())
        self.root.bind('<F5>', lambda e: self.compile_code())
        self.root.bind('<F6>', lambda e: self.run_code())
        self.root.bind('<Control-F5>', lambda e: self.compile_and_run())
    
    # File operations
    # ---------------
    
    def new_file(self):
        """Create a new file."""
        if messagebox.askyesno('New File', 'Clear current content?'):
            self.editor.clear()
            self.current_file = None
            self.update_status('New file created')
    
    def open_file(self):
        """Open a file."""
        filepath = filedialog.askopenfilename(
            title='Open File',
            filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')]
        )
        
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.editor.set_text(content)
                self.current_file = filepath
                self.update_status(f'Opened: {os.path.basename(filepath)}')
            except Exception as e:
                messagebox.showerror('Error', f'Failed to open file:\n{str(e)}')
    
    def save_file(self):
        """Save the current file."""
        if self.current_file:
            try:
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(self.editor.get_text())
                
                self.update_status(f'Saved: {os.path.basename(self.current_file)}')
            except Exception as e:
                messagebox.showerror('Error', f'Failed to save file:\n{str(e)}')
        else:
            self.save_file_as()
    
    def save_file_as(self):
        """Save the file with a new name."""
        filepath = filedialog.asksaveasfilename(
            title='Save File As',
            defaultextension='.txt',
            filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')]
        )
        
        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(self.editor.get_text())
                
                self.current_file = filepath
                self.update_status(f'Saved: {os.path.basename(filepath)}')
            except Exception as e:
                messagebox.showerror('Error', f'Failed to save file:\n{str(e)}')
    
    # Compilation and execution
    # -------------------------
    
    def compile_code(self):
        """Compile the code and display results."""
        source_code = self.editor.get_text()
        
        if not source_code.strip():
            self.update_status('No code to compile')
            return
        
        try:
            # Clear previous results
            self.visualizer.clear()
            self.clear_output()
            
            # Lexical analysis
            self.update_status('Lexical analysis...')
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            self.visualizer.display_tokens(tokens)
            
            # Syntax analysis
            self.update_status('Syntax analysis...')
            parser = Parser(tokens)
            ast = parser.parse()
            self.visualizer.display_ast(ast)
            
            # Semantic analysis
            self.update_status('Semantic analysis...')
            analyzer = SemanticAnalyzer()
            analyzer.analyze(ast)
            self.visualizer.display_symbols(analyzer.get_display_table())
            
            # Store AST for execution
            self.compiled_ast = ast
            self.compiled_analyzer = analyzer
            
            self.output_text.insert('end', '✓ Compilation successful!\n', 'success')
            self.output_text.tag_config('success', foreground=Colors.SUCCESS)
            self.update_status('Compilation successful')
            
        except CompilerError as e:
            self.output_text.insert('end', f'✗ {str(e)}\n', 'error')
            self.output_text.tag_config('error', foreground=Colors.ERROR)
            self.update_status('Compilation failed')
        except Exception as e:
            self.output_text.insert('end', f'✗ Unexpected error: {str(e)}\n', 'error')
            self.output_text.tag_config('error', foreground=Colors.ERROR)
            self.update_status('Compilation failed')
    
    def run_code(self):
        """Run the compiled code."""
        if not hasattr(self, 'compiled_ast'):
            messagebox.showwarning('Warning', 'Please compile the code first')
            return
        
        try:
            self.update_status('Executing...')
            
            # Code generation and execution
            generator = CodeGenerator()
            output = generator.execute(self.compiled_ast)
            
            # Display output
            self.output_text.insert('end', '\n--- Program Output ---\n', 'header')
            self.output_text.tag_config('header', foreground=Colors.ACCENT_BLUE, font=(Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE, 'bold'))
            self.output_text.insert('end', output)
            self.output_text.insert('end', '\n--- End of Output ---\n', 'header')
            
            self.update_status('Execution completed')
            
        except CompilerError as e:
            self.output_text.insert('end', f'\n✗ Runtime error: {str(e)}\n', 'error')
            self.update_status('Execution failed')
        except Exception as e:
            self.output_text.insert('end', f'\n✗ Unexpected error: {str(e)}\n', 'error')
            self.update_status('Execution failed')
    
    def compile_and_run(self):
        """Compile and run the code."""
        self.compile_code()
        if hasattr(self, 'compiled_ast'):
            self.run_code()
    
    def clear_output(self):
        """Clear the output console."""
        self.output_text.delete('1.0', 'end')
    
    # Helper methods
    # --------------
    
    def update_status(self, message):
        """Update the status bar."""
        self.status_bar.config(text=message)
    
    def show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            'About',
            'Compiler Construction - Semester Project\n\n'
            'A complete compiler implementation with GUI\n'
            'for a custom programming language.\n\n'
            'Features:\n'
            '• Lexical Analysis\n'
            '• Syntax Analysis\n'
            '• Semantic Analysis\n'
            '• Code Generation\n'
            '• Interactive GUI\n'
        )
    
    def show_language_reference(self):
        """Show language reference."""
        reference = """
Language Reference
==================

Variables:
  let x = 10;
  let name = "John";

Control Structures:
  if (x > 5) {
    print("Greater");
  } else {
    print("Smaller");
  }
  
  while (x > 0) {
    x = x - 1;
  }
  
  for (let i = 0; i < 10; i = i + 1) {
    print(i);
  }

Functions:
  function add(a, b) {
    return a + b;
  }
  
  let result = add(5, 3);

Print:
  print("Hello, World!");
  print(x + y);

Comments:
  // Single-line comment
  /* Multi-line
     comment */
"""
        
        # Create a new window
        ref_window = tk.Toplevel(self.root)
        ref_window.title('Language Reference')
        ref_window.geometry('600x500')
        ref_window.configure(bg=Colors.BG_MEDIUM)
        
        text = tk.Text(ref_window, **Styles.CONSOLE, wrap='word')
        scrollbar = tk.Scrollbar(ref_window, orient='vertical', command=text.yview)
        text.config(yscrollcommand=scrollbar.set)
        
        text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        text.insert('1.0', reference)
        text.config(state='disabled')
