"""Абстрактный базовый класс вычислительного автомата (ООП, ЛР № 2)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class AbstractAutomaton(ABC):
    """Абстрактная модель дискретного исполнителя с состояниями и лентой."""

    @property
    @abstractmethod
    def state(self) -> str:
        """Текущее внутреннее состояние автомата."""

    @property
    @abstractmethod
    def step_count(self) -> int:
        """Количество выполненных тактов работы."""

    @property
    @abstractmethod
    def is_halted(self) -> bool:
        """Признак достижения заключительного состояния."""

    @abstractmethod
    def reset(self, initial_input: str | None = None) -> None:
        """Сбросить автомат в начальную конфигурацию."""

    @abstractmethod
    def step(self) -> Any:
        """Выполнить ровно один элементарный шаг."""

    @abstractmethod
    def run(self, max_steps: int | None = None) -> Any:
        """Выполнить вычисление до останова."""

    @abstractmethod
    def current_configuration(self) -> str:
        """Вернуть строковое представление текущей конфигурации."""

    def __len__(self) -> int:
        return self.step_count

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(state={self.state!r}, "
            f"steps={self.step_count}, halted={self.is_halted})"
        )
