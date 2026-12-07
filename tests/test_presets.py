"""Тесты пяти классических алгоритмов Машины Тьюринга и оценки сложности."""

from pathlib import Path

import pytest

from turing_sim.core import (
    TuringMachine,
    TuringProgram,
    ValidationError,
    get_presets,
    measure_all_presets_parallel,
    measure_complexity_curve,
)


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("", "1"),
        ("1", "11"),
        ("111", "1111"),
        ("11111", "111111"),
    ],
)
def test_unary_increment(inp, expected):
    prog = get_presets()["unary_increment"].program
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected
    assert res.steps == len(inp) + 1


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("111+11", "11111"),
        ("1+1111", "11111"),
        ("+11", "11"),
        ("111+", "111"),
        ("+", ""),
    ],
)
def test_unary_addition(inp, expected):
    prog = get_presets()["unary_addition"].program
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("1011001", "0100110"),
        ("0000", "1111"),
        ("1111", "0000"),
        ("", ""),
    ],
)
def test_bitwise_inversion(inp, expected):
    prog = get_presets()["bitwise_inversion"].program
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected
    assert res.steps == len(inp) + 1


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("", "Y"),
        ("0", "Y"),
        ("1", "Y"),
        ("10101", "Y"),
        ("110011", "Y"),
        ("1011", "N"),
        ("1100", "N"),
        ("01", "N"),
    ],
)
def test_binary_palindrome(inp, expected):
    prog = get_presets()["binary_palindrome"].program
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("111*11", "111*11=111111"),
        ("11*111", "11*111=111111"),
        ("1*1", "1*1=1"),
        ("*11", "*11="),
        ("111*", "111*="),
    ],
)
def test_unary_multiplication(inp, expected):
    prog = get_presets()["unary_multiplication"].program
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected


def test_input_alphabet_validation_and_parallel_complexity():
    prog = get_presets()["bitwise_inversion"].program
    with pytest.raises(ValidationError):
        TuringMachine(prog, "102")

    curve = measure_complexity_curve("binary_palindrome", sizes=(2, 4, 6, 8))
    assert len(curve) == 4
    steps = [pt[1] for pt in curve]
    assert steps == sorted(steps)

    curves = measure_all_presets_parallel(sizes=(1, 2, 4), workers=2)
    assert set(curves.keys()) == set(get_presets().keys())
    assert len(curves["unary_multiplication"]) == 3


@pytest.mark.parametrize(
    "inp,expected",
    [
        ("", "Y"),
        ("()", "Y"),
        ("(())()", "Y"),
        ("((()())())", "Y"),
        ("(", "N"),
        (")", "N"),
        (")(", "N"),
        ("(()", "N"),
        ("())", "N"),
        ("(()))(", "N"),
    ],
)
def test_external_balanced_parentheses_json(inp, expected):
    json_path = Path(__file__).resolve().parents[1] / "examples" / "balanced_parentheses.json"
    prog = TuringProgram.load_json(json_path)
    res = TuringMachine(prog, inp).run()
    assert res.final_output == expected
