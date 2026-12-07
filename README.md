# win98qt

A lightweight, reusable Windows 98 UI shell for **PySide6** with authentic GDI typography, DPI-aware chunky font sizing, and classic frameless chrome.

## Screenshots

| Controls | Inputs |
| :---: | :---: |
| ![Controls](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/01_controls.png) | ![Inputs](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/02_inputs.png) |
| **Explorer** | **Progress** |
| ![Explorer](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/03_explorer.png) | ![Progress](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/04_progress.png) |
| **Frames** | **Dialogs** |
| ![Frames](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/05_frames.png) | ![Dialogs](https://raw.githubusercontent.com/mirrored-lama/win98qt/main/docs/images/06_dialogs.png) |

Run the interactive widget showcase yourself:

~~~bash
python examples/demo.py
~~~

## Install

Clone or download this repository, then install it from its local folder:

~~~bash
git clone https://github.com/mirrored-lama/win98qt.git
pip install path/to/win98qt
~~~

For editable (development) mode:

~~~bash
pip install -e path/to/win98qt
~~~

## Quickstart

~~~python
import win98qt  # Must be imported BEFORE PySide6 so GDI/DPI env vars are set first
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout


class MyTool(win98qt.Win98Window):
    def __init__(self):
        super().__init__(title="My Utility - Windows 98", brand="v1.0")
        self.add_menu("File", [("Exit", self.close)])

        lay = QVBoxLayout(self.body)
        lay.addWidget(QLabel("Ready."))
        btn = QPushButton("Run")
        btn.clicked.connect(lambda: self.set_status("Done."))
        lay.addWidget(btn)


if __name__ == "__main__":
    win98qt.run(MyTool)
~~~

## Drop-In Usage on an Existing PySide6 App

You don't need to rewrite an existing `QMainWindow` or `QWidget` to use `win98qt` — apply the theme and wrap your existing window. Removing these lines returns your app to stock Qt:

~~~python
THEME = "win98"  # "default" | "win98" (switch takes effect on restart)

if THEME == "win98":
    import win98qt  # Import ONLY the selected theme BEFORE PySide6

import sys
from PySide6.QtWidgets import QApplication
from my_app import MainWindow  # Your untouched existing window

app = QApplication(sys.argv)
win = MainWindow()
if THEME == "win98":
    win98qt.apply_win98_theme(app)
    win = win98qt.wrap(win)

win.show()
sys.exit(app.exec())
~~~

### Drop-In & Auto-Swapping Limitations
- **Restart required:** Switching between `"default"`, `win98qt`, and `win7qt` requires restarting the app (`win98qt` locks `fontengine=gdi` before `QApplication` starts; import only the chosen theme before `PySide6`).
- **Existing custom QSS:** Hardcoded `setStyleSheet(...)` calls in your existing app disable native `QWindowsStyle` bevels and override `win98qt`.
- **Native dialogs:** Existing `QMessageBox`, `QInputDialog`, and `QFileDialog` calls still use the OS window frame unless replaced with `win98qt.info()` / `win98qt.Win98Dialog`.
- **Custom canvases:** `QWebEngineView`, `matplotlib`, or custom `QPainter` widgets ignore Qt themes.

For internals, design decisions, and full API details (for both humans and AI assistants), see [ARCHITECTURE.md](https://github.com/mirrored-lama/win98qt/blob/main/ARCHITECTURE.md).

## Font Credits & Licenses

- **MS Sans Serif** by "lou" (FontStruct: https://fontstruct.com/fontstructions/show/1384746) — CC BY-SA 3.0. See `win98qt/fonts/ms-sans-serif/license.txt`.
- **MS Sans Serif Bold** by "lou" (FontStruct: https://fontstruct.com/fontstructions/show/1384862) — CC BY-SA 3.0. See `win98qt/fonts/ms-sans-serif-bold/license.txt`.