"""
Theme and Styling
==================
Defines colors, fonts, and styling for the GUI.
"""

# Color Palette
# -------------

class Colors:
    """Color scheme for the application."""
    
    # Background colors
    BG_DARK = '#1e1e1e'
    BG_MEDIUM = '#252526'
    BG_LIGHT = '#2d2d30'
    BG_LIGHTER = '#3e3e42'
    
    # Text colors
    TEXT_PRIMARY = '#d4d4d4'
    TEXT_SECONDARY = '#858585'
    TEXT_DISABLED = '#656565'
    
    # Accent colors
    ACCENT_BLUE = '#007acc'
    ACCENT_GREEN = '#4ec9b0'
    ACCENT_ORANGE = '#ce9178'
    ACCENT_PURPLE = '#c586c0'
    ACCENT_YELLOW = '#dcdcaa'
    ACCENT_RED = '#f48771'
    
    # Syntax highlighting colors
    KEYWORD = '#569cd6'
    STRING = '#ce9178'
    NUMBER = '#b5cea8'
    COMMENT = '#6a9955'
    FUNCTION = '#dcdcaa'
    OPERATOR = '#d4d4d4'
    IDENTIFIER = '#9cdcfe'
    
    # UI element colors
    BUTTON_BG = '#0e639c'
    BUTTON_HOVER = '#1177bb'
    BUTTON_ACTIVE = '#094771'
    
    BORDER = '#3e3e42'
    SELECTION = '#264f78'
    LINE_NUMBER_BG = '#1e1e1e'
    LINE_NUMBER_FG = '#858585'
    
    # Status colors
    SUCCESS = '#4ec9b0'
    ERROR = '#f48771'
    WARNING = '#dcdcaa'


class Fonts:
    """Font configurations."""
    
    # Font families
    EDITOR_FONT = 'Consolas'
    UI_FONT = 'Segoe UI'
    
    # Font sizes
    EDITOR_SIZE = 11
    UI_SIZE = 9
    UI_LARGE = 10
    
    # Font weights
    NORMAL = 'normal'
    BOLD = 'bold'


class Styles:
    """Common style configurations."""
    
    # Editor styles
    EDITOR = {
        'bg': Colors.BG_DARK,
        'fg': Colors.TEXT_PRIMARY,
        'insertbackground': Colors.TEXT_PRIMARY,
        'selectbackground': Colors.SELECTION,
        'selectforeground': Colors.TEXT_PRIMARY,
        'font': (Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE),
        'relief': 'flat',
        'borderwidth': 0,
        'padx': 5,
        'pady': 5,
    }
    
    # Line numbers
    LINE_NUMBERS = {
        'bg': Colors.LINE_NUMBER_BG,
        'fg': Colors.LINE_NUMBER_FG,
        'font': (Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE),
        'relief': 'flat',
        'borderwidth': 0,
        'padx': 5,
        'pady': 5,
        'width': 4,
    }
    
    # Output console
    CONSOLE = {
        'bg': Colors.BG_MEDIUM,
        'fg': Colors.TEXT_PRIMARY,
        'font': (Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE),
        'relief': 'flat',
        'borderwidth': 0,
        'padx': 5,
        'pady': 5,
    }
    
    # Button
    BUTTON = {
        'bg': Colors.BUTTON_BG,
        'fg': Colors.TEXT_PRIMARY,
        'font': (Fonts.UI_FONT, Fonts.UI_SIZE),
        'relief': 'flat',
        'borderwidth': 0,
        'padx': 15,
        'pady': 5,
        'cursor': 'hand2',
    }
    
    # Frame
    FRAME = {
        'bg': Colors.BG_MEDIUM,
        'relief': 'flat',
        'borderwidth': 0,
    }
    
    # Label
    LABEL = {
        'bg': Colors.BG_MEDIUM,
        'fg': Colors.TEXT_PRIMARY,
        'font': (Fonts.UI_FONT, Fonts.UI_SIZE),
    }
    
    # Treeview (for token/AST display)
    TREEVIEW = {
        'background': Colors.BG_DARK,
        'foreground': Colors.TEXT_PRIMARY,
        'fieldbackground': Colors.BG_DARK,
        'borderwidth': 0,
        'relief': 'flat',
    }


# Syntax highlighting tags
# -------------------------

SYNTAX_TAGS = {
    'keyword': {'foreground': Colors.KEYWORD, 'font': (Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE, Fonts.BOLD)},
    'string': {'foreground': Colors.STRING},
    'number': {'foreground': Colors.NUMBER},
    'comment': {'foreground': Colors.COMMENT, 'font': (Fonts.EDITOR_FONT, Fonts.EDITOR_SIZE, 'italic')},
    'function': {'foreground': Colors.FUNCTION},
    'operator': {'foreground': Colors.OPERATOR},
    'identifier': {'foreground': Colors.IDENTIFIER},
}
