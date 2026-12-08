"""Контроллер вкладки «Симулятор и правила» (привязка к Qt Designer UI)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHeaderView,
    QMessageBox,
    QTableWidgetItem,
    QWidget,
)

from turing_sim.core import (
    Direction,
    MachineStatus,
    PresetAlgorithm,
    TransitionRule,
    TuringError,
    TuringMachine,
    TuringProgram,
    get_presets,
)
from turing_sim.database import SavedBookmark
from turing_sim.gui.combo_overlay import enable_inwindow_combo
from turing_sim.gui.tape_widget import TapeWidget
from turing_sim.gui.ui_mainwindow import Ui_MainWindow


class SimulatorController:
    """Управляет симуляцией МТ, анимацией ленты и редактором переходов."""

    def __init__(
        self,
        parent: QWidget,
        ui: Ui_MainWindow,
        on_trace_updated: Callable[[], None],
        on_status: Callable[[str], None],
        on_quick_save_bookmark: Callable[[], None],
        on_log_event: Callable[[str, str], None],
    ) -> None:
        self._parent = parent
        self._ui = ui
        self._on_trace_updated = on_trace_updated
        self._on_status = on_status
        self._on_quick_save = on_quick_save_bookmark
        self._on_log_event = on_log_event

        self._presets: dict[str, PresetAlgorithm] = get_presets()
        self.current_preset_key: str = next(iter(self._presets))
        self._current_program: TuringProgram = self._presets[self.current_preset_key].program
        self.machine: TuringMachine = TuringMachine(self._current_program)
        self._suppress_preset_signal = False
        self._halt_logged = False
        self._last_error: str = ""

        self.tape_widget = TapeWidget()
        self._ui.tapeHostLayout.addWidget(self.tape_widget)

        self._timer = QTimer(parent)
        self._timer.timeout.connect(self._on_timer_tick)

        self._configure_tables_and_combos()
        self._connect_signals()
        self._load_preset_by_key(self.current_preset_key)

    def _configure_tables_and_combos(self) -> None:
        gui_dir = Path(__file__).resolve().parent
        self._ui.viewLeftBtn.setIcon(QIcon(str(gui_dir / "arrow_left.svg")))
        self._ui.viewLeftBtn.setIconSize(QSize(16, 16))
        self._ui.viewRightBtn.setIcon(QIcon(str(gui_dir / "arrow_right.svg")))
        self._ui.viewRightBtn.setIconSize(QSize(16, 16))

        self._ui.sampleCombo.setMinimumWidth(148)
        enable_inwindow_combo(self._ui.presetCombo)
        enable_inwindow_combo(self._ui.sampleCombo)
        for key, item in self._presets.items():
            self._ui.presetCombo.addItem(item.title, key)

        header = self._ui.rulesTable.horizontalHeader()
        for col in range(5):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)

    def _connect_signals(self) -> None:
        ui = self._ui
        ui.presetCombo.currentIndexChanged.connect(self._on_preset_changed)
        ui.algoInfoBtn.clicked.connect(self.show_algorithm_info)
        ui.inputEdit.returnPressed.connect(self.apply_input_and_reset)
        ui.sampleCombo.activated.connect(self._on_sample_chosen)
        ui.loadBtn.clicked.connect(self.apply_input_and_reset)

        ui.viewLeftBtn.clicked.connect(lambda: self.tape_widget.shift_view(-3))
        ui.viewCenterBtn.clicked.connect(self.tape_widget.center_on_head)
        ui.viewRightBtn.clicked.connect(lambda: self.tape_widget.shift_view(3))

        ui.backBtn.clicked.connect(self.step_backward)
        ui.stepBtn.clicked.connect(self.step_forward)
        ui.playBtn.clicked.connect(self.toggle_autoplay)
        ui.runAllBtn.clicked.connect(self.run_to_end)
        ui.resetBtn.clicked.connect(self.reset_machine)
        ui.quickSaveBookmarkBtn.clicked.connect(self._on_quick_save)

        ui.speedSlider.valueChanged.connect(self._on_speed_changed)
        ui.addRuleBtn.clicked.connect(self._add_rule_row)
        ui.delRuleBtn.clicked.connect(self._remove_selected_rules)
        ui.applyRulesBtn.clicked.connect(self.apply_rules_from_table)

    def _set_feedback(self, message: str, kind: str = "normal") -> None:
        lbl = self._ui.simFeedbackLabel
        lbl.setText(message)
        lbl.setProperty("feedback", kind if kind in ("error", "success") else "normal")
        lbl.style().unpolish(lbl)
        lbl.style().polish(lbl)

    def _populate_rules_table(self, program: TuringProgram) -> None:
        table = self._ui.rulesTable
        for row_idx in range(table.rowCount()):
            widget = table.cellWidget(row_idx, 4)
            if widget is not None:
                table.removeCellWidget(row_idx, 4)
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()
        table.setRowCount(0)
        table.setRowCount(len(program.rules))
        for row_idx, rule in enumerate(program.rules):
            self._set_rule_row(row_idx, rule)
            table.setRowHeight(row_idx, 30)

    def _set_rule_row(self, row: int, rule: TransitionRule) -> None:
        table = self._ui.rulesTable
        for col, text in enumerate(
            (rule.state, rule.read_symbol, rule.next_state, rule.write_symbol)
        ):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, col, item)

        dir_combo = QComboBox()
        enable_inwindow_combo(dir_combo)
        for d in (Direction.RIGHT, Direction.LEFT, Direction.STAY):
            dir_combo.addItem(f"{d.value} ({d.label_ru})", d.value)
        idx = dir_combo.findData(rule.direction.value)
        if idx >= 0:
            dir_combo.setCurrentIndex(idx)
        table.setCellWidget(row, 4, dir_combo)

        comment_item = QTableWidgetItem(rule.comment)
        table.setItem(row, 5, comment_item)

    def show_algorithm_info(self) -> None:
        """Показать всплывающее окно с пояснением и сложностью выбранного алгоритма."""
        preset = self._presets.get(self.current_preset_key)
        if preset is not None:
            alpha = ", ".join(preset.program.input_alphabet) or "любые"
            body = (
                f"<b>{preset.title}</b><br><br>"
                f"{preset.program.description}<br><br>"
                f"<b>Кратко:</b> {preset.short_description}<br>"
                f"<b>Оценка сложности:</b> {preset.expected_complexity}<br>"
                f"<b>Входной алфавит Σ:</b> {{{alpha}}}<br>"
                f"<b>Количество правил δ:</b> {len(preset.program)}"
            )
            title = f"Справка: {preset.title}"
        else:
            prog = self._current_program
            body = (
                f"<b>{prog.name}</b><br><br>"
                f"{prog.description or 'Пользовательская таблица переходов.'}<br><br>"
                f"<b>Количество правил δ:</b> {len(prog)}"
            )
            title = f"Справка: {prog.name}"
        QMessageBox.information(self._parent, title, body)

    def _load_preset_by_key(self, key: str) -> None:
        self.stop_autoplay()
        preset = self._presets[key]
        self.current_preset_key = key
        self._current_program = preset.program

        self._ui.algoInfoBtn.setToolTip(
            f"{preset.short_description}\nСложность: {preset.expected_complexity}"
        )
        self._ui.sampleCombo.clear()
        for sample in preset.sample_inputs:
            self._ui.sampleCombo.addItem(f"Пример: {sample or 'λ'}", sample)

        self._ui.inputEdit.setText(preset.program.default_input)
        self._populate_rules_table(self._current_program)
        self.machine = TuringMachine(
            self._current_program, initial_input=preset.program.default_input
        )
        self._halt_logged = False
        self._last_error = ""
        self._set_feedback("")
        self._refresh_view(animate=False)
        self._on_status(f"Загружен алгоритм: {preset.title}")

    def load_from_bookmark(self, bookmark: SavedBookmark) -> None:
        """Восстановить программу и входное слово из сохранённой метки БД."""
        self.stop_autoplay()
        program = TuringProgram.from_dict(json.loads(bookmark.program_json))
        self._current_program = program
        self.current_preset_key = bookmark.preset_key or "custom"

        combo_idx = self._ui.presetCombo.findData(bookmark.preset_key)
        self._suppress_preset_signal = True
        if combo_idx >= 0:
            self._ui.presetCombo.setCurrentIndex(combo_idx)
        if bookmark.preset_key in self._presets:
            preset = self._presets[bookmark.preset_key]
            self._ui.sampleCombo.clear()
            for sample in preset.sample_inputs:
                self._ui.sampleCombo.addItem(f"Пример: {sample or 'λ'}", sample)
        self._ui.algoInfoBtn.setToolTip(program.description or program.name)
        self._suppress_preset_signal = False

        self._ui.inputEdit.setText(bookmark.input_word)
        self._populate_rules_table(program)
        self.machine = TuringMachine(
            program,
            initial_input=bookmark.input_word,
            max_steps=max(100_000, bookmark.steps + 100),
        )
        self._last_error = ""
        if bookmark.steps > 0:
            try:
                for _ in range(bookmark.steps):
                    if self.machine.is_halted:
                        break
                    self.machine.step()
            except TuringError as exc:
                self._last_error = str(exc)

        self._halt_logged = self.machine.is_halted
        self._set_feedback(
            f"Загружена метка из БД: «{bookmark.label}» (шаг {self.machine.step_count}).",
            "success",
        )
        self._refresh_view(animate=False)
        self._on_status(f"Загружена сохранённая метка «{bookmark.label}» (шаг {self.machine.step_count})")

    def _on_preset_changed(self, index: int) -> None:
        if self._suppress_preset_signal or index < 0:
            return
        key = self._ui.presetCombo.itemData(index)
        if isinstance(key, str) and key in self._presets:
            self._load_preset_by_key(key)

    def _on_sample_chosen(self, index: int) -> None:
        if index < 0:
            return
        sample = self._ui.sampleCombo.itemData(index)
        if isinstance(sample, str):
            self._ui.inputEdit.setText(sample)
            self.apply_input_and_reset()

    def apply_input_and_reset(self) -> None:
        """Применить входное слово и сбросить машину."""
        self.stop_autoplay()
        text = self._ui.inputEdit.text().strip()
        try:
            self.machine.reset(text)
            self._halt_logged = False
            self._last_error = ""
            self._set_feedback(f"Лента инициализирована словом «{text or 'λ'}».", "success")
            self._refresh_view(animate=False)
            self._on_status("Лента обновлена")
        except TuringError as exc:
            self._set_feedback(str(exc), "error")
            self._on_status(f"Ошибка ввода: {exc}")

    def step_forward(self) -> None:
        """Выполнить один такт Машины Тьюринга с плавной анимацией головки."""
        if self.machine.is_halted:
            self.stop_autoplay()
            return
        try:
            self.machine.step()
            self._last_error = ""
            self._refresh_view(animate=True)
            if self.machine.is_halted:
                self.stop_autoplay()
                self._record_halt_log()
        except TuringError as exc:
            self.stop_autoplay()
            self._last_error = str(exc)
            self._refresh_view(animate=False)
            self._on_log_event("run_error", f"{self._current_program.name}: {exc}")

    def step_backward(self) -> None:
        """Откатить один шаг по истории трассировки."""
        self.stop_autoplay()
        if self.machine.step_back():
            self._halt_logged = False
            self._last_error = ""
            self._set_feedback("")
            self._refresh_view(animate=True)
            self._on_status("Выполнен возврат на 1 шаг назад")

    def toggle_autoplay(self) -> None:
        if self._timer.isActive():
            self.stop_autoplay()
            self._on_status("Автовыполнение приостановлено")
        else:
            if self.machine.is_halted or self.machine.status is MachineStatus.ERROR:
                self.reset_machine()
            self._timer.start(self._ui.speedSlider.value())
            self._ui.playBtn.setText("Пауза")
            self._on_status("Выполняется автоматическая симуляция...")

    def stop_autoplay(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
        self._ui.playBtn.setText("Автопуск")

    def _on_timer_tick(self) -> None:
        if self.machine.is_halted:
            self.stop_autoplay()
            self._record_halt_log()
            return
        try:
            self.machine.step()
            self._last_error = ""
            self._refresh_view(animate=True)
            if self.machine.is_halted:
                self.stop_autoplay()
                self._record_halt_log()
        except TuringError as exc:
            self.stop_autoplay()
            self._last_error = str(exc)
            self._refresh_view(animate=False)
            self._on_log_event("run_error", f"{self._current_program.name}: {exc}")

    def run_to_end(self) -> None:
        """Выполнить алгоритм до останова и обновить ленту/трассу."""
        self.stop_autoplay()
        try:
            result = self.machine.run()
            self._last_error = ""
            self._refresh_view(animate=False)
            self._record_halt_log()
            self._set_feedback(
                f"Останов за {result.steps} такт(ов). Результат: «{result.final_output or 'λ'}».",
                "success",
            )
            self._on_status(f"Завершено успешно: {result.final_output or 'λ'}")
        except TuringError as exc:
            self._last_error = str(exc)
            self._refresh_view(animate=False)
            self._on_status("Ошибка выполнения")
            self._on_log_event("run_error", f"{self._current_program.name}: {exc}")

    def _record_halt_log(self) -> None:
        if self._halt_logged:
            return
        self._halt_logged = True
        status_ru = "останов" if self.machine.status is MachineStatus.HALTED else "ошибка"
        self._on_log_event(
            "run_completed",
            f"{self._current_program.name}: вход «{self.machine.initial_input}» → "
            f"«{self.machine.tape.content()}» ({self.machine.step_count} шаг., {status_ru})",
        )

    def reset_machine(self) -> None:
        self.stop_autoplay()
        try:
            self.machine.reset(self._ui.inputEdit.text().strip())
            self._halt_logged = False
            self._last_error = ""
            self._set_feedback("Машина возвращена в начальное состояние q0.")
            self._refresh_view(animate=False)
            self._on_status("Симулятор сброшен")
        except TuringError as exc:
            self._set_feedback(str(exc), "error")
            self._on_status(f"Ошибка сброса: {exc}")

    def _on_speed_changed(self, value: int) -> None:
        self._ui.speedValueLabel.setText(f"{value} мс")
        if self._timer.isActive():
            self._timer.setInterval(value)

    def _add_rule_row(self) -> None:
        table = self._ui.rulesTable
        row = table.rowCount()
        table.insertRow(row)
        default_rule = TransitionRule("q0", "1", "1", Direction.RIGHT, "q0", "новое правило")
        self._set_rule_row(row, default_rule)
        table.setRowHeight(row, 30)
        table.scrollToBottom()

    def _remove_selected_rules(self) -> None:
        table = self._ui.rulesTable
        selected_rows = sorted({idx.row() for idx in table.selectedIndexes()}, reverse=True)
        for row in selected_rows:
            table.removeRow(row)

    def apply_rules_from_table(self) -> None:
        """Собрать правила из редактируемой таблицы и обновить программу МТ."""
        self.stop_autoplay()
        table = self._ui.rulesTable
        try:
            rules: list[TransitionRule] = []
            for row in range(table.rowCount()):
                q = self._cell_text(row, 0)
                s = self._cell_text(row, 1)
                nq = self._cell_text(row, 2)
                ws = self._cell_text(row, 3)
                combo = table.cellWidget(row, 4)
                dir_code = combo.currentData() if isinstance(combo, QComboBox) else "R"
                comment = self._cell_text(row, 5)
                if not q or not s or not nq or not ws:
                    raise TuringError(f"Строка правила № {row + 1} содержит пустые обязательные поля.")
                rules.append(
                    TransitionRule(
                        state=q,
                        read_symbol=s,
                        write_symbol=ws,
                        direction=Direction.parse(str(dir_code)),
                        next_state=nq,
                        comment=comment,
                    )
                )

            program = TuringProgram(
                name=self._current_program.name,
                description=self._current_program.description,
                blank=self._current_program.blank,
                initial_state=self._current_program.initial_state,
                accept_states=self._current_program.accept_states,
                rules=tuple(rules),
                default_input=self._ui.inputEdit.text().strip(),
                input_alphabet=self._current_program.input_alphabet,
            )
            self._current_program = program
            self.machine = TuringMachine(program, initial_input=self._ui.inputEdit.text().strip())
            self._halt_logged = False
            self._last_error = ""
            self._set_feedback(f"Применено правил: {len(rules)}.", "success")
            self._refresh_view(animate=False)
            self._on_status("Таблица переходов обновлена")
        except (TuringError, ValueError) as exc:
            self._set_feedback(str(exc), "error")
            self._on_status("Ошибка в таблице переходов")

    def _cell_text(self, row: int, col: int) -> str:
        item = self._ui.rulesTable.item(row, col)
        return item.text().strip() if item is not None else ""

    def import_json(self) -> None:
        examples_dir = Path(__file__).resolve().parents[2] / "examples"
        start_dir = str(examples_dir) if examples_dir.is_dir() else ""
        path, _ = QFileDialog.getOpenFileName(
            self._parent, "Импорт программы МТ (JSON)", start_dir, "JSON files (*.json)"
        )
        if not path:
            return
        try:
            self.load_program_file(Path(path))
        except Exception as exc:
            QMessageBox.critical(self._parent, "Ошибка импорта", str(exc))

    def load_program_file(self, file_path: Path) -> None:
        """Загрузить внешнюю программу МТ из JSON-файла в симулятор."""
        self.stop_autoplay()
        program = TuringProgram.load_json(file_path)
        self._current_program = program
        self.current_preset_key = "custom"
        self._suppress_preset_signal = True
        custom_idx = self._ui.presetCombo.findData("custom")
        if custom_idx >= 0:
            self._ui.presetCombo.setItemText(custom_idx, program.name)
        else:
            self._ui.presetCombo.addItem(program.name, "custom")
            custom_idx = self._ui.presetCombo.count() - 1
        self._ui.presetCombo.setCurrentIndex(custom_idx)
        self._suppress_preset_signal = False
        self._ui.algoInfoBtn.setToolTip(program.description or program.name)

        initial_word = program.default_input
        self._ui.inputEdit.setText(initial_word)
        self._ui.sampleCombo.clear()
        self._ui.sampleCombo.addItem(f"Пример: {initial_word or 'λ'}", initial_word)

        self._populate_rules_table(program)
        self.machine = TuringMachine(program, initial_input=initial_word)
        self._halt_logged = False
        self._last_error = ""
        self._set_feedback(f"Загружена программа «{program.name}».", "success")
        self._refresh_view(animate=False)
        self._on_status(f"Импортирован файл {file_path.name}")
        self._on_log_event(
            "json_imported", f"Импорт программы «{program.name}» ({len(program)} правил)"
        )

    def export_json(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self._parent,
            "Экспорт программы МТ (JSON)",
            f"{self.current_preset_key}.json",
            "JSON files (*.json)",
        )
        if not path:
            return
        try:
            self._current_program.save_json(Path(path))
            self._on_status(f"Программа экспортирована в {Path(path).name}")
            self._on_log_event(
                "json_exported", f"Экспорт «{self._current_program.name}» → {Path(path).name}"
            )
        except Exception as exc:
            QMessageBox.critical(self._parent, "Ошибка экспорта", str(exc))

    def _highlight_active_rule(self) -> None:
        last_step = self.machine.trace[-1] if self.machine.trace else None
        active_key = (
            (last_step.state_before, last_step.read_symbol) if last_step else None
        )
        table = self._ui.rulesTable
        for row in range(table.rowCount()):
            q = self._cell_text(row, 0)
            s = self._cell_text(row, 1)
            is_match = active_key == (q, s)
            bg = QColor("#ecf2f9") if is_match else QColor("#ffffff")
            for col in range(6):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(bg)

    def _refresh_view(self, *, animate: bool) -> None:
        m = self.machine
        self.tape_widget.set_machine_state(
            m.tape, m.state, m.status, follow_head=True, animate=animate
        )

        badge_text = {
            MachineStatus.READY: f"Готов ({m.state})",
            MachineStatus.RUNNING: f"Выполнение ({m.state})",
            MachineStatus.HALTED: f"Останов ({m.state})",
            MachineStatus.ERROR: "Ошибка перехода",
        }[m.status]
        badge_prop = {
            MachineStatus.READY: "state",
            MachineStatus.RUNNING: "state",
            MachineStatus.HALTED: "halted",
            MachineStatus.ERROR: "error",
        }[m.status]

        badge = self._ui.statusBadge
        badge.setText(badge_text)
        badge.setProperty("badge", badge_prop)
        badge.style().unpolish(badge)
        badge.style().polish(badge)

        trimmed = m.tape.content() or "λ"
        self._ui.metricsLabel.setText(
            f"Шагов: {m.step_count}   |   Головка: {m.tape.head_pos}   "
            f"|   Охват ячеек: {m.head_span}   |   Лента: {trimmed}"
        )

        self._ui.backBtn.setEnabled(bool(m.trace))
        self._ui.stepBtn.setEnabled(not m.is_halted and m.status is not MachineStatus.ERROR)
        self._ui.runAllBtn.setEnabled(not m.is_halted and m.status is not MachineStatus.ERROR)
        self._highlight_active_rule()

        if m.status is MachineStatus.ERROR and self._last_error:
            self._set_feedback(self._last_error, "error")

        self._on_trace_updated()
