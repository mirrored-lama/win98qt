import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizeGrip,
    QVBoxLayout,
    QWidget,
)

from .theme import make_pixel_icon
from .window import Win98TitleBar, draw_win98_bevel


def _play_sound(kind: str):
    """Play native Windows system sound (falls back to QApplication.beep on non-Windows)."""
    if sys.platform != "win32":
        QApplication.beep()
        return
    try:
        import winsound

        sound_map = {
            "info": winsound.MB_ICONASTERISK,
            "warning": winsound.MB_ICONEXCLAMATION,
            "error": winsound.MB_ICONHAND,
            "question": winsound.MB_ICONQUESTION,
        }
        winsound.MessageBeep(sound_map.get(kind, winsound.MB_OK))
    except Exception:
        pass


class Win98Dialog(QDialog):
    """Frameless modal Windows 98 dialog with 3D outer bevel and draggable title bar."""

    def __init__(
        self,
        parent: QWidget | None = None,
        title: str = "Windows 98",
        *,
        resizable: bool = False,
        icon_kind: str | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setModal(True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(4, 4, 4, 4)
        self.outer.setSpacing(6)

        self.title_bar = Win98TitleBar(self, title, show_min=False, icon_kind=icon_kind)
        self.outer.addWidget(self.title_bar)

        self.body = QWidget()
        self.outer.addWidget(self.body, 1)

        if resizable:
            grip_row = QHBoxLayout()
            grip_row.setContentsMargins(0, 0, 0, 0)
            grip_row.addStretch(1)
            grip_row.addWidget(QSizeGrip(self))
            self.outer.addLayout(grip_row)

    def paintEvent(self, event):
        draw_win98_bevel(self)


def _message_dialog(
    parent: QWidget | None,
    title: str,
    message: str,
    icon_kind: str,
    confirm_mode: bool = False,
    sound: bool = True,
) -> bool:
    dlg = Win98Dialog(parent, title=title)
    lay = QVBoxLayout(dlg.body)
    lay.setContentsMargins(12, 10, 12, 10)
    lay.setSpacing(12)

    msg_row = QHBoxLayout()
    msg_row.setSpacing(12)
    ico = QLabel()
    ico.setPixmap(make_pixel_icon(icon_kind))
    ico.setAlignment(Qt.AlignmentFlag.AlignTop)
    lbl = QLabel(message)
    lbl.setWordWrap(True)
    msg_row.addWidget(ico)
    msg_row.addWidget(lbl, 1)
    lay.addLayout(msg_row)

    btn_row = QHBoxLayout()
    btn_row.setSpacing(6)
    btn_row.addStretch(1)

    if confirm_mode:
        yes_btn = QPushButton("Yes")
        yes_btn.setMinimumWidth(68)
        yes_btn.setDefault(True)
        yes_btn.clicked.connect(dlg.accept)

        no_btn = QPushButton("No")
        no_btn.setMinimumWidth(68)
        no_btn.clicked.connect(dlg.reject)

        btn_row.addWidget(yes_btn)
        btn_row.addWidget(no_btn)
    else:
        ok_btn = QPushButton("OK")
        ok_btn.setMinimumWidth(68)
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(ok_btn)

    btn_row.addStretch(1)
    lay.addLayout(btn_row)

    dlg.setMinimumWidth(280)
    dlg.adjustSize()
    if sound:
        _play_sound(icon_kind)
    return dlg.exec() == QDialog.DialogCode.Accepted


def info(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "info", confirm_mode=False, sound=sound)


def warning(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "warning", confirm_mode=False, sound=sound)


def error(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "error", confirm_mode=False, sound=sound)


def confirm(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> bool:
    return _message_dialog(parent, title, message, "question", confirm_mode=True, sound=sound)


def ask_text(parent: QWidget | None, title: str, prompt: str, default: str = "") -> str | None:
    dlg = Win98Dialog(parent, title=title)
    lay = QVBoxLayout(dlg.body)
    lay.setContentsMargins(12, 10, 12, 10)
    lay.setSpacing(8)

    lay.addWidget(QLabel(prompt))
    edit = QLineEdit(default)
    edit.selectAll()
    lay.addWidget(edit)

    btn_row = QHBoxLayout()
    btn_row.setSpacing(6)
    btn_row.addStretch(1)

    ok_btn = QPushButton("OK")
    ok_btn.setMinimumWidth(68)
    ok_btn.setDefault(True)
    ok_btn.clicked.connect(dlg.accept)

    cancel_btn = QPushButton("Cancel")
    cancel_btn.setMinimumWidth(68)
    cancel_btn.clicked.connect(dlg.reject)

    btn_row.addWidget(ok_btn)
    btn_row.addWidget(cancel_btn)
    lay.addLayout(btn_row)

    dlg.setMinimumWidth(300)
    dlg.adjustSize()
    edit.setFocus()
    if dlg.exec() == QDialog.DialogCode.Accepted:
        return edit.text()
    return None