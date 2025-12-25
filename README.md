Compiler Construction - Semester Project

A comprehensive compiler implementation with GUI for a custom programming language, built in Python.

🎯 Project Overview

This project implements a complete compiler pipeline including:
- **Lexical Analysis** (Tokenization)
- **Syntax Analysis** (Parsing)
- **Semantic Analysis** (Type checking and scope management)
- **Code Generation** (Interpretation)
- **Interactive GUI** with syntax highlighting and visualization

## ✨ Features

### Compiler Features
- Complete compilation pipeline from source code to execution
- Comprehensive error reporting with line and column numbers
- Support for variables, functions, control structures, and expressions
- Symbol table management with nested scopes
- Tree-walking interpreter for code execution

### GUI Features
- **Syntax-highlighted code editor** with line numbers
- **Token visualization** showing all lexical tokens
- **AST visualization** displaying the abstract syntax tree
- **Symbol table viewer** showing variable scopes
- **Output console** for program execution results
- **File operations** (New, Open, Save, Save As)
- **Keyboard shortcuts** for quick access
- **Dark theme** for comfortable coding

## 🚀 Language Syntax

### Variables
```javascript
let x = 10;
let name = "John";
let isValid = true;
```

### Control Structures
```javascript
// If-else statement
if (x > 5) {
    print("Greater than 5");
} else {
    print("Less than or equal to 5");
}

// While loop
while (x > 0) {
    print(x);
    x = x - 1;
}

// For loop
for (let i = 0; i < 10; i = i + 1) {
    print(i);
}
```

### Functions
```javascript
function add(a, b) {
    return a + b;
}

let result = add(5, 3);
print(result);
```

### Operators
- **Arithmetic**: `+`, `-`, `*`, `/`, `%`
- **Comparison**: `==`, `!=`, `<`, `<=`, `>`, `>=`
- **Logical**: `&&`, `||`, `!`

### Comments
```javascript
// Single-line comment

/* Multi-line
   comment */
```

## 📁 Project Structure

```
CC_FP/
├── compiler/              # Compiler components
│   ├── __init__.py
│   ├── lexer.py          # Lexical analyzer
│   ├── parser.py         # Syntax analyzer & AST
│   ├── semantic.py       # Semantic analyzer
│   ├── codegen.py        # Code generator/interpreter
│   └── errors.py         # Error handling
├── gui/                   # GUI components
│   ├── __init__.py
│   ├── main_window.py    # Main application window
│   ├── editor.py         # Code editor widget
│   ├── visualizer.py     # Token/AST visualizer
│   └── theme.py          # UI theme and styling
├── examples/              # Example programs
│   ├── hello.txt
│   ├── fibonacci.txt
│   ├── factorial.txt
│   ├── loops.txt
│   └── advanced.txt
├── main.py               # Application entry point
├── README.md             # This file
└── requirements.txt      # Python dependencies
```

## 🛠️ Installation

### Prerequisites
- Python 3.7 or higher
- tkinter (usually comes with Python)

### Setup
1. Clone or download this project
2. Navigate to the project directory:
   ```bash
   cd CC_FP
   ```
3. Install dependencies (if any):
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Usage

### Running the Application
```bash
python main.py
```

### Using the GUI
1. **Write Code**: Type or paste your code in the editor
2. **Compile**: Click "Compile" or press F5 to analyze the code
3. **View Details**: Check the tabs for tokens, AST, and symbol table
4. **Run**: Click "Run" or press F6 to execute the compiled code
5. **Quick Run**: Click "Compile & Run" or press Ctrl+F5 for both steps

### Keyboard Shortcuts
- `Ctrl+N` - New file
- `Ctrl+O` - Open file
- `Ctrl+S` - Save file
- `Ctrl+Shift+S` - Save as
- `F5` - Compile
- `F6` - Run
- `Ctrl+F5` - Compile and run
- `Ctrl+Z` - Undo
- `Ctrl+Y` - Redo

## 📚 Example Programs

The `examples/` directory contains sample programs demonstrating various language features:

- **hello.txt** - Simple hello world program
- **fibonacci.txt** - Fibonacci sequence generator
- **factorial.txt** - Factorial calculator using recursion
- **loops.txt** - Various loop examples
- **advanced.txt** - Advanced features demonstration

## 🏗️ Compiler Architecture

### 1. Lexical Analysis (Lexer)
- Converts source code into tokens
- Recognizes keywords, identifiers, operators, literals
- Handles comments and whitespace
- Tracks line and column numbers

### 2. Syntax Analysis (Parser)
- Builds Abstract Syntax Tree (AST) from tokens
- Implements recursive descent parsing
- Validates syntax according to grammar rules
- Reports syntax errors with precise locations

### 3. Semantic Analysis
- Manages symbol tables for variable scopes
- Checks for undefined variables and functions
- Validates function calls and parameter counts
- Detects variable redeclaration

### 4. Code Generation (Interpreter)
- Tree-walking interpreter
- Executes AST directly
- Manages runtime environment
- Captures output for display

## 🎓 Educational Value

This project demonstrates:
- **Compiler Design Principles**: Complete compilation pipeline
- **Data Structures**: Trees, symbol tables, scopes
- **Algorithms**: Recursive descent parsing, tree traversal
- **Software Engineering**: Modular design, error handling
- **GUI Development**: Interactive application with tkinter
- **Python Programming**: Object-oriented design, type hints

## 🐛 Error Handling

The compiler provides detailed error messages for:
- **Lexical Errors**: Invalid characters, unterminated strings
- **Syntax Errors**: Missing semicolons, unmatched braces
- **Semantic Errors**: Undefined variables, type mismatches
- **Runtime Errors**: Division by zero, undefined functions

All errors include line and column numbers for easy debugging.

## 🔮 Future Enhancements

Possible extensions:
- Arrays and data structures
- More data types (integers, floats, strings as separate types)
- File I/O operations
- Standard library functions
- Optimization passes
- Code generation to bytecode or machine code
- Debugger integration

## 👨‍💻 Development

### Adding New Features
1. Update the lexer to recognize new tokens
2. Extend the parser grammar and AST nodes
3. Add semantic checks if needed
4. Implement code generation for new features
5. Update syntax highlighting in the editor

## 📝 License

This is an academic project for educational purposes.

## 🙏 Acknowledgments

Created as a semester project for Compiler Construction course, demonstrating the complete process of building a compiler from scratch with an interactive GUI.

---

**Note**: This compiler is designed for educational purposes and demonstrates fundamental compiler construction concepts. It implements a simple but complete programming language with all major compilation phases.

SOME EXAMPLES TO TEST YOUR PROJECT:
// Basic program
print("Hello, World!");
print("This is my compiler!");

2
// Factorial using recursion
function factorial(n) {
    if (n <= 1) {
        return 1;
    } else {
        return n * factorial(n - 1);
    }
}

print("5! = ");
print(factorial(5));

print("7! = ");
print(factorial(7));


3

// Global variables will appear in symbol table
let x = 100;
let y = 200;

function fibonacci(n) {
    let a = 0;
    let b = 1;
    let i = 0;
    
    while (i < n) {
        print(a);
        let temp = a + b;
        a = b;
        b = temp;
        i = i + 1;
    }
    
    return a;
}

print("Fibonacci sequence:");
fibonacci(10);


