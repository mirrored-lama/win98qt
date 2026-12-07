import sys
from pathlib import Path
from typing import Callable, Type

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenuBar,
    QPushButton,
    QScrollArea,
    QSizeGrip,
    QStatusBar,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from .theme import apply_win98_theme, get_title_font, make_pixel_icon


def draw_win98_bevel(widget: QWidget):
    """Paint the classic Win98 double-pixel 3D outer window bevel."""
    p = QPainter(widget)
    w, h = widget.width(), widget.height()
    p.fillRect(widget.rect(), QColor("#C0C0C0"))
    for i, light, dark in ((0, "#DFDFDF", "#000000"), (1, "#FFFFFF", "#808080")):
        p.fillRect(i, i, w - 2 * i, 1, QColor(light))
        p.fillRect(i, i, 1, h - 2 * i, QColor(light))
        p.fillRect(i, h - 1 - i, w - 2 * i, 1, QColor(dark))
        p.fillRect(w - 1 - i, i, 1, h - 2 * i, QColor(dark))
    p.end()


class CaptionButton(QPushButton):
    """Title bar button with proportional hand-drawn minimize or close symbol."""

    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        black = QColor("#000000")
        w, h = self.width(), self.height()
        m = max(3, min(w, h) // 4)
        if self.kind == "min":
            p.fillRect(m, h - m - 2, max(4, w - 2 * m), 2, black)
        else:
            span = max(4, min(w, h) - 2 * m)
            x0 = (w - span) // 2
            y0 = (h - span) // 2
            for i in range(span):
                p.fillRect(x0 + i, y0 + i, 2, 1, black)
                p.fillRect(x0 + span - 1 - i, y0 + i, 2, 1, black)
        p.end()


class Win98TitleBar(QFrame):
    def __init__(
        self,
        parent: QWidget,
        title: str,
        *,
        show_min: bool = True,
        icon_kind: str | None = "computer",
    ):
        super().__init__(parent)
        self._win = parent
        self._drag_pos = QPoint()
        self._buttons: list[CaptionButton] = []
        self.setStyleSheet("""
            QFrame { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                         stop:0 #000080, stop:1 #1084D0); }
            QLabel { color: #FFFFFF; background: transparent; }
        """)

        row = QHBoxLayout(self)
        row.setContentsMargins(5, 2, 3, 2)
        row.setSpacing(4)

        if icon_kind:
            icon = QLabel()
            icon.setPixmap(make_pixel_icon(icon_kind))
            row.addWidget(icon)

        self.title_lbl = QLabel(title)
        row.addWidget(self.title_lbl, 1)

        actions = [("min", parent.showMinimized), ("close", parent.close)] if show_min else [("close", parent.close)]
        for kind, slot in actions:
            btn = CaptionButton(kind)
            btn.clicked.connect(slot)
            self._buttons.append(btn)
            row.addWidget(btn)

        self.set_title_font(get_title_font())

    def set_title_font(self, font: QFont):
        self.title_lbl.setFont(font)
        fm_h = self.title_lbl.fontMetrics().height()
        self.setMinimumHeight(fm_h + 6)
        btn_h = max(14, fm_h)
        for btn in self._buttons:
            btn.setFixedSize(btn_h + 2, btn_h)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if QApplication.platformName() == "wayland":
                wh = self._win.windowHandle()
                if wh and wh.startSystemMove():
                    event.accept()
                    return
            self._drag_pos = event.globalPosition().toPoint() - self._win.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._win.move(event.globalPosition().toPoint() - self._drag_pos)


class Win98Window(QWidget):
    """Reusable frameless Windows 98 window with bevel, title bar, menu bar, body, and resizable status bar."""

    def __init__(
        self,
        title: str = "Windows 98",
        brand: str = "Win98 Classic",
        size: tuple[int, int] = (460, 440),
        *,
        resizable: bool = False,
        scrollable: bool = False,
    ):
        super().__init__()
        self._resizable = resizable
        self.setWindowTitle(title)
        self.setWindowIcon(QIcon(make_pixel_icon("computer")))
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.resize(*size)
        if resizable:
            self.setMouseTracking(True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(4, 4, 4, 4)
        self.outer.setSpacing(4)

        self.title_bar = Win98TitleBar(self, title)
        self.outer.addWidget(self.title_bar)

        self.menu_bar = QMenuBar()
        self.menu_bar.hide()  # Automatically shown when add_menu() is called
        self.outer.addWidget(self.menu_bar)

        self.body = QWidget()
        if scrollable:
            self.scroll_area = QScrollArea()
            self.scroll_area.setObjectName("Win98BodyScroll")
            self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
            self.scroll_area.setWidgetResizable(True)
            self.scroll_area.setStyleSheet(
                "#Win98BodyScroll { background-color: #C0C0C0; border: none; } "
                "#Win98BodyScroll > #qt_scrollarea_viewport, "
                "#Win98BodyScroll > #qt_scrollarea_viewport > QWidget { background-color: #C0C0C0; }"
            )
            self.scroll_area.setWidget(self.body)
            self.outer.addWidget(self.scroll_area, 1)
        else:
            self.scroll_area = None
            self.outer.addWidget(self.body, 1)

        self.status_frame = QWidget()
        status_row = QHBoxLayout(self.status_frame)
        status_row.setContentsMargins(0, 0, 0, 0)
        status_row.setSpacing(3)
        self.status_lbl = QLabel("Ready")
        self.brand_lbl = QLabel(brand)
        for lbl in (self.status_lbl, self.brand_lbl):
            lbl.setFrameStyle(QFrame.Shape.Panel | QFrame.Shadow.Sunken)
        status_row.addWidget(self.status_lbl, 1)
        status_row.addWidget(self.brand_lbl)
        if resizable:
            status_row.addWidget(QSizeGrip(self))
        self.outer.addWidget(self.status_frame)

    def _edge_at(self, pos: QPoint) -> Qt.Edge:
        margin = 6
        edge = Qt.Edge(0)
        if pos.x() >= self.width() - margin:
            edge |= Qt.Edge.RightEdge
        elif pos.x() <= margin:
            edge |= Qt.Edge.LeftEdge
        if pos.y() >= self.height() - margin:
            edge |= Qt.Edge.BottomEdge
        elif pos.y() <= margin:
            edge |= Qt.Edge.TopEdge
        return edge

    def mouseMoveEvent(self, event):
        if self._resizable:
            edge = self._edge_at(event.position().toPoint())
            if edge in (Qt.Edge.RightEdge | Qt.Edge.BottomEdge, Qt.Edge.LeftEdge | Qt.Edge.TopEdge):
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif edge in (Qt.Edge.LeftEdge | Qt.Edge.BottomEdge, Qt.Edge.RightEdge | Qt.Edge.TopEdge):
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif edge in (Qt.Edge.LeftEdge, Qt.Edge.RightEdge):
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            elif edge in (Qt.Edge.TopEdge, Qt.Edge.BottomEdge):
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            else:
                self.unsetCursor()
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if self._resizable and event.button() == Qt.MouseButton.LeftButton:
            edge = self._edge_at(event.position().toPoint())
            if edge and self.windowHandle():
                self.windowHandle().startSystemResize(edge)
                event.accept()
                return
        super().mousePressEvent(event)

    def add_menu(self, name: str, items: list[tuple[str, Callable] | None]):
        """Add a top-level menu. Pass None inside items for a separator."""
        self.menu_bar.show()
        menu = self.menu_bar.addMenu(name)
        for item in items:
            if item is None:
                menu.addSeparator()
            else:
                label, callback = item
                menu.addAction(label, callback)
        return menu

    def set_status(self, text: str):
        self.status_lbl.setText(text)

    def paintEvent(self, event):
        draw_win98_bevel(self)


def wrap(
    widget: QWidget,
    *,
    title: str | None = None,
    brand: str = "Win98 Classic",
    resizable: bool = True,
    scrollable: bool = False,
    show_status_bar: bool | None = None,
) -> Win98Window:
    """Wrap an existing QMainWindow or QWidget inside Win98Window chrome without modifying its class."""
    win_title = title or widget.windowTitle() or "Windows 98"
    sz = widget.size()
    shell_size = (sz.width() + 8, sz.height() + 34) if (sz.width() > 0 and sz.height() > 0) else (460, 440)

    shell = Win98Window(
        title=win_title,
        brand=brand,
        size=shell_size,
        resizable=resizable,
        scrollable=scrollable,
    )

    has_own_status = isinstance(widget, QMainWindow) and widget.findChild(QStatusBar) is not None
    if show_status_bar is False or (show_status_bar is None and has_own_status):
        shell.status_frame.hide()

    widget.setWindowFlags(Qt.WindowType.Widget)
    lay = QVBoxLayout(shell.body)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    lay.addWidget(widget)
    shell.wrapped = widget

    widget.windowTitleChanged.connect(
        lambda t: (shell.setWindowTitle(t), shell.title_bar.title_lbl.setText(t))
    )
    return shell


def run(
    window_cls: Type[QWidget],
    *,
    font_file: str | Path | None = None,
    bold_font_file: str | Path | None = None,
    pt: int | None = None,
    min_stem_px: int = 2,
    tab_extra_height: int = 3,
    disable_combo_wheel: bool = True,
    **window_kwargs,
):
    """Boot QApplication with Win98 theme + DPI-aware chunky fonts and launch window_cls."""
    app = QApplication(sys.argv)
    _, title_font = apply_win98_theme(
        app,
        font_file=font_file,
        bold_font_file=bold_font_file,
        pt=pt,
        min_stem_px=min_stem_px,
        tab_extra_height=tab_extra_height,
        disable_combo_wheel=disable_combo_wheel,
    )
    win = window_cls(**window_kwargs)
    if isinstance(win, Win98Window):
        win.title_bar.set_title_font(title_font)
    win.show()
    sys.exit(app.exec())