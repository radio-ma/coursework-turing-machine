"""Спокойная светлая таблица стилей QSS для симулятора Машины Тьюринга."""

from pathlib import Path

_CHEVRON_DOWN_URL = (Path(__file__).resolve().parent / "chevron_down.svg").as_posix()

LIGHT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f6f7f9;
    color: #1f2937;
    font-family: "Inter", "Noto Sans", "Segoe UI", sans-serif;
    font-size: 13px;
}

QMenuBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e4e8ef;
    padding: 3px 8px;
}

QMenuBar::item {
    background: transparent;
    padding: 5px 10px;
    border-radius: 6px;
}

QMenuBar::item:selected {
    background-color: #ecf2f9;
    color: #4a6fa5;
}

QMenu {
    background-color: #ffffff;
    border: 1px solid #dce2ec;
    border-radius: 8px;
    padding: 5px;
}

QMenu::item {
    padding: 6px 20px;
    border-radius: 5px;
}

QMenu::item:selected {
    background-color: #ecf2f9;
    color: #4a6fa5;
}

QFrame#headerBanner {
    background-color: #ffffff;
    border-bottom: 1px solid #e4e8ef;
}

QLabel#brandMark {
    background-color: #ecf2f9;
    color: #4a6fa5;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 700;
}

QLabel#appTitle {
    background-color: transparent;
    font-size: 16px;
    font-weight: 700;
    color: #1f2937;
}

QLabel#appSubtitle {
    background-color: transparent;
    font-size: 12px;
    color: #64748b;
}

QLabel#dbStatusLabel {
    background-color: #ecf2f9;
    color: #35588c;
    border: 1px solid #d5e2f2;
    border-radius: 8px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
}

QLabel#dbStatusLabel[dbMode="postgres"] {
    background-color: #eaf6f0;
    color: #245c42;
    border-color: #cbe7d7;
}

QFrame[card="true"] {
    background-color: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 12px;
}

QLabel[sectionTitle="true"] {
    background-color: transparent;
    font-size: 15px;
    font-weight: 600;
    color: #1f2937;
}

QLabel[muted="true"] {
    background-color: transparent;
    color: #64748b;
    font-size: 12px;
}

QLabel[badge="state"] {
    background-color: #ecf2f9;
    color: #35588c;
    border-radius: 8px;
    padding: 4px 10px;
    font-weight: 600;
}

QLabel[badge="halted"] {
    background-color: #eaf6f0;
    color: #245c42;
    border-radius: 8px;
    padding: 4px 10px;
    font-weight: 600;
}

QLabel[badge="error"] {
    background-color: #fdf0f0;
    color: #9f3535;
    border-radius: 8px;
    padding: 4px 10px;
    font-weight: 600;
}

QLabel[feedback="error"] {
    background-color: transparent;
    color: #c25555;
    font-size: 12.5px;
}

QLabel[feedback="success"] {
    background-color: transparent;
    color: #3e8e68;
    font-size: 12.5px;
}

QTabWidget::pane {
    border: none;
    background-color: #f6f7f9;
    margin-top: 8px;
}

QTabBar::tab {
    background-color: transparent;
    color: #64748b;
    padding: 8px 18px;
    margin-right: 4px;
    border-radius: 8px;
    font-weight: 500;
}

QTabBar::tab:hover {
    color: #1f2937;
    background-color: #edf1f6;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    color: #4a6fa5;
    border: 1px solid #e4e8ef;
    font-weight: 600;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 1px solid #d2dae6;
    border-radius: 7px;
    padding: 5px 10px;
    min-height: 22px;
    color: #1f2937;
}

QComboBox {
    padding-right: 22px;
    combobox-popup: 0;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 20px;
    border: none;
    background: transparent;
}

QComboBox::down-arrow {
    image: url("__CHEVRON_DOWN__");
    width: 12px;
    height: 12px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border-color: #4a6fa5;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    padding: 2px;
    color: #1f2937;
    selection-background-color: #ecf2f9;
    selection-color: #1f2937;
    outline: 0;
}

QComboBox QAbstractItemView::item {
    min-height: 26px;
    padding: 4px 10px;
    background-color: #ffffff;
    color: #1f2937;
}

QComboBox QAbstractItemView::item:selected,
QComboBox QAbstractItemView::item:hover {
    background-color: #ecf2f9;
    color: #1f2937;
}

QPushButton {
    background-color: #ffffff;
    border: 1px solid #d2dae6;
    border-radius: 8px;
    padding: 6px 14px;
    font-weight: 500;
    color: #1f2937;
}

QPushButton:hover:enabled {
    background-color: #f1f4f8;
}

QPushButton:disabled {
    color: #94a3b8;
    background-color: #f8fafc;
}

QPushButton[variant="primary"] {
    background-color: #4a6fa5;
    border-color: #4a6fa5;
    color: #ffffff;
}

QPushButton[variant="primary"]:hover:enabled {
    background-color: #3d5d8c;
    border-color: #3d5d8c;
}

QPushButton[variant="success"] {
    background-color: #3e8e68;
    border-color: #3e8e68;
    color: #ffffff;
}

QPushButton[variant="success"]:hover:enabled {
    background-color: #337756;
    border-color: #337756;
}

QPushButton[variant="danger"] {
    background-color: #ffffff;
    border-color: #eccaca;
    color: #c25555;
}

QPushButton[variant="danger"]:hover:enabled {
    background-color: #fdf0f0;
}

QPushButton[variant="danger-solid"] {
    background-color: #c25555;
    border-color: #c25555;
    color: #ffffff;
}

QPushButton[variant="danger-solid"]:hover:enabled {
    background-color: #aa4444;
    border-color: #aa4444;
}

QSlider {
    background-color: transparent;
    min-height: 24px;
    padding: 3px 0;
}

QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #e4e8ef;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #9bb6dc;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #4a6fa5;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}

QTableWidget {
    background-color: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
    gridline-color: #eff2f6;
    selection-background-color: #ecf2f9;
    selection-color: #1f2937;
    outline: 0;
}

QHeaderView::section {
    background-color: #f1f4f8;
    color: #64748b;
    font-weight: 600;
    font-size: 12px;
    padding: 7px 10px;
    border: none;
    border-bottom: 1px solid #e4e8ef;
}

QStatusBar {
    background-color: #ffffff;
    border-top: 1px solid #e4e8ef;
    color: #64748b;
    padding: 2px 12px;
}

QComboBoxPrivateContainer {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
}

QListView#comboOverlayList {
    background-color: #ffffff;
    border: 1px solid #d2dae6;
    border-radius: 9px;
    padding: 4px;
    color: #1f2937;
    outline: 0;
}

QListView#comboOverlayList::item {
    min-height: 26px;
    padding: 4px 10px;
    border-radius: 6px;
    color: #1f2937;
    background-color: transparent;
}

QListView#comboOverlayList::item:hover,
QListView#comboOverlayList::item:selected {
    background-color: #ecf2f9;
    color: #35588c;
}

QPushButton#algoInfoBtn {
    background-color: #ecf2f9;
    border: 1px solid #d5e2f2;
    border-radius: 8px;
    color: #35588c;
    font-weight: 700;
    font-size: 14px;
    padding: 0px;
}

QPushButton#algoInfoBtn:hover:enabled {
    background-color: #dfeaf7;
    border-color: #b8cde8;
}

QFrame#menuOverlayFrame {
    background-color: #ffffff;
    border: 1px solid #d2dae6;
    border-radius: 10px;
}

QFrame#menuOverlaySeparator {
    background-color: #e4e8ef;
    border: none;
    margin: 3px 6px;
}

QPushButton[menuItem="true"] {
    background-color: transparent;
    border: none;
    border-radius: 7px;
    padding: 0px;
    text-align: left;
}

QPushButton[menuItem="true"]:hover:enabled {
    background-color: #ecf2f9;
}

QLabel[menuItemLabel="true"] {
    background-color: transparent;
    color: #1f2937;
    font-size: 13px;
}

QLabel[menuShortcutLabel="true"] {
    background-color: transparent;
    color: #64748b;
    font-size: 12px;
}

QLabel#inWindowToolTip {
    background-color: #ffffff;
    border: 1px solid #d2dae6;
    border-radius: 8px;
    padding: 5px 10px;
    color: #1f2937;
    font-size: 12px;
}
""".replace("__CHEVRON_DOWN__", _CHEVRON_DOWN_URL)
