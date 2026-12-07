"""Контроллер вкладки «Трассировка и сложность» (Qt Designer UI)."""

from __future__ import annotations

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView, QTableWidgetItem

from turing_sim.core import (
    ExecutionStep,
    get_presets,
    measure_all_presets_parallel,
    measure_complexity_curve,
)
from turing_sim.gui.combo_overlay import enable_inwindow_combo
from turing_sim.gui.ui_mainwindow import Ui_MainWindow


class TraceController:
    """Обновление журнала конфигураций и построение графиков сложности T(n)."""

    def __init__(self, ui: Ui_MainWindow) -> None:
        self._ui = ui
        self._presets = get_presets()

        th = self._ui.traceTable.horizontalHeader()
        th.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        th.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        th.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        th.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        th.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        enable_inwindow_combo(self._ui.complexityAlgoCombo)
        self._ui.complexityAlgoCombo.addItem("Все алгоритмы (параллельный расчёт)", "all")
        for key, item in self._presets.items():
            self._ui.complexityAlgoCombo.addItem(item.title, key)

        self.figure = Figure(figsize=(8.6, 2.8), dpi=100, facecolor="#ffffff")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(230)
        self._ui.chartHostLayout.addWidget(self.canvas)

        self._ui.complexityAlgoCombo.currentIndexChanged.connect(self.plot_complexity)
        self._ui.replotBtn.clicked.connect(self.plot_complexity)
        self.plot_complexity()

    def update_trace(self, trace: list[ExecutionStep]) -> None:
        """Обновить таблицу трассировки из истории шагов МТ."""
        self._ui.traceCountLabel.setText(f"Выполнено шагов: {len(trace)}")
        view_slice = trace[-500:]
        table = self._ui.traceTable
        table.setRowCount(len(view_slice))
        for idx, step in enumerate(view_slice):
            cells = [
                str(step.step_number),
                step.format_transition(),
                f"{step.head_before} → {step.head_after}",
                step.direction.label_ru,
                step.tape_preview,
            ]
            for col, val in enumerate(cells):
                item = QTableWidgetItem(val)
                if col in (0, 2, 3):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
                    )
                table.setItem(idx, col, item)
            table.setRowHeight(idx, 27)
        if view_slice:
            table.scrollToBottom()

    def plot_complexity(self) -> None:
        """Построить график зависимости числа тактов T(n) от длины входного слова n."""
        selected = str(self._ui.complexityAlgoCombo.currentData() or "all")
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#ffffff")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#d2dae6")
        ax.spines["bottom"].set_color("#d2dae6")
        ax.tick_params(colors="#64748b", labelsize=9)
        ax.grid(True, linestyle="--", alpha=0.45, color="#cbd5e1")
        ax.set_axisbelow(True)

        palette = ("#4a6fa5", "#3e8e68", "#8b6fb0", "#c27a3e", "#c25555")
        sizes = (1, 2, 4, 6, 8, 10, 12)

        if selected == "all":
            curves = measure_all_presets_parallel(sizes=sizes)
            items = list(curves.items())
        else:
            items = [(selected, measure_complexity_curve(selected, sizes=sizes))]

        for idx, (key, curve) in enumerate(items):
            xs = [pt[0] for pt in curve]
            ys = [pt[1] for pt in curve]
            ax.plot(
                xs,
                ys,
                marker="o",
                linewidth=2.0,
                markersize=5,
                color=palette[idx % len(palette)],
                label=self._presets[key].title,
            )

        ax.set_title(
            "Зависимость числа тактов МТ от длины входного слова n",
            fontsize=10.5,
            fontweight="bold",
            color="#1f2937",
            pad=8,
        )
        ax.set_xlabel("Размер входа n (символов)", fontsize=9, color="#64748b")
        ax.set_ylabel("Число шагов T(n)", fontsize=9, color="#64748b")
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
        self.figure.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.19)
        self.canvas.draw()
