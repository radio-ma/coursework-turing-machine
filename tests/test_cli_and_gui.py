"""Тесты консольного интерфейса (CLI) и графического интерфейса PySide6 (.ui)."""

import os

import pytest

from turing_sim.cli import main as cli_main
from turing_sim.database import DatabaseConfig

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pyside6_widgets = pytest.importorskip("PySide6.QtWidgets")


@pytest.fixture(scope="module")
def qapp():
    app = pyside6_widgets.QApplication.instance()
    if app is None:
        app = pyside6_widgets.QApplication([])
    return app


def test_cli_commands_and_db(capsys, tmp_path, monkeypatch):
    sqlite_file = tmp_path / "cli_test.db"
    monkeypatch.setenv("TURING_SQLITE_PATH", str(sqlite_file))

    assert cli_main(["list"]) == 0
    assert "unary_multiplication" in capsys.readouterr().out

    assert cli_main(["run", "--algo", "unary_multiplication", "--input", "111*11"]) == 0
    assert "111*11=111111" in capsys.readouterr().out

    assert cli_main(["bench", "--algo", "unary_increment"]) == 0
    assert "n =  1" in capsys.readouterr().out

    assert cli_main(["bench", "--algo", "all", "--parallel"]) == 0
    assert "ProcessPoolExecutor" in capsys.readouterr().out

    assert cli_main(["bookmarks", "--seed"]) == 0
    assert "Эталон: умножение 3 × 2" in capsys.readouterr().out

    assert (
        cli_main(
            [
                "save-bookmark",
                "--label",
                "CLI метка",
                "--algo",
                "bitwise_inversion",
                "--input",
                "1010",
            ]
        )
        == 0
    )
    assert "CLI метка" in capsys.readouterr().out

    assert cli_main(["logs", "--limit", "10"]) == 0
    assert "saved_bookmark" in capsys.readouterr().out

    assert cli_main(["delete-last"]) == 0
    assert "CLI метка" in capsys.readouterr().out

    assert cli_main(["run", "--algo", "unknown"]) == 2
    assert cli_main(["run", "--algo", "bitwise_inversion", "--input", "102"]) == 2


def test_gui_main_window_ui_animation_and_db(qapp, tmp_path, monkeypatch):
    from turing_sim.gui.main_window import MainWindow

    db_cfg = DatabaseConfig(backend="sqlite", dsn=str(tmp_path / "gui_test.db"))
    win = MainWindow(db_config=db_cfg)
    assert win.ui.tabs.count() == 3
    assert win.ui.presetCombo.count() == 5
    # Стартовые метки из БД загружаются при старте
    assert win.ui.bookmarksTable.rowCount() == 5
    assert win.ui.activityTable.rowCount() >= 1

    # Проверяем наличие QPropertyAnimation на виджете ленты
    anim = win.sim_ctrl.tape_widget.animation
    assert anim.duration() > 0

    # Выполняем унарный инкремент пошагово и до конца
    win.ui.inputEdit.setText("111")
    win.sim_ctrl.apply_input_and_reset()
    win.sim_ctrl.step_forward()
    assert win.sim_ctrl.machine.step_count == 1
    win.sim_ctrl.run_to_end()
    assert win.sim_ctrl.machine.tape.content() == "1111"
    assert win.ui.traceTable.rowCount() == 4

    # Сохраняем метку в БД через GUI (вместе с комментарием) и проверяем «Последнее удаление»
    win.ui.bookmarkLabelEdit.setText("GUI тест 111->1111")
    win.ui.bookmarkNotesEdit.setText("Заметка к тесту")
    win.db_ctrl.save_current_bookmark()
    assert win.ui.bookmarksTable.rowCount() == 6
    assert win.ui.bookmarksTable.columnCount() == 7
    assert win.ui.bookmarksTable.item(0, 5).text() == "Заметка к тесту"

    # Переключаемся на палиндром и проверяем загрузку сохранённой метки назад
    win.ui.presetCombo.setCurrentIndex(3)
    win.ui.inputEdit.setText("1011")
    win.sim_ctrl.apply_input_and_reset()
    win.sim_ctrl.run_to_end()
    assert win.sim_ctrl.machine.tape.content() == "N"

    win.ui.bookmarksTable.selectRow(0)
    win.db_ctrl.load_selected_bookmark()
    assert win.sim_ctrl.machine.initial_input == "111"
    assert win.sim_ctrl.machine.step_count == 4
    assert win.sim_ctrl.machine.tape.content() == "1111"

    win.db_ctrl.delete_last_bookmark()
    assert win.ui.bookmarksTable.rowCount() == 5

    # Проверка сценария: 2 шага -> сохранить метку -> сбросить -> загрузить -> остаёмся на 2-м шаге
    win.ui.inputEdit.setText("111")
    win.sim_ctrl.apply_input_and_reset()
    win.sim_ctrl.step_forward()
    win.sim_ctrl.step_forward()
    assert win.sim_ctrl.machine.step_count == 2
    assert win.sim_ctrl.machine.tape.head_pos == 2
    win.ui.bookmarkLabelEdit.setText("Метка на 2 шаге")
    win.db_ctrl.save_current_bookmark()
    win.sim_ctrl.reset_machine()
    assert win.sim_ctrl.machine.step_count == 0
    win.ui.bookmarksTable.selectRow(0)
    win.db_ctrl.load_selected_bookmark()
    assert win.sim_ctrl.machine.step_count == 2
    assert win.sim_ctrl.machine.tape.head_pos == 2
    win.db_ctrl.delete_last_bookmark()

    # Проверка реального клика мышью по QComboBox, оверлею списка, меню и кнопке '?'
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QMessageBox

    win.show()
    qapp.processEvents()

    # Клик по sampleCombo открывает белый оверлей, клик по 2-му пункту меняет ввод
    QTest.mouseClick(win.ui.sampleCombo, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    popup = win.ui.sampleCombo._overlay_manager._popup
    assert popup is not None and popup.isVisible()
    idx_item = win.ui.sampleCombo.model().index(1, 0)
    rect_item = popup.visualRect(idx_item)
    QTest.mouseClick(popup.viewport(), Qt.MouseButton.LeftButton, pos=rect_item.center())
    qapp.processEvents()
    assert not popup.isVisible()
    assert win.ui.sampleCombo.currentIndex() == 1
    assert win.ui.inputEdit.text() == "1"

    # Клик по presetCombo меняет алгоритм на второй (Унарное сложение)
    QTest.mouseClick(win.ui.presetCombo, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    p_popup = win.ui.presetCombo._overlay_manager._popup
    assert p_popup is not None and p_popup.isVisible()
    p_rect = p_popup.visualRect(win.ui.presetCombo.model().index(1, 0))
    QTest.mouseClick(p_popup.viewport(), Qt.MouseButton.LeftButton, pos=p_rect.center())
    qapp.processEvents()
    assert win.sim_ctrl.current_preset_key == "unary_addition"

    # Проверка внутриоконного выпадающего меню верхнего QMenuBar и клика по пункту
    first_menu_action = win.menuBar().actions()[0]
    win.menuBar()._overlay_manager.show_menu_for_action(first_menu_action)
    assert win.menuBar()._overlay_manager._frame.isVisible()
    win.menuBar()._overlay_manager.hide_menu()
    assert not win.ui.viewLeftBtn.icon().isNull()
    assert not win.ui.viewRightBtn.icon().isNull()
    assert win.ui.brandMark.text() == "МТ"

    seen_info = []
    monkeypatch.setattr(QMessageBox, "information", lambda parent, title, text: seen_info.append((title, text)))
    win.ui.algoInfoBtn.click()
    assert len(seen_info) == 1
    assert "Унарное сложение" in seen_info[0][0]

    # Проверка загрузки внешнего JSON-файла со скобками прямо в GUI
    from pathlib import Path

    parenh_json = Path(__file__).resolve().parents[1] / "examples" / "balanced_parentheses.json"
    win.sim_ctrl.load_program_file(parenh_json)
    assert win.ui.inputEdit.text() == "(())()"
    win.sim_ctrl.run_to_end()
    assert win.sim_ctrl.machine.tape.content() == "Y"

    # Проверка ошибки валидации алфавита (восстанавливаем пресет с Σ={'1', '*'})
    win.ui.presetCombo.setCurrentIndex(4)
    win.ui.inputEdit.setText("abc")
    win.sim_ctrl.apply_input_and_reset()
    assert "не входит в входной алфавит" in win.ui.simFeedbackLabel.text()

    win.close()


def test_wayland_scaled_popup_fallback():
    from turing_sim.main import _configure_qt_platform

    env = {
        "WAYLAND_DISPLAY": "wayland-1",
        "DISPLAY": ":0",
        "QT_QPA_PLATFORM": "wayland;xcb",
        "QT_SCALE_FACTOR": "1.5",
    }
    _configure_qt_platform(env)
    assert env["QT_QPA_PLATFORM"] == "xcb"

    offscreen_env = {
        "WAYLAND_DISPLAY": "wayland-1",
        "DISPLAY": ":0",
        "QT_QPA_PLATFORM": "offscreen",
        "QT_SCALE_FACTOR": "1.5",
    }
    _configure_qt_platform(offscreen_env)
    assert offscreen_env["QT_QPA_PLATFORM"] == "offscreen"
