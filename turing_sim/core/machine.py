"""Исполнительный движок Машины Тьюринга с трассировкой, генератором и откатом шагов."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum

from turing_sim.core.base import AbstractAutomaton
from turing_sim.core.exceptions import MissingTransitionError, StepLimitExceededError
from turing_sim.core.rules import Direction, TransitionRule, TuringProgram
from turing_sim.core.tape import Tape


class MachineStatus(str, Enum):
    """Текущий статус выполнения Машины Тьюринга."""

    READY = "ready"
    RUNNING = "running"
    HALTED = "halted"
    ERROR = "error"

    @property
    def label_ru(self) -> str:
        return {
            MachineStatus.READY: "Готова к запуску",
            MachineStatus.RUNNING: "Выполняется",
            MachineStatus.HALTED: "Остановлена (успешно)",
            MachineStatus.ERROR: "Ошибка выполнения",
        }[self]


@dataclass(frozen=True)
class ExecutionStep:
    """Одна запись трассировки работы Машины Тьюринга."""

    step_number: int
    state_before: str
    read_symbol: str
    write_symbol: str
    direction: Direction
    state_after: str
    head_before: int
    head_after: int
    tape_preview: str

    def format_transition(self) -> str:
        return (
            f"δ({self.state_before}, {self.read_symbol}) → "
            f"({self.state_after}, {self.write_symbol}, {self.direction.value})"
        )


@dataclass(frozen=True)
class _HistorySnapshot:
    state: str
    head_pos: int
    step_count: int
    status: MachineStatus
    cells: dict[int, str]
    last_rule: TransitionRule | None


@dataclass(frozen=True)
class RunResult:
    """Итоговый отчёт о полном выполнении программы Машины Тьюринга."""

    program_name: str
    initial_input: str
    final_output: str
    steps: int
    final_state: str
    halted: bool
    max_head_span: int
    trace: tuple[ExecutionStep, ...]


class TuringMachine(AbstractAutomaton):
    """Детерминированная одноленточная Машина Тьюринга с пошаговой трассировкой."""

    def __init__(
        self,
        program: TuringProgram,
        initial_input: str | None = None,
        max_steps: int = 100_000,
    ) -> None:
        self.program: TuringProgram = program
        self.max_steps: int = max_steps
        self.tape: Tape = Tape(blank=program.blank)
        self._state: str = program.initial_state
        self._step_count: int = 0
        self.status: MachineStatus = MachineStatus.READY
        self.last_rule: TransitionRule | None = None
        self.trace: list[ExecutionStep] = []
        self._history: list[_HistorySnapshot] = []
        self._min_head: int = 0
        self._max_head: int = 0
        self._initial_input: str = ""

        input_text = program.default_input if initial_input is None else initial_input
        self.reset(input_text)

    @property
    def state(self) -> str:
        return self._state

    @property
    def step_count(self) -> int:
        return self._step_count

    @property
    def initial_input(self) -> str:
        return self._initial_input

    @property
    def is_halted(self) -> bool:
        return self._state in self.program.accept_states

    @property
    def head_span(self) -> int:
        """Ширина области ленты, посещённой головкой за время работы."""
        return (self._max_head - self._min_head) + 1

    def current_configuration(self) -> str:
        """Строковое представление мгновенной конфигурации (u q v)."""
        text = self.tape.content() or self.program.blank
        return f"({self._state}, pos={self.tape.head_pos}, tape={text})"

    def reset(self, initial_input: str | None = None) -> None:
        """Сбросить машину в начальную конфигурацию с заданным входным словом."""
        text = self._initial_input if initial_input is None else initial_input
        self.program.validate_input(text)
        self._initial_input = text
        self.tape = Tape(text, blank=self.program.blank, head_pos=0)
        self._state = self.program.initial_state
        self._step_count = 0
        self.last_rule = None
        self.trace.clear()
        self._history.clear()
        self._min_head = 0
        self._max_head = max(0, len(text) - 1)
        self.status = (
            MachineStatus.HALTED if self.is_halted else MachineStatus.READY
        )

    def step(self) -> ExecutionStep | None:
        """Выполнить ровно один такт работы Машины Тьюринга."""
        if self.is_halted:
            self.status = MachineStatus.HALTED
            return None

        if self._step_count >= self.max_steps:
            self.status = MachineStatus.ERROR
            raise StepLimitExceededError(
                f"Превышен лимит в {self.max_steps} шагов — возможно зацикливание программы."
            )

        current_symbol = self.tape.read()
        rule = self.program.lookup(self._state, current_symbol)
        if rule is None:
            self.status = MachineStatus.ERROR
            raise MissingTransitionError(
                f"Не найдено правило перехода для состояния «{self._state}» "
                f"и символа «{current_symbol}» (позиция головки {self.tape.head_pos})."
            )

        self._history.append(
            _HistorySnapshot(
                state=self._state,
                head_pos=self.tape.head_pos,
                step_count=self._step_count,
                status=self.status,
                cells=self.tape.snapshot(),
                last_rule=self.last_rule,
            )
        )

        state_before = self._state
        head_before = self.tape.head_pos

        self.tape.write(rule.write_symbol)
        head_after = self.tape.move(rule.direction.delta)
        self._state = rule.next_state
        self._step_count += 1
        self.last_rule = rule

        self._min_head = min(self._min_head, head_after)
        self._max_head = max(self._max_head, head_after)
        self.status = (
            MachineStatus.HALTED if self.is_halted else MachineStatus.RUNNING
        )

        entry = ExecutionStep(
            step_number=self._step_count,
            state_before=state_before,
            read_symbol=current_symbol,
            write_symbol=rule.write_symbol,
            direction=rule.direction,
            state_after=self._state,
            head_before=head_before,
            head_after=head_after,
            tape_preview=self.tape.content() or self.program.blank,
        )
        self.trace.append(entry)
        return entry

    def trace_generator(self) -> Iterator[ExecutionStep]:
        """Ленивый генератор тактов работы Машины Тьюринга (оператор yield)."""
        while not self.is_halted:
            step_entry = self.step()
            if step_entry is None:
                break
            yield step_entry

    def step_back(self) -> bool:
        """Откатить один выполненный шаг назад."""
        if not self._history:
            return False
        snap = self._history.pop()
        self.tape.restore(snap.cells, snap.head_pos)
        self._state = snap.state
        self._step_count = snap.step_count
        self.status = snap.status
        self.last_rule = snap.last_rule
        if self.trace:
            self.trace.pop()
        return True

    def run(self, max_steps: int | None = None) -> RunResult:
        """Выполнить программу целиком до состояния останова с помощью генератора."""
        if max_steps is not None:
            self.max_steps = max_steps
        for _ in self.trace_generator():
            pass
        return RunResult(
            program_name=self.program.name,
            initial_input=self._initial_input,
            final_output=self.tape.content(),
            steps=self._step_count,
            final_state=self._state,
            halted=True,
            max_head_span=self.head_span,
            trace=tuple(self.trace),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TuringMachine):
            return NotImplemented
        return (
            self._state == other._state
            and self._step_count == other._step_count
            and self.tape == other.tape
        )

    def __str__(self) -> str:
        return f"TuringMachine({self.program.name}): {self.current_configuration()}"
