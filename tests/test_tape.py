"""Тесты бесконечной двусторонней ленты Машины Тьюринга."""

import pytest

from turing_sim.core import InvalidSymbolError, Tape


def test_tape_load_read_write_and_negative_indices():
    tape = Tape("101", blank="_")
    assert tape.head_pos == 0
    assert tape.read(0) == "1"
    assert tape.read(1) == "0"
    assert tape.read(2) == "1"
    assert tape.read(-5) == "_"
    assert tape.read(10) == "_"

    tape.move(-2)
    tape.write("X")
    assert tape.head_pos == -2
    assert tape.read() == "X"
    assert tape.content() == "X_101"

    # Запись пустого символа удаляет ячейку из разреженного словаря
    tape.write("_")
    assert tape.content() == "101"
    assert tape.active_cells_count() == 3


def test_tape_snapshot_and_restore():
    tape = Tape("111")
    snap = tape.snapshot()
    tape.move(1)
    tape.write("0")
    assert tape.content() == "101"

    tape.restore(snap, 0)
    assert tape.head_pos == 0
    assert tape.content() == "111"


def test_tape_rejects_invalid_symbol_length():
    with pytest.raises(InvalidSymbolError):
        Tape("1", blank="__")

    tape = Tape("1")
    with pytest.raises(InvalidSymbolError):
        tape.write("12")
