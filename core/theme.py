"""Tema negro monocromo de Oceanica."""

import tkinter.font as tkfont

# ---- Superficies ----
BG_APP = "#050506"
BG_TITLEBAR = "#08080a"
BG_TOPNAV = "#0a0a0c"
BG_CONTENT = "#050506"
BG_ELEVATED = "#141416"
BG_GLASS = "#0c0c0e"
BG_GLASS_HOVER = "#1a1a1d"
BG_GLASS_LIGHT = "#222226"
BG_GLASS_DEEP = "#030304"

# ---- Tarjetas ----
CARD_BG = "#0b0b0d"
CARD_BG_HOVER = "#18181b"
CARD_BORDER = "#2a2a2e"
CARD_BORDER_HOVER = "#f0f0f2"

# ---- Acentos (se mantienen los nombres por compatibilidad interna) ----
RED_PRIMARY = "#f2f2f3"
RED_BRIGHT = "#ffffff"
RED_HOVER = "#d8d8dc"
RED_DARK = "#3a3a40"
RED_MUTED = "#a0a0a8"
RED_DIM = "#5a5a62"
RED_GHOST = "#141416"

# ---- Texto ----
TEXT_HEADING = "#ffffff"
TEXT_PRIMARY = "#f2f2f3"
TEXT_SECONDARY = "#c4c4ca"
TEXT_MUTED = "#9a9aa2"
TEXT_FAINT = "#77777f"
TEXT_ON_ACCENT = "#000000"

# ---- Bordes / separadores ----
BORDER_SUBTLE = "#222226"
BORDER_STRONG = "#4a4a52"
BORDER_GLOW = "#ffffff"
GLASS_HIGHLIGHT = "#ffffff"
GLASS_REFLECTION = "#3a3a40"
AMBIENT_BLUE = "#1a1a1d"

# ---- Scrollbar ----
SCROLLBAR_TRACK = "#08080a"
SCROLLBAR = "#3a3a40"
SCROLLBAR_HOVER = "#6a6a72"

# ---- Fuentes ----
FONT_FAMILY = "Segoe UI Variable Text"
FONT_DISPLAY = "Bahnschrift"
FONT_MONO = "Cascadia Mono"


def configure_fonts(root):
    """Usa tipografia nativa de Windows con fallbacks seguros."""
    global FONT_FAMILY, FONT_DISPLAY, FONT_MONO
    global FONT_BRAND, FONT_TITLE, FONT_EYEBROW, FONT_SECTION_TITLE
    global FONT_TAB, FONT_TAB_ACTIVE, FONT_CARD_TITLE, FONT_CARD_DESC
    global FONT_SMALL, FONT_BUTTON, FONT_WINDOW_CONTROL

    available = {family.casefold(): family for family in tkfont.families(root)}

    def choose(*families):
        for family in families:
            if family.casefold() in available:
                return available[family.casefold()]
        return families[-1]

    FONT_FAMILY = choose("Segoe UI Variable Text", "Segoe UI", "DejaVu Sans", "Arial")
    FONT_DISPLAY = choose("Bahnschrift", "Segoe UI Variable Display", FONT_FAMILY)
    FONT_MONO = choose("Cascadia Mono", "Consolas")

    FONT_BRAND = (FONT_DISPLAY, 14, "bold")
    FONT_TITLE = (FONT_DISPLAY, 17, "bold")
    FONT_EYEBROW = (FONT_FAMILY, 10, "bold")
    FONT_SECTION_TITLE = (FONT_DISPLAY, 13, "bold")
    FONT_TAB = (FONT_DISPLAY, 11)
    FONT_TAB_ACTIVE = (FONT_DISPLAY, 11, "bold")
    FONT_CARD_TITLE = (FONT_DISPLAY, 11, "bold")
    FONT_CARD_DESC = (FONT_FAMILY, 9)
    FONT_SMALL = (FONT_FAMILY, 9)
    FONT_BUTTON = (FONT_FAMILY, 10, "bold")
    FONT_WINDOW_CONTROL = (FONT_FAMILY, 12)


# Valores iniciales; App los recalcula contra las fuentes instaladas.
FONT_BRAND = (FONT_DISPLAY, 14, "bold")
FONT_TITLE = (FONT_DISPLAY, 17, "bold")
FONT_EYEBROW = (FONT_FAMILY, 10, "bold")
FONT_SECTION_TITLE = (FONT_DISPLAY, 13, "bold")
FONT_TAB = (FONT_FAMILY, 11)
FONT_TAB_ACTIVE = (FONT_FAMILY, 11, "bold")
FONT_CARD_TITLE = (FONT_DISPLAY, 11, "bold")
FONT_CARD_DESC = (FONT_FAMILY, 9)
FONT_SMALL = (FONT_FAMILY, 9)
FONT_BUTTON = (FONT_FAMILY, 10, "bold")
FONT_WINDOW_CONTROL = (FONT_FAMILY, 12)

# ---- Layout ----
TITLEBAR_HEIGHT = 46
TOPNAV_HEIGHT = 46
CONTENT_HEADER_HEIGHT = 50
CARD_HEIGHT = 112
CARD_PAD_X = 6
CARD_PAD_Y = 6
CORNER_RADIUS = 9
SHELL_RADIUS = 16
