"""
theme.py - Modern styling definitions for DataForge DBMS Studio
"""
import tkinter as tk
from tkinter import ttk

DARK_THEME = {
    'name': 'dark',
    'bg_main': '#1e1e2e',
    'bg_app': '#1e1e2e',
    'bg_sidebar': '#181825',
    'bg_card': '#24273a',
    'bg_surface': '#24273a',
    'bg_input': '#313244',
    'bg_hover': '#363a4f',
    'bg_selected': '#45475a',
    'fg_main': '#cdd6f4',
    'fg_primary': '#cdd6f4',
    'fg_muted': '#a6adc8',
    'subtext': '#a6adc8',
    'text_muted': '#a6adc8',
    'text': '#cdd6f4',
    'fg_highlight': '#ffffff',
    'accent': '#89b4fa',
    'accent_secondary': '#cba6f7',
    'accent_hover': '#b4befe',
    'accent_fg': '#11111b',
    'bg_header': '#181825',
    'info': '#89dceb',
    'success': '#a6e3a1',
    'warning': '#f9e2af',
    'danger': '#f38ba8',
    'error': '#f38ba8',
    'cyan': '#89dceb',
    'magenta': '#f5c2e7',
    'border': '#45475a',
    'code_bg': '#11111b',
    'code_fg': '#f5e0dc',
    'code_keyword': '#cba6f7',
    'code_function': '#89b4fa',
    'code_string': '#a6e3a1',
    'code_comment': '#6c7086',
    'code_number': '#fab387',
    'tree_even': '#1e1e2e',
    'tree_odd': '#24273a',
}

LIGHT_THEME = {
    'name': 'light',
    'bg_main': '#eff1f5',
    'bg_app': '#eff1f5',
    'bg_sidebar': '#e6e9ef',
    'bg_card': '#ffffff',
    'bg_surface': '#ffffff',
    'bg_input': '#dce0e8',
    'bg_hover': '#ccd0da',
    'bg_selected': '#bcc0cc',
    'fg_main': '#4c4f69',
    'fg_primary': '#4c4f69',
    'fg_muted': '#6c6f85',
    'subtext': '#6c6f85',
    'text_muted': '#6c6f85',
    'text': '#4c4f69',
    'fg_highlight': '#20222a',
    'accent': '#1e66f5',
    'accent_secondary': '#8839ef',
    'accent_hover': '#7287fd',
    'accent_fg': '#ffffff',
    'bg_header': '#e6e9ef',
    'info': '#04a5e5',
    'success': '#40a02b',
    'warning': '#df8e1d',
    'danger': '#e64553',
    'error': '#e64553',
    'cyan': '#04a5e5',
    'magenta': '#ea76cb',
    'border': '#ccd0da',
    'code_bg': '#f0f2f7',
    'code_fg': '#4c4f69',
    'code_keyword': '#8839ef',
    'code_function': '#1e66f5',
    'code_string': '#40a02b',
    'code_comment': '#9ca0b0',
    'code_number': '#fe640b',
    'tree_even': '#ffffff',
    'tree_odd': '#f2f4f8',
}

FONT_FAMILY = 'Segoe UI'
FONT_MONO = 'Consolas'

FONTS = {
    'title': (FONT_FAMILY, 13, 'bold'),
    'subtitle': (FONT_FAMILY, 11, 'bold'),
    'subheading': (FONT_FAMILY, 11, 'bold'),
    'heading': (FONT_FAMILY, 14, 'bold'),
    'header': (FONT_FAMILY, 15, 'bold'),
    'caption': (FONT_FAMILY, 9),
    'body': (FONT_FAMILY, 10),
    'body_bold': (FONT_FAMILY, 10, 'bold'),
    'small': (FONT_FAMILY, 9),
    'small_bold': (FONT_FAMILY, 9, 'bold'),
    'code': (FONT_MONO, 10),
    'code_bold': (FONT_MONO, 10, 'bold'),
    'code_medium': (FONT_MONO, 10),
    'code_small': (FONT_MONO, 9),
}

THEMES = {'dark': DARK_THEME, 'light': LIGHT_THEME}

def get_theme(name='dark'):
    return THEMES.get(name, DARK_THEME)

def apply_theme_to_ttk(style, theme):
    bg = theme['bg_main']
    fg = theme['fg_main']
    card_bg = theme['bg_card']
    sidebar_bg = theme['bg_sidebar']
    accent = theme['accent']
    border = theme['border']
    
    try:
        style.theme_use('clam')
    except Exception:
        pass
    
    style.configure('.', background=bg, foreground=fg, font=FONTS['body'])
    style.configure('TFrame', background=bg)
    style.configure('Card.TFrame', background=card_bg)
    style.configure('Surface.TFrame', background=card_bg)
    style.configure('Sidebar.TFrame', background=sidebar_bg)
    
    style.configure('TLabel', background=bg, foreground=fg, font=FONTS['body'])
    style.configure('Surface.TLabel', background=card_bg, foreground=fg)
    style.configure('Sidebar.TLabel', background=sidebar_bg, foreground=fg)
    style.configure('SidebarTitle.TLabel', background=sidebar_bg, foreground=accent, font=FONTS['subtitle'])
    style.configure('Header.TLabel', background=bg, foreground=theme['fg_highlight'], font=FONTS['header'])
    style.configure('Title.TLabel', background=bg, foreground=theme['fg_highlight'], font=FONTS['title'])
    style.configure('Subtitle.TLabel', background=bg, foreground=accent, font=FONTS['subtitle'])
    style.configure('Muted.TLabel', background=bg, foreground=theme['fg_muted'], font=FONTS['small'])
    
    style.configure('TButton', background=card_bg, foreground=fg, font=FONTS['body_bold'], borderwidth=1, padding=(8, 4))
    style.map('TButton',
              background=[('active', theme['bg_hover']), ('pressed', theme['bg_selected'])],
              foreground=[('active', theme['fg_highlight'])])
    
    style.configure('Accent.TButton', background=accent, foreground=theme['accent_fg'], font=FONTS['body_bold'], borderwidth=0, padding=(10, 5))
    style.map('Accent.TButton',
              background=[('active', theme['accent_hover']), ('pressed', accent)])
    
    style.configure('Danger.TButton', background=theme['danger'], foreground='#ffffff', font=FONTS['body_bold'], borderwidth=0, padding=(8, 4))
    style.map('Danger.TButton',
              background=[('active', '#d20f39')])
    
    style.configure('Small.TButton', background=card_bg, foreground=fg, font=FONTS['small'], padding=(6, 2))

    style.configure('TNotebook', background=bg, tabmargins=[2, 4, 2, 0], borderwidth=0)
    style.configure('TNotebook.Tab', background=sidebar_bg, foreground=fg, font=FONTS['body_bold'], padding=[12, 6])
    style.map('TNotebook.Tab',
              background=[('selected', card_bg), ('active', theme['bg_hover'])],
              foreground=[('selected', accent), ('active', theme['fg_highlight'])])
    
    style.configure('Treeview',
              background=theme['tree_even'],
              foreground=fg,
              fieldbackground=theme['tree_even'],
              font=FONTS['body'],
              rowheight=26,
              borderwidth=1,
              relief='solid')
    style.configure('Treeview.Heading',
              background=sidebar_bg,
              foreground=theme['fg_highlight'],
              font=FONTS['body_bold'],
              relief='flat',
              padding=(6, 4))
    style.map('Treeview',
              background=[('selected', theme['bg_selected'])],
              foreground=[('selected', theme['fg_highlight'])])
    style.map('Treeview.Heading',
              background=[('active', theme['bg_hover'])])

    style.configure('TEntry', fieldbackground=theme['bg_input'], foreground=fg)
    style.configure('TCombobox', fieldbackground=theme['bg_input'], foreground=fg)
    style.configure('TLabelframe', background=bg, foreground=fg)
    style.configure('TLabelframe.Label', background=bg, foreground=accent, font=FONTS['body_bold'])
    style.configure('TScrollbar', background=sidebar_bg, troughcolor=bg)

def setup_custom_styles(root, theme_name='dark'):
    style = ttk.Style(root)
    theme = get_theme(theme_name)
    apply_theme_to_ttk(style, theme)
    return style
