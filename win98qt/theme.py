from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QImage, QPainter, QPalette, QPixmap, QPolygon, qGray
from PySide6.QtWidgets import QApplication, QComboBox, QProxyStyle, QStyle, QToolTip

FONTS_DIR = Path(__file__).parent / "fonts"
_TITLE_FONT: QFont | None = None
_WHEEL_FILTER: QObject | None = None


class _NoWheelComboFilter(QObject):
    """Prevent accidental mouse-wheel selection changes on closed QComboBox widgets."""

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Wheel and isinstance(obj, QComboBox):
            event.ignore()
            return True
        return super().eventFilter(obj, event)


def make_win98_palette() -> QPalette:
    pal = QPalette()
    cr = QPalette.ColorRole
    colors = {
        cr.Window: "#C0C0C0",
        cr.WindowText: "#000000",
        cr.Base: "#FFFFFF",
        cr.AlternateBase: "#F4F4F4",
        cr.Text: "#000000",
        cr.Button: "#C0C0C0",
        cr.ButtonText: "#000000",
        cr.Light: "#FFFFFF",
        cr.Midlight: "#DFDFDF",
        cr.Dark: "#808080",
        cr.Mid: "#808080",
        cr.Shadow: "#000000",
        cr.Highlight: "#000080",
        cr.HighlightedText: "#FFFFFF",
        cr.ToolTipBase: "#FFFFE1",
        cr.ToolTipText: "#000000",
    }
    for role, color in colors.items():
        pal.setColor(role, QColor(color))
    for role in (cr.WindowText, cr.Text, cr.ButtonText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, QColor("#808080"))
    return pal


_RADIO_PIXELS = (
    "    GGGG    ",
    "  GGBBBBGG  ",
    " GBB....BBW ",
    " GB......DW ",
    "GB........DW",
    "GB........DW",
    "GB........DW",
    "GB........DW",
    " GB......DW ",
    " GDD....DDW ",
    "  WWDDDDWW  ",
    "    WWWW    ",
)

_RADIO_DOT = (
    (5, 4), (6, 4),
    (4, 5), (5, 5), (6, 5), (7, 5),
    (4, 6), (5, 6), (6, 6), (7, 6),
    (5, 7), (6, 7),
)


class Win98Style(QProxyStyle):
    def __init__(self, base_style: str = "Windows", tab_extra_height: int = 3):
        super().__init__(base_style)
        self.tab_extra_height = tab_extra_height

    def sizeFromContents(self, ctype, option, size, widget=None):
        result = super().sizeFromContents(ctype, option, size, widget)
        if ctype == QStyle.ContentsType.CT_TabBarTab:
            result.setHeight(result.height() + self.tab_extra_height)
        return result

    def drawPrimitive(self, element, option, painter, widget=None):
        if element == QStyle.PrimitiveElement.PE_IndicatorRadioButton:
            enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
            sunken = bool(option.state & QStyle.StateFlag.State_Sunken)
            checked = bool(option.state & QStyle.StateFlag.State_On)

            colors = {
                "G": QColor("#808080"),
                "B": QColor("#000000"),
                "D": QColor("#DFDFDF"),
                "W": QColor("#FFFFFF"),
                ".": QColor("#C0C0C0") if (not enabled or sunken) else QColor("#FFFFFF"),
            }
            x0 = option.rect.x() + (option.rect.width() - 12) // 2
            y0 = option.rect.y() + (option.rect.height() - 12) // 2

            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            for y, row in enumerate(_RADIO_PIXELS):
                for x, ch in enumerate(row):
                    if ch in colors:
                        painter.fillRect(x0 + x, y0 + y, 1, 1, colors[ch])
            if checked:
                dot_color = QColor("#000000") if enabled else QColor("#808080")
                for dx, dy in _RADIO_DOT:
                    painter.fillRect(x0 + dx, y0 + dy, 1, 1, dot_color)
            painter.restore()
            return
        super().drawPrimitive(element, option, painter, widget)


def _register_font(path: Path) -> str | None:
    if not path.is_file():
        return None
    font_id = QFontDatabase.addApplicationFont(str(path.resolve()))
    if font_id == -1:
        return None
    families = QFontDatabase.applicationFontFamilies(font_id)
    return families[0] if families else None


def load_bundled_fonts(
    font_file: str | Path | None = None,
    bold_font_file: str | Path | None = None,
) -> tuple[str, str | None]:
    """Load bundled (or custom) regular and bold .ttf/.otf fonts after QApplication exists."""
    regular_family: str | None = None
    bold_family: str | None = None

    if font_file:
        regular_family = _register_font(Path(font_file))
    if bold_font_file:
        bold_family = _register_font(Path(bold_font_file))

    if (regular_family is None or bold_family is None) and FONTS_DIR.is_dir():
        for ext in ("*.ttf", "*.otf"):
            for path in sorted(FONTS_DIR.rglob(ext)):
                fam = _register_font(path)
                if not fam:
                    continue
                if "bold" in path.stem.lower():
                    bold_family = bold_family or fam
                else:
                    regular_family = regular_family or fam

    return regular_family or "MS Sans Serif", bold_family


def measure_stem_px(font: QFont, dpr: float) -> int:
    """Render 'I' offscreen at the screen's DPR and return its middle stem width in physical px."""
    logical = 64
    w = max(32, int(round(logical * dpr)))
    img = QImage(w, w, QImage.Format.Format_Grayscale8)
    img.setDevicePixelRatio(dpr)
    img.fill(255)

    p = QPainter(img)
    p.setFont(font)
    p.setPen(QColor("#000000"))
    p.drawText(0, 0, logical, logical, int(Qt.AlignmentFlag.AlignCenter), "I")
    p.end()

    dark_rows = [y for y in range(w) if any(qGray(img.pixel(x, y)) < 128 for x in range(w))]
    if not dark_rows:
        return 0

    mid_y = dark_rows[len(dark_rows) // 2]
    best, run = 0, 0
    for x in range(w):
        if qGray(img.pixel(x, mid_y)) < 128:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def find_clunky_pt(
    family: str,
    min_stem_px: int = 2,
    start_pt: int = 8,
    max_pt: int = 22,
    fallback_pt: int = 11,
) -> int:
    """Return the smallest pt size whose vertical stem is >= min_stem_px on the user's current DPI."""
    screen = QApplication.primaryScreen()
    dpr = screen.devicePixelRatio() if screen else 1.0
    for pt in range(start_pt, max_pt + 1):
        f = QFont(family)
        f.setPointSize(pt)
        f.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
        if measure_stem_px(f, dpr) >= min_stem_px:
            return pt
    return fallback_pt


def apply_win98_theme(
    app: QApplication,
    *,
    font_file: str | Path | None = None,
    bold_font_file: str | Path | None = None,
    pt: int | None = None,
    min_stem_px: int = 2,
    tab_extra_height: int = 3,
    disable_combo_wheel: bool = True,
) -> tuple[QFont, QFont]:
    """Apply Win98 style, palette, and DPI-aware fonts. Returns (regular_font, title_font)."""
    app.setStyle(Win98Style("Windows", tab_extra_height=tab_extra_height))
    pal = make_win98_palette()
    app.setPalette(pal)
    QToolTip.setPalette(pal)

    global _WHEEL_FILTER
    if disable_combo_wheel:
        if _WHEEL_FILTER is None:
            _WHEEL_FILTER = _NoWheelComboFilter()
        app.installEventFilter(_WHEEL_FILTER)

    regular_family, bold_family = load_bundled_fonts(font_file, bold_font_file)
    chosen_pt = pt if pt is not None else find_clunky_pt(regular_family, min_stem_px=min_stem_px)

    regular_font = QFont(regular_family)
    regular_font.setPointSize(chosen_pt)
    regular_font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    app.setFont(regular_font)
    QToolTip.setFont(regular_font)

    if bold_family:
        title_font = QFont(bold_family)
        title_font.setPointSize(chosen_pt)
        title_font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
        # Only set bold flag if the bold file shares the same family name (avoids double-bolding)
        title_font.setBold(bold_family == regular_family)
    else:
        title_font = QFont(regular_font)

    global _TITLE_FONT
    _TITLE_FONT = QFont(title_font)
    return regular_font, title_font


def get_title_font() -> QFont:
    """Return the active Win98 title bar font (true bold if bundled)."""
    return QFont(_TITLE_FONT) if _TITLE_FONT is not None else QApplication.font()


def make_pixel_icon(kind: str = "computer") -> QPixmap:
    """Return a hand-drawn crisp Win98 pixel-art icon (avoids modern Win11 shell icons)."""
    if kind == "computer":
        pm = QPixmap(16, 14)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.fillRect(2, 1, 12, 9, QColor("#000000"))
        p.fillRect(3, 2, 10, 7, QColor("#C0C0C0"))
        p.fillRect(4, 3, 8, 5, QColor("#008080"))
        p.fillRect(5, 10, 6, 1, QColor("#808080"))
        p.fillRect(1, 11, 14, 3, QColor("#000000"))
        p.fillRect(2, 12, 12, 1, QColor("#FFFFFF"))
        p.end()
        return pm

    pm = QPixmap(32, 32)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    if kind == "warning":
        tri = QPolygon([QPoint(16, 2), QPoint(30, 29), QPoint(2, 29)])
        p.setBrush(QColor("#FFFF00"))
        p.setPen(QColor("#000000"))
        p.drawPolygon(tri)
        p.fillRect(15, 11, 3, 10, QColor("#000000"))
        p.fillRect(15, 23, 3, 3, QColor("#000000"))
    elif kind == "error":
        p.setBrush(QColor("#C00000"))
        p.setPen(QColor("#000000"))
        p.drawEllipse(2, 2, 27, 27)
        for i in range(13):
            p.fillRect(9 + i, 9 + i, 3, 2, QColor("#FFFFFF"))
            p.fillRect(21 - i, 9 + i, 3, 2, QColor("#FFFFFF"))
    elif kind == "question":
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QColor("#000080"))
        p.drawEllipse(2, 2, 27, 27)
        f = QFont(get_title_font())
        f.setPointSize(14)
        p.setFont(f)
        p.drawText(pm.rect(), int(Qt.AlignmentFlag.AlignCenter), "?")
    else:  # "info"
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QColor("#000080"))
        p.drawEllipse(2, 2, 27, 27)
        p.fillRect(14, 8, 4, 3, QColor("#000080"))
        p.fillRect(14, 13, 4, 11, QColor("#000080"))

    p.end()
    return pm