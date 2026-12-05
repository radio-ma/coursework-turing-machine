"""Модели направлений, правил перехода δ(q, s) и программы Машины Тьюринга."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from turing_sim.core.exceptions import (
    DuplicateRuleError,
    InvalidDirectionError,
    InvalidStateError,
    ProgramFormatError,
    ValidationError,
)
from turing_sim.core.tape import DEFAULT_BLANK, validate_symbol


class Direction(str, Enum):
    """Направление сдвига считывающей/пишущей головки."""

    LEFT = "L"
    RIGHT = "R"
    STAY = "N"

    @property
    def delta(self) -> int:
        """Числовое смещение координаты головки."""
        if self is Direction.LEFT:
            return -1
        if self is Direction.RIGHT:
            return 1
        return 0

    @property
    def label_ru(self) -> str:
        if self is Direction.LEFT:
            return "L (влево)"
        if self is Direction.RIGHT:
            return "R (вправо)"
        return "N (на месте)"

    @classmethod
    def parse(cls, raw: str | Direction) -> Direction:
        if isinstance(raw, Direction):
            return raw
        cleaned = (raw or "").strip().upper()
        aliases = {
            "L": cls.LEFT,
            "LEFT": cls.LEFT,
            "Л": cls.LEFT,
            "R": cls.RIGHT,
            "RIGHT": cls.RIGHT,
            "П": cls.RIGHT,
            "N": cls.STAY,
            "S": cls.STAY,
            "STAY": cls.STAY,
            "H": cls.STAY,
            "Н": cls.STAY,
        }
        if cleaned not in aliases:
            raise InvalidDirectionError(
                f"Недопустимое направление «{raw}». Используйте L, R или N."
            )
        return aliases[cleaned]


def validate_state(name: str, label: str = "состояние") -> str:
    """Проверить корректность имени состояния Машины Тьюринга."""
    cleaned = (name or "").strip()
    if not cleaned:
        raise InvalidStateError(f"Имя поля «{label}» не может быть пустым.")
    if any(ch.isspace() for ch in cleaned):
        raise InvalidStateError(
            f"Имя состояния «{cleaned}» не должно содержать пробелов."
        )
    return cleaned


@dataclass(frozen=True)
class TransitionRule:
    """Одно правило функции переходов δ(state, read_symbol) = (next_state, write_symbol, direction)."""

    state: str
    read_symbol: str
    write_symbol: str
    direction: Direction
    next_state: str
    comment: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "state", validate_state(self.state, "текущее состояние"))
        object.__setattr__(
            self, "read_symbol", validate_symbol(self.read_symbol, "читаемый символ")
        )
        object.__setattr__(
            self, "write_symbol", validate_symbol(self.write_symbol, "записываемый символ")
        )
        object.__setattr__(self, "direction", Direction.parse(self.direction))
        object.__setattr__(
            self, "next_state", validate_state(self.next_state, "следующее состояние")
        )
        object.__setattr__(self, "comment", (self.comment or "").strip())

    def to_dict(self) -> dict[str, str]:
        return {
            "state": self.state,
            "read": self.read_symbol,
            "write": self.write_symbol,
            "direction": self.direction.value,
            "next_state": self.next_state,
            "comment": self.comment,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TransitionRule:
        try:
            return cls(
                state=str(data["state"]),
                read_symbol=str(data["read"]),
                write_symbol=str(data["write"]),
                direction=Direction.parse(str(data["direction"])),
                next_state=str(data["next_state"]),
                comment=str(data.get("comment", "")),
            )
        except KeyError as exc:
            raise ProgramFormatError(
                f"В правиле перехода отсутствует обязательный ключ: {exc}"
            ) from exc


@dataclass
class TuringProgram:
    """Полное формальное описание программы Машины Тьюринга M = (Q, Σ, Γ, δ, q0, B, F)."""

    name: str
    description: str
    blank: str
    initial_state: str
    accept_states: frozenset[str]
    rules: tuple[TransitionRule, ...]
    default_input: str = ""
    input_alphabet: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip() or "Пользовательская программа"
        self.description = (self.description or "").strip()
        self.blank = validate_symbol(self.blank, "пустой символ")
        self.initial_state = validate_state(self.initial_state, "начальное состояние")
        self.accept_states = frozenset(
            validate_state(st, "конечное состояние") for st in self.accept_states
        )
        if not self.accept_states:
            raise ValidationError("Должно быть задано хотя бы одно конечное состояние F.")

        seen: set[tuple[str, str]] = set()
        for rule in self.rules:
            key = (rule.state, rule.read_symbol)
            if key in seen:
                raise DuplicateRuleError(
                    f"Повторяющееся правило для состояния «{rule.state}» и символа «{rule.read_symbol}»."
                )
            seen.add(key)

        self._table: dict[tuple[str, str], TransitionRule] = {
            (r.state, r.read_symbol): r for r in self.rules
        }

    def lookup(self, state: str, symbol: str) -> TransitionRule | None:
        """Найти правило δ(state, symbol)."""
        return self._table.get((state, symbol))

    @property
    def states(self) -> tuple[str, ...]:
        """Множество состояний Q программы."""
        collected = {self.initial_state} | set(self.accept_states)
        for rule in self.rules:
            collected.add(rule.state)
            collected.add(rule.next_state)
        return tuple(sorted(collected))

    @property
    def tape_alphabet(self) -> tuple[str, ...]:
        """Ленточный алфавит Γ программы."""
        symbols = {self.blank} | set(self.input_alphabet)
        for rule in self.rules:
            symbols.add(rule.read_symbol)
            symbols.add(rule.write_symbol)
        return tuple(sorted(symbols))

    def validate_input(self, text: str) -> str:
        """Проверить входную строку на допустимость символов (если алфавит Σ задан)."""
        if self.input_alphabet:
            allowed = set(self.input_alphabet) | {self.blank}
            for idx, ch in enumerate(text):
                if ch not in allowed:
                    allowed_str = ", ".join(self.input_alphabet)
                    raise ValidationError(
                        f"Символ «{ch}» на позиции {idx + 1} не входит в входной алфавит Σ ({allowed_str})."
                    )
        return text

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "blank": self.blank,
            "initial_state": self.initial_state,
            "accept_states": sorted(self.accept_states),
            "input_alphabet": list(self.input_alphabet),
            "default_input": self.default_input,
            "rules": [rule.to_dict() for rule in self.rules],
        }

    def save_json(self, path: str | Path) -> None:
        """Сохранить программу в JSON-файл."""
        Path(path).write_text(
            json.dumps(self.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TuringProgram:
        try:
            rules = tuple(TransitionRule.from_dict(r) for r in data["rules"])
            return cls(
                name=str(data.get("name", "Импортированная программа")),
                description=str(data.get("description", "")),
                blank=str(data.get("blank", DEFAULT_BLANK)),
                initial_state=str(data["initial_state"]),
                accept_states=frozenset(str(s) for s in data["accept_states"]),
                rules=rules,
                default_input=str(data.get("default_input", "")),
                input_alphabet=tuple(str(c) for c in data.get("input_alphabet", ())),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ProgramFormatError(
                f"Не удалось прочитать программу Машины Тьюринга: {exc}"
            ) from exc

    @classmethod
    def load_json(cls, path: str | Path) -> TuringProgram:
        """Загрузить программу из JSON-файла."""
        try:
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception as exc:
            raise ProgramFormatError(f"Ошибка чтения JSON-файла «{path}»: {exc}") from exc
        if not isinstance(raw, dict):
            raise ProgramFormatError("Корневой элемент JSON должен быть объектом.")
        return cls.from_dict(raw)

    def __len__(self) -> int:
        return len(self.rules)

    def __str__(self) -> str:
        return f"{self.name} (состояний: {len(self.states)}, правил: {len(self.rules)})"
