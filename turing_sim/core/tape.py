"""Модель бесконечной в обе стороны ленты Машины Тьюринга."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from turing_sim.core.exceptions import InvalidSymbolError

DEFAULT_BLANK = "_"


def validate_symbol(symbol: str, label: str = "символ") -> str:
    """Проверить, что символ задан строкой длиной ровно 1."""
    if not isinstance(symbol, str) or len(symbol) != 1:
        raise InvalidSymbolError(
            f"Некорректный {label} «{symbol}»: ожидается строка длиной ровно 1 символ."
        )
    return symbol


class Tape:
    """Разреженная двусторонняя бесконечная лента на базе словаря индексов."""

    def __init__(
        self,
        initial_content: str | Iterable[str] = "",
        blank: str = DEFAULT_BLANK,
        head_pos: int = 0,
    ) -> None:
        self.blank: str = validate_symbol(blank, "пустой символ (blank)")
        self._cells: dict[int, str] = {}
        self._head_pos: int = int(head_pos)
        self.load(initial_content, head_pos=head_pos)

    @property
    def head_pos(self) -> int:
        """Текущая целочисленная координата головки на ленте."""
        return self._head_pos

    @head_pos.setter
    def head_pos(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Позиция головки должна быть целым числом.")
        self._head_pos = value

    def load(self, content: str | Iterable[str], head_pos: int = 0) -> None:
        """Загрузить входное слово на ленту начиная с позиции 0."""
        self._cells.clear()
        for idx, ch in enumerate(content):
            sym = validate_symbol(ch, f"символ входной ленты на позиции {idx}")
            if sym != self.blank:
                self._cells[idx] = sym
        self._head_pos = int(head_pos)

    def read(self, position: int | None = None) -> str:
        """Прочитать символ из указанной ячейки (по умолчанию — под головкой)."""
        pos = self._head_pos if position is None else position
        return self._cells.get(pos, self.blank)

    def write(self, symbol: str, position: int | None = None) -> None:
        """Записать символ в ячейку (пустые символы не занимают память)."""
        sym = validate_symbol(symbol, "записываемый символ")
        pos = self._head_pos if position is None else position
        if sym == self.blank:
            self._cells.pop(pos, None)
        else:
            self._cells[pos] = sym

    def move(self, delta: int) -> int:
        """Сдвинуть головку на delta (-1, 0, +1) и вернуть новую позицию."""
        self._head_pos += delta
        return self._head_pos

    def bounds(self, padding: int = 0) -> tuple[int, int]:
        """Определить минимальный и максимальный отображаемые индексы ячеек."""
        if not self._cells:
            return self._head_pos - padding, self._head_pos + padding
        min_idx = min(min(self._cells.keys()), self._head_pos) - padding
        max_idx = max(max(self._cells.keys()), self._head_pos) + padding
        return min_idx, max_idx

    def active_cells_count(self) -> int:
        """Количество непустых ячеек на ленте."""
        return len(self._cells)

    def window(self, start: int, end: int) -> list[tuple[int, str]]:
        """Получить срез ячеек [start; end] в виде списка пар (индекс, символ)."""
        return [(idx, self.read(idx)) for idx in range(start, end + 1)]

    def content(self) -> str:
        """Вернуть значащее содержимое ленты от первой до последней непустой ячейки."""
        if not self._cells:
            return ""
        left = min(self._cells.keys())
        right = max(self._cells.keys())
        return "".join(self.read(idx) for idx in range(left, right + 1))

    def snapshot(self) -> dict[int, str]:
        """Сделать копию непустых ячеек ленты (для истории шагов/отката)."""
        return dict(self._cells)

    def restore(self, snapshot: dict[int, str], head_pos: int) -> None:
        """Восстановить состояние ленты и позицию головки из снимка."""
        self._cells = dict(snapshot)
        self._head_pos = head_pos

    def __len__(self) -> int:
        return len(self._cells)

    def __getitem__(self, position: int) -> str:
        return self.read(position)

    def __iter__(self) -> Iterator[str]:
        return iter(self.content())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Tape):
            return NotImplemented
        return (
            self.blank == other.blank
            and self._head_pos == other._head_pos
            and self._cells == other._cells
        )

    def __repr__(self) -> str:
        return f"Tape(content={self.content()!r}, blank={self.blank!r}, head_pos={self._head_pos})"

    def __str__(self) -> str:
        text = self.content()
        return text if text else self.blank
