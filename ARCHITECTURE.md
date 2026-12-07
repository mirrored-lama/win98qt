# win98qt Architecture & Design Decisions

This document explains how `win98qt` works under the hood, why specific Qt/Windows decisions were made, and how to use the package correctly (for both humans and AI coding assistants).

## 1. Execution Flow (Startup Order Matters)

Qt 6 locks platform/DPI/font-engine settings inside `QApplication(sys.argv)`. `win98qt` enforces the required boot order automatically:

1. **`import win98qt` (`__init__.py`)**:
   Sets `QT_QPA_PLATFORM="windows:dpiawareness=1:fontengine=gdi"` on `win32` (using `setdefault`) **before** `PySide6` is imported or `QApplication` is constructed.
2. **`win98qt.run(WindowClass, ...)` (`window.py`)**:
   - Creates `QApplication(sys.argv)`.
   - Calls `apply_win98_theme(app, ...)` (`theme.py`):
     - Applies `Win98Style("Windows")` (`QProxyStyle`) + `make_win98_palette()`.
     - Registers bundled `.ttf`/`.otf` files from `win98qt/fonts/` (recursively) via `QFontDatabase.addApplicationFont()` — strictly **after** `QApplication` exists.
     - Picks a DPI-aware point size (`pt`) via `find_clunky_pt()` (unless `pt` is passed explicitly).
     - Applies the regular font to `app` and passes the true bold font to `Win98TitleBar`.
   - Instantiates `WindowClass`, applies the title font, shows the window, and starts `app.exec()`.

## 2. Key Technical Decisions (and Why)

| Decision | Reason |
| :--- | :--- |
| **PySide6 only** | PySide6 is LGPLv3 (free for personal & commercial use), whereas PyQt6 is GPLv3. Sticking to one binding avoids duplicate fallback imports. |
| **`fontengine=gdi` + `PreferFullHinting`** | Qt 6's default Windows DirectWrite engine forces modern ClearType smoothing. Classic Windows GDI with full hinting produces crisp, hard-edged Win98 glyphs. |
| **Colon separator in `QT_QPA_PLATFORM`** | Qt expects `windows:dpiawareness=1:fontengine=gdi` (colons `:`). Commas fail with an invalid option error. |
| **`setPointSize()` instead of locked `setPixelSize()`** | Locked `px` breaks across different monitor DPIs (100% vs 125% vs 150% vs 4K). `pt` scales dynamically with the user's display. |
| **Offscreen `QImage` stem-width probe (`find_clunky_pt`)** | Pixel-style fonts look "lean" when strokes round to `1 px` and suddenly turn "clunky" when strokes cross the `>= 1.5 px -> 2 px` rounding threshold. Rendering `'I'` offscreen at `primaryScreen().devicePixelRatio()` and measuring its middle vertical stem guarantees `>= 2 px` chunky strokes on any font/DPI without manual eyeballing. |
| **Separate bundled Bold font** | Applying synthetic `QFont.setBold(True)` to a regular-only pixel font smears strokes. Loading `MS Sans Serif Bold.ttf` separately gives a crisp title bar (and avoids double-bolding when the bold file registers under its own family name). |
| **Native `QWindowsStyle` + `QPalette`** | Preserves authentic 3D bevels, checkmarks, sliders, and scrollbars without fragile QSS overrides. |
| **`Win98Style(QProxyStyle)` tab height pad** | Native `QWindowsStyle` tabs can clip descenders (`g`, `y`) on retro fonts. Adding `tab_extra_height` (default `3 px`) to `CT_TabBarTab` fixes this cleanly. |
| **Frameless window + `QSizeGrip` + `fontMetrics()` sizing** | Removes modern Windows 11 rounded chrome while keeping smooth dynamic resizing via a bottom-right `QSizeGrip` in the status bar. Title bar height and hand-drawn caption buttons scale from `fontMetrics().height()` instead of rigid pixel sizes. |
| **Hand-drawn pixel icons & Win98 dialogs (`dialogs.py`)** | Qt's `QStyle.StandardPixmap.*` and `QMessageBox`/`QDialog` expose modern Windows 11 icons and rounded window frames. `make_pixel_icon()` draws crisp 16×16/32×32 pixel art, and `Win98Dialog` + popup helpers keep modals 100% Win98. |
| **Classic yellow tooltips** | `make_win98_palette()` sets `ToolTipBase` (`#FFFFE1`) and `ToolTipText` (`#000000`), and `apply_win98_theme()` explicitly calls `QToolTip.setPalette()` and `QToolTip.setFont()` so Windows dark mode doesn't override them. |
| **Global combo-wheel lock, taskbar icon & dialog sounds** | `_NoWheelComboFilter` blocks accidental mouse-wheel changes on closed `QComboBox` widgets; `Win98Window` sets `setWindowIcon(QIcon(make_pixel_icon("computer")))`; alert popups play native `winsound.MessageBeep` chimes on Windows (`QApplication.beep()` fallback elsewhere); title-bar dragging supports Linux Wayland via `startSystemMove()`. |

## 3. Public API Reference

### `win98qt.Win98Window(title="Windows 98", brand="Win98 Classic", size=(460, 440), *, resizable=False, scrollable=False)`
Base `QWidget` subclass providing:
- `self.body`: Empty container `QWidget` — attach your app's main layout here (automatically wrapped in a borderless `#C0C0C0` `QScrollArea` when `scrollable=True`).
- `self.title_bar`: Draggable `Win98TitleBar` (`#000080 -> #1084D0`).
- `self.menu_bar`: `QMenuBar` (hidden until `add_menu()` is called).
- `self.status_lbl` / `self.brand_lbl`: Sunken status bar panels (+ bottom-right `QSizeGrip` and 6 px edge resizing when `resizable=True`).
- `self.add_menu(name: str, items: list[tuple[str, Callable] | None])`: Adds a menu; `None` inserts a separator.
- `self.set_status(text: str)`: Updates the left status bar message.

### Dialogs & Icons (`dialogs.py`, `theme.py`)
- `win98qt.Win98Dialog(parent=None, title="Windows 98", *, resizable=False, icon_kind=None)`: Frameless modal dialog with `self.body` container and 3D outer bevel.
- `win98qt.info(parent, title, message, *, sound=True)` / `warning(...)` / `error(...)`: Classic Win98 alert popups with native system sounds.
- `win98qt.confirm(parent, title, message, *, sound=True) -> bool`: Yes/No confirmation popup.
- `win98qt.ask_text(parent, title, prompt, default="") -> str | None`: Classic text-input popup.
- `win98qt.make_pixel_icon(kind="computer") -> QPixmap`: Hand-drawn pixel icons (`"computer"`, `"info"`, `"warning"`, `"error"`, `"question"`).

### `win98qt.wrap(widget, *, title=None, brand="Win98 Classic", resizable=True, scrollable=False, show_status_bar=None) -> Win98Window`
Wraps an existing `QMainWindow` or `QWidget` inside `Win98Window` chrome without modifying its class (syncs `windowTitleChanged` and hides the shell's status bar automatically if the wrapped `QMainWindow` already has one). Call `win98qt.apply_win98_theme(app)` before `wrap()`.
- **Limitations:** Theme switching requires restarting the app (import only the active theme before `PySide6`); existing custom `setStyleSheet()` rules disable native `QWindowsStyle`; existing `QMessageBox`/`QFileDialog` calls stay OS-native unless switched to `win98qt` dialog helpers.

### `win98qt.run(window_cls, *, font_file=None, bold_font_file=None, pt=None, min_stem_px=2, tab_extra_height=3, disable_combo_wheel=True, **window_kwargs)`
Boots `QApplication`, applies the Win98 theme/fonts, and launches `window_cls(**window_kwargs)`.
- `pt=None`: Auto-detects the smallest `pt` with `>= min_stem_px` rendered stems for the current DPI. Pass an `int` (e.g., `pt=14`) to override manually.
- `font_file` / `bold_font_file`: Optional paths to override the bundled `.ttf`/`.otf` fonts.

## 4. Rules for Downstream Apps
1. Always place `import win98qt` on **line 1** (before any `PySide6` imports).
2. Never call `setStyleSheet(...)` on standard PySide6 widgets — QSS disables native `QWindowsStyle` and strips authentic 3D bevels/arrows.
3. Never use `QMessageBox`, `QInputDialog`, raw `QDialog`, or `QStyle.StandardPixmap.*` — use `win98qt`'s dialog helpers and `make_pixel_icon()`.
4. Never hardcode rigid `setFixedWidth()` / `setFixedHeight()` on text-bearing widgets; use layouts and `setMinimumWidth()`.
5. Escape literal `&` as `&&` in Qt labels and `QGroupBox` titles.