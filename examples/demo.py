import win98qt  # Must be first so GDI/DPI env vars are set before PySide6 loads

from pathlib import Path
from PySide6.QtCore import QDate, QTimer, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLCDNumber,
    QLabel,
    QLineEdit,
    QListWidget,
    QMenu,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class Win98Showcase(win98qt.Win98Window):
    def __init__(self):
        super().__init__(
            title="win98qt Showcase - Definitely Not a Virus",
            brand="Y2K Ready",
            size=(600, 460),
        )

        self._shot_index = 1
        self._progress_val = 42
        self._timer = QTimer(self)
        self._timer.setInterval(75)
        self._timer.timeout.connect(self._tick_progress)

        # Menu bar
        self.add_menu(
            "File",
            [
                ("Save Screenshot (PNG)", self._save_screenshot),
                None,
                ("Exit", self.close),
            ],
        )
        self.add_menu(
            "View",
            [
                ("1. Controls", lambda: self.tabs.setCurrentIndex(0)),
                ("2. Inputs", lambda: self.tabs.setCurrentIndex(1)),
                ("3. Explorer", lambda: self.tabs.setCurrentIndex(2)),
                ("4. Progress", lambda: self.tabs.setCurrentIndex(3)),
                ("5. Frames", lambda: self.tabs.setCurrentIndex(4)),
                ("6. Dialogs", lambda: self.tabs.setCurrentIndex(5)),
            ],
        )
        self.add_menu(
            "Help",
            [
                ("About win98qt...", self._show_about),
            ],
        )

        root = QVBoxLayout(self.body)
        root.setContentsMargins(6, 6, 6, 6)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_controls_tab(), "Controls")
        self.tabs.addTab(self._build_inputs_tab(), "Inputs")
        self.tabs.addTab(self._build_explorer_tab(), "Explorer")
        self.tabs.addTab(self._build_progress_tab(), "Progress")
        self.tabs.addTab(self._build_frames_tab(), "Frames")
        self.tabs.addTab(self._build_dialogs_tab(), "Dialogs")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self.tabs)

        self._on_tab_changed(0)

    # ------------------------------------------------------------------
    # Tab 1: Push Buttons, Toggle/Menu Buttons, Pixel Radios & Checkboxes
    # ------------------------------------------------------------------
    def _build_controls_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(10)

        btn_box = QGroupBox("Buttons (Hover for Classic Yellow Tooltips)")
        btn_row = QHBoxLayout(btn_box)

        b_default = QPushButton("Download RAM")
        b_default.setDefault(True)
        b_default.setToolTip("100% legit free 64MB SDRAM (trust me bro).")
        b_default.clicked.connect(lambda: self.set_status("Added +64 MB of imaginary RAM."))

        b_toggle = QPushButton("Turbo")
        b_toggle.setCheckable(True)
        b_toggle.setChecked(True)
        b_toggle.setToolTip("Makes the CPU fan sound like a jet engine.")
        b_toggle.toggled.connect(lambda v: self.set_status(f"Turbo button: {'ENGAGED' if v else 'Slow mode'}"))

        b_menu = QPushButton("Panic")
        popup = QMenu(b_menu)
        for item in ("Hit Monitor Sideways", "Blow Into Cartridge", "Blame Cosmic Rays"):
            popup.addAction(item, lambda name=item: self.set_status(f"Fix attempted: {name}"))
        b_menu.setMenu(popup)

        b_disabled = QPushButton("Fix Printer")
        b_disabled.setEnabled(False)

        for b in (b_default, b_toggle, b_menu, b_disabled):
            btn_row.addWidget(b)
        btn_row.addStretch(1)
        lay.addWidget(btn_box)

        mid = QHBoxLayout()

        # Custom hand-drawn pixel radio buttons (Win98Style.drawPrimitive)
        radio_box = QGroupBox("Display Mode (Pixel Radios)")
        radio_lay = QVBoxLayout(radio_box)
        for idx, label in enumerate(("320 x 240 (Potato Mode)", "800 x 600 (CRT Glory)", "1024 x 768 (Rich Kid)")):
            rb = QRadioButton(label)
            if idx == 1:
                rb.setChecked(True)
            rb.toggled.connect(lambda checked, text=label: checked and self.set_status(f"Mode: {text}"))
            radio_lay.addWidget(rb)
        rb_off = QRadioButton("4K (Monitor Will Explode)")
        rb_off.setEnabled(False)
        radio_lay.addWidget(rb_off)
        mid.addWidget(radio_box)

        # Checkboxes
        chk_box = QGroupBox("System Options")
        chk_lay = QVBoxLayout(chk_box)

        c1 = QCheckBox("Enable Clippy surveillance")
        c1.setChecked(True)
        c1.toggled.connect(lambda v: self.set_status(f"Clippy is {'watching' if v else 'sad'}"))

        c2 = QCheckBox("Blast startup chime at 3 AM")
        c2.setChecked(True)

        c3 = QCheckBox("Pretend to defragment (Maybe)")
        c3.setTristate(True)
        c3.setCheckState(Qt.CheckState.PartiallyChecked)

        c4 = QCheckBox("Read 400-page EULA (Locked)")
        c4.setEnabled(False)

        for c in (c1, c2, c3, c4):
            chk_lay.addWidget(c)
        mid.addWidget(chk_box)

        lay.addLayout(mid)
        lay.addStretch(1)
        return page

    # ------------------------------------------------------------------
    # Tab 2: Text Inputs, Pickers, Sliders & Lists
    # ------------------------------------------------------------------
    def _build_inputs_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setSpacing(10)

        left_box = QGroupBox("Form Controls")
        form = QFormLayout(left_box)
        form.setSpacing(8)

        name_edit = QLineEdit("MOM-GET-OFF-THE-PHONE")
        name_edit.textChanged.connect(lambda t: self.set_status(f"Computer: {t}"))
        form.addRow("Computer:", name_edit)

        pwd_edit = QLineEdit("hunter2")
        pwd_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Password:", pwd_edit)

        ro_edit = QLineEdit("C:\\Users\\Me\\Homework (420 GB)")
        ro_edit.setReadOnly(True)
        form.addRow("Read-only:", ro_edit)

        workgroup = QComboBox()
        workgroup.setEditable(True)
        workgroup.addItems(["LAN_PARTY_99", "DIALUP_56K", "MOM_DONT_PICK_UP", "NAPSTER_NODE"])
        workgroup.currentTextChanged.connect(lambda t: self.set_status(f"Workgroup: {t}"))
        form.addRow("Workgroup:", workgroup)

        date_edit = QDateEdit(QDate(1998, 6, 25))
        date_edit.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Release Date:", date_edit)

        spin = QSpinBox()
        spin.setRange(0, 100)
        spin.setValue(65)
        spin.setSuffix(" %")

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(65)
        slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        slider.setTickInterval(20)

        slider.valueChanged.connect(spin.setValue)
        spin.valueChanged.connect(slider.setValue)
        slider.valueChanged.connect(lambda v: self.set_status(f"Volume: {v}%"))

        form.addRow("Volume:", spin)
        form.addRow("Level:", slider)
        lay.addWidget(left_box, 3)

        right_box = QGroupBox("Totally Safe Downloads")
        right_lay = QVBoxLayout(right_box)
        lst = QListWidget()
        lst.addItems([
            "Linkin_Park_Numb.mp3.exe",
            "LimeWire Pro (from LimeWire)",
            "BonziBuddy.exe",
            "Space Cadet Pinball",
            "MSN Messenger (Nudge)",
            "Winamp (Whips Llama)",
            "Minesweeper (1st-Click Mine)",
            "IE 4.0 (Still Loading...)",
            "Free_RAM_2000.bat",
        ])
        lst.setCurrentRow(2)
        lst.currentTextChanged.connect(lambda t: self.set_status(f"Selected: {t}"))
        right_lay.addWidget(lst)
        lay.addWidget(right_box, 2)

        return page

    # ------------------------------------------------------------------
    # Tab 3: Explorer View (QSplitter + QTreeWidget + Sortable QTableWidget)
    # ------------------------------------------------------------------
    def _build_explorer_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(6)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left pane: Directory tree
        tree = QTreeWidget()
        tree.setHeaderLabel("All Folders")
        root_c = QTreeWidgetItem(tree, ["Local Disk (C:)"])
        win_dir = QTreeWidgetItem(root_c, ["Totally Normal Stuff"])
        QTreeWidgetItem(win_dir, ["Taxes_1998"])
        QTreeWidgetItem(win_dir, ["Rare_Memes_BMP"])
        QTreeWidgetItem(win_dir, ["Do_Not_Open"])
        prog_dir = QTreeWidgetItem(root_c, ["Games"])
        QTreeWidgetItem(prog_dir, ["Doom_Shareware"])
        QTreeWidgetItem(prog_dir, ["Pinball_3D"])
        tree.expandAll()
        tree.setCurrentItem(win_dir)
        tree.currentItemChanged.connect(
            lambda cur, _: cur and self.set_status(f"Folder: {cur.text(0)}")
        )

        # Right pane: Sortable file/process table
        table = QTableWidget(7, 4)
        table.setHorizontalHeaderLabels(["Name", "Type", "Size", "Status"])
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        rows = [
            ("clippy.exe", "Menace", "999 KB", "Watching"),
            ("bonzi.exe", "Friend?", "4,200 KB", "Singing"),
            ("ie4.exe", "Browser", "64 MB", "Not Responding"),
            ("free_ram.bat", "Sketchy", "1 KB", "Trust Me"),
            ("homework.zip", "Archive", "8.4 GB", "Encrypted"),
            ("winamp.exe", "Legend", "2,048 KB", "Vibing"),
            ("win98qt.py", "UI Shell", "18 KB", "Crisp"),
        ]
        for r, row_data in enumerate(rows):
            for c, val in enumerate(row_data):
                table.setItem(r, c, QTableWidgetItem(val))

        table.selectRow(0)
        table.itemSelectionChanged.connect(
            lambda: self.set_status(f"File: {table.item(table.currentRow(), 0).text()}")
            if table.currentRow() >= 0
            else None
        )

        splitter.addWidget(tree)
        splitter.addWidget(table)
        splitter.setSizes([175, 385])
        lay.addWidget(splitter)
        return page

    # ------------------------------------------------------------------
    # Tab 4: Animated Progress Bar, Busy Bar, LCD Counter & Live Log
    # ------------------------------------------------------------------
    def _build_progress_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(8)

        box = QGroupBox("Downloading More RAM...")
        box_lay = QVBoxLayout(box)

        top_row = QHBoxLayout()
        self.progress_lbl = QLabel("Fetching: 64MB_DDR_FREE.EXE  (42%)")
        top_row.addWidget(self.progress_lbl, 1)

        self.lcd = QLCDNumber(3)
        self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd.setFrameStyle(QFrame.Shape.Panel | QFrame.Shadow.Sunken)
        self.lcd.display(self._progress_val)
        top_row.addWidget(self.lcd)
        box_lay.addLayout(top_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(self._progress_val)
        box_lay.addWidget(self.progress_bar)

        self.busy_bar = QProgressBar()
        self.busy_bar.setRange(0, 0)  # Indeterminate / busy animation
        self.busy_bar.setTextVisible(False)
        box_lay.addWidget(self.busy_bar)

        ctrl_row = QHBoxLayout()
        self.start_btn = QPushButton("Start")
        self.start_btn.setMinimumWidth(76)
        self.start_btn.clicked.connect(self._toggle_progress)

        reset_btn = QPushButton("Reset")
        reset_btn.setMinimumWidth(76)
        reset_btn.clicked.connect(self._reset_progress)

        self.loop_chk = QCheckBox("Loop continuously")
        self.loop_chk.setChecked(True)

        ctrl_row.addWidget(self.start_btn)
        ctrl_row.addWidget(reset_btn)
        ctrl_row.addWidget(self.loop_chk)
        ctrl_row.addStretch(1)
        box_lay.addLayout(ctrl_row)
        lay.addWidget(box)

        log_box = QGroupBox("Transfer Log")
        log_lay = QVBoxLayout(log_box)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlainText(
            "[00:01] Dialing 56k modem... *EEEE-OOOO-KSHHHH*\n"
            "[00:02] Connected at 28.8 kbps (Mom picked up phone)\n"
            "[00:03] Downloading extra RAM from totallylegit.geocities.com..."
        )
        log_lay.addWidget(self.log_view)
        lay.addWidget(log_box, 1)

        return page

    def _toggle_progress(self):
        if self._timer.isActive():
            self._timer.stop()
            self.start_btn.setText("Start")
            self.set_status("Progress paused.")
        else:
            if self._progress_val >= 100:
                self._progress_val = 0
            self._timer.start()
            self.start_btn.setText("Pause")
            self.set_status("Copying files...")

    def _reset_progress(self):
        self._timer.stop()
        self._progress_val = 0
        self.progress_bar.setValue(0)
        self.lcd.display(0)
        self.start_btn.setText("Start")
        self.progress_lbl.setText("Fetching: 64MB_DDR_FREE.EXE  (0%)")
        self.set_status("Progress reset.")

    def _tick_progress(self):
        self._progress_val += 2
        if self._progress_val > 100:
            if self.loop_chk.isChecked():
                self._progress_val = 0
            else:
                self._progress_val = 100
                self._timer.stop()
                self.start_btn.setText("Start")
                self.log_view.append("[Done] Download complete. PC is now 400% faster.")
                self.set_status("RAM installed successfully.")
                return

        self.progress_bar.setValue(self._progress_val)
        self.lcd.display(self._progress_val)
        cab_num = 1 + (self._progress_val // 20)
        self.progress_lbl.setText(f"Fetching: RAM_PART_{cab_num}.CAB  ({self._progress_val}%)")
        if self._progress_val % 20 == 0 and self._progress_val > 0:
            self.log_view.append(f"[{self._progress_val:3d}%] Installed +{cab_num * 8} MB of imaginary RAM")

    # ------------------------------------------------------------------
    # Tab 5: Classic 3D QFrame Bevels & Native ScrollArea
    # ------------------------------------------------------------------
    def _build_frames_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setSpacing(10)

        bevel_box = QGroupBox("3D Frame Bevels")
        bevel_lay = QVBoxLayout(bevel_box)
        bevel_lay.setSpacing(8)

        styles = [
            ("Panel | Raised", QFrame.Shape.Panel | QFrame.Shadow.Raised),
            ("Panel | Sunken", QFrame.Shape.Panel | QFrame.Shadow.Sunken),
            ("WinPanel | Sunken", QFrame.Shape.WinPanel | QFrame.Shadow.Sunken),
            ("Box | Sunken", QFrame.Shape.Box | QFrame.Shadow.Sunken),
        ]
        for label, style in styles:
            lbl = QLabel(label)
            lbl.setFrameStyle(style)
            lbl.setMargin(6)
            bevel_lay.addWidget(lbl)

        sep = QFrame()
        sep.setFrameStyle(QFrame.Shape.HLine | QFrame.Shadow.Sunken)
        bevel_lay.addWidget(sep)
        bevel_lay.addWidget(QLabel("HLine | Sunken divider above"))
        bevel_lay.addStretch(1)
        lay.addWidget(bevel_box, 1)

        scroll_box = QGroupBox("Native ScrollArea")
        scroll_lay = QVBoxLayout(scroll_box)
        area = QScrollArea()
        area.setWidgetResizable(True)

        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        meme_services = [
            "RealPlayer Auto-Updater",
            "Ask.com Browser Toolbar",
            "Yahoo! Search Toolbar",
            "BonziBuddy Helper Daemon",
            "Java Update Scheduler (Every 5 Min)",
            "Clippy Emotional Support",
            "AOL Instant Messenger",
            "56k Modem Screech Enhancer",
            "CRT Degauss Thruster",
            "Floppy Drive Grinding Noise",
            "3D Pipes Screensaver Engine",
            "Cursor Trail Rainbow Injector",
            "BSOD Randomizer Service",
            "Y2K Bug Prevention Patch",
        ]
        for i, svc in enumerate(meme_services, start=1):
            cb = QCheckBox(svc)
            cb.setChecked(i % 3 != 0)
            inner_lay.addWidget(cb)
        area.setWidget(inner)
        scroll_lay.addWidget(area)
        lay.addWidget(scroll_box, 1)

        return page

    # ------------------------------------------------------------------
    # Tab 6: Built-in Pixel Icons & Modal Dialog Helpers
    # ------------------------------------------------------------------
    def _build_dialogs_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(10)

        icon_box = QGroupBox("Built-in Pixel Icons (make_pixel_icon)")
        icon_row = QHBoxLayout(icon_box)
        for kind in ("computer", "info", "warning", "error", "question"):
            cell = QVBoxLayout()
            pic = QLabel()
            pic.setPixmap(win98qt.make_pixel_icon(kind))
            pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl = QLabel(kind)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cell.addWidget(pic)
            cell.addWidget(lbl)
            icon_row.addLayout(cell)
        lay.addWidget(icon_box)

        dlg_box = QGroupBox("Modal Dialog Helpers")
        grid = QGridLayout(dlg_box)
        grid.setSpacing(8)

        buttons = [
            ("Info Dialog", self._dlg_info),
            ("Warning Dialog", self._dlg_warning),
            ("Error Dialog", self._dlg_error),
            ("Confirm (Yes/No)", self._dlg_confirm),
            ("Text Input", self._dlg_ask_text),
            ("Custom Win98Dialog", self._dlg_custom),
        ]
        for i, (label, handler) in enumerate(buttons):
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            grid.addWidget(btn, i // 2, i % 2)

        lay.addWidget(dlg_box)
        lay.addStretch(1)
        return page

    def _dlg_info(self):
        win98qt.info(self, "Task Failed Successfully", "Everything worked, except the part that didn't.")
        self.set_status("Closed: Info dialog")

    def _dlg_warning(self):
        win98qt.warning(self, "Low Disk Space", "Drive C: has 1.44 MB left. Please delete your MP3s immediately.")
        self.set_status("Closed: Warning dialog")

    def _dlg_error(self):
        win98qt.error(self, "Critical Error", "Keyboard not found. Press F1 to continue.")
        self.set_status("Closed: Error dialog")

    def _dlg_confirm(self):
        ok = win98qt.confirm(self, "Speed Boost", "Delete System32 to make your PC run 200% faster?")
        self.set_status(f"System32 fate: {'Deleted (RIP)' if ok else 'Spared'}")

    def _dlg_ask_text(self):
        name = win98qt.ask_text(self, "Gamer Tag", "Enter your 1999 LAN party handle:", default="xX_Win98_Slayer_Xx")
        self.set_status(f"Handle: {name}" if name is not None else "Input cancelled.")

    def _dlg_custom(self):
        dlg = win98qt.Win98Dialog(self, title="CONGRATULATIONS!!!", resizable=True, icon_kind="computer")
        lay = QVBoxLayout(dlg.body)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)

        panel = QLabel(
            "You are the 1,000,000th visitor! (Just kidding — this is a custom resizable Win98Dialog with a 3D bevel and QSizeGrip.)"
        )
        panel.setWordWrap(True)
        panel.setFrameStyle(QFrame.Shape.Panel | QFrame.Shadow.Sunken)
        panel.setMargin(8)
        lay.addWidget(panel)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        ok_btn = QPushButton("OK")
        ok_btn.setMinimumWidth(72)
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(ok_btn)
        lay.addLayout(btn_row)

        dlg.resize(350, 175)
        dlg.exec()
        self.set_status("Closed: Custom Win98Dialog")

    def _show_about(self):
        win98qt.info(
            self,
            "About win98qt",
            "win98qt — Classic Windows 98 UI shell for PySide6 with GDI typography and DPI-aware chunky fonts.",
        )

    # ------------------------------------------------------------------
    # Tab status & built-in PNG capture
    # ------------------------------------------------------------------
    def _on_tab_changed(self, index: int):
        names = ["Controls", "Inputs", "Explorer", "Progress", "Frames", "Dialogs"]
        if 0 <= index < len(names):
            self.set_status(f"Tab {index + 1}/{len(names)}: {names[index]}")

    def _save_screenshot(self):
        out_dir = Path("screenshots")
        out_dir.mkdir(exist_ok=True)
        tab_slug = self.tabs.tabText(self.tabs.currentIndex()).lower()
        out_path = out_dir / f"{self._shot_index:02d}_{tab_slug}.png"
        self._shot_index += 1
        self.grab().save(str(out_path))
        self.set_status(f"Saved {out_path}")


if __name__ == "__main__":
    win98qt.run(Win98Showcase)