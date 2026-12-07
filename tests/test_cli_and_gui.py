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

    # Сохраняем метку в БД через GUI и проверяем «Последнее удаление»
    win.ui.bookmarkLabelEdit.setText("GUI тест 111->1111")
    win.db_ctrl.save_current_bookmark()
    assert win.ui.bookmarksTable.rowCount() == 6

    # Переключаемся на палиндром и проверяем загрузку сохранённой метки назад
    win.ui.presetCombo.setCurrentIndex(3)
    win.ui.inputEdit.setText("1011")
    win.sim_ctrl.apply_input_and_reset()
    win.sim_ctrl.run_to_end()
    assert win.sim_ctrl.machine.tape.content() == "N"

    win.ui.bookmarksTable.selectRow(0)
    win.db_ctrl.load_selected_bookmark()
    assert win.sim_ctrl.machine.initial_input == "111"

    win.db_ctrl.delete_last_bookmark()
    assert win.ui.bookmarksTable.rowCount() == 5

    # Проверка кнопки справки алгоритма и внутриоконного выпадающего списка QComboBox
    win.show()
    win.ui.sampleCombo._overlay_manager.show_overlay()
    assert win.ui.sampleCombo._overlay_manager._popup.isVisible()
    win.ui.sampleCombo._overlay_manager.hide_overlay()

    # Проверка внутриоконного выпадающего меню верхнего QMenuBar и иконок ленты
    first_menu_action = win.menuBar().actions()[0]
    win.menuBar()._overlay_manager.show_menu_for_action(first_menu_action)
    assert win.menuBar()._overlay_manager._frame.isVisible()
    win.menuBar()._overlay_manager.hide_menu()
    assert not win.ui.viewLeftBtn.icon().isNull()
    assert not win.ui.viewRightBtn.icon().isNull()
    assert win.ui.brandMark.text() == "МТ"

    from PySide6.QtWidgets import QMessageBox

    seen_info = []
    monkeypatch.setattr(QMessageBox, "information", lambda parent, title, text: seen_info.append((title, text)))
    win.ui.algoInfoBtn.click()
    assert len(seen_info) == 1
    assert "Унарный инкремент" in seen_info[0][0]

    # Проверка ошибки валидации алфавита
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
