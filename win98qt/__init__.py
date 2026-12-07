import os
import sys

# Must run BEFORE PySide6 / QApplication is created
if sys.platform == "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "windows:dpiawareness=1:fontengine=gdi")

from .dialogs import Win98Dialog, ask_text, confirm, error, info, warning
from .theme import (
    Win98Style,
    apply_win98_theme,
    find_clunky_pt,
    get_title_font,
    make_pixel_icon,
    make_win98_palette,
    measure_stem_px,
)
from .window import Win98TitleBar, Win98Window, draw_win98_bevel, run, wrap

__all__ = [
    "Win98Dialog",
    "Win98Style",
    "Win98TitleBar",
    "Win98Window",
    "apply_win98_theme",
    "ask_text",
    "confirm",
    "draw_win98_bevel",
    "error",
    "find_clunky_pt",
    "get_title_font",
    "info",
    "make_pixel_icon",
    "make_win98_palette",
    "measure_stem_px",
    "run",
    "warning",
    "wrap",
]