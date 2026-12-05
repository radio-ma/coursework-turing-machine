"""Тесты правил переходов, движка TuringMachine, генератора, ООП и отката шагов."""

import pytest

from turing_sim.core import (
    AbstractAutomaton,
    Direction,
    DuplicateRuleError,
    InvalidDirectionError,
    InvalidStateError,
    MissingTransitionError,
    ProgramFormatError,
    StepLimitExceededError,
    TransitionRule,
    TuringMachine,
    TuringProgram,
)


def _simple_prog() -> TuringProgram:
    return TuringProgram(
        name="Тестовая программа",
        description="Стирает одну единицу",
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=(TransitionRule("q0", "1", "_", Direction.RIGHT, "qf"),),
        default_input="1",
    )


def test_oop_inheritance_and_trace_generator():
    tm = TuringMachine(_simple_prog(), "1")
    assert isinstance(tm, AbstractAutomaton)
    gen = tm.trace_generator()
    steps = list(gen)
    assert len(steps) == 1
    assert tm.is_halted is True
    assert "TuringMachine" in str(tm)

    tm2 = TuringMachine(_simple_prog(), "1")
    tm2.run()
    assert tm == tm2


def test_step_forward_and_step_backward():
    tm = TuringMachine(_simple_prog(), "1")
    assert tm.is_halted is False

    step = tm.step()
    assert step is not None
    assert step.step_number == 1
    assert tm.is_halted is True
    assert tm.tape.content() == ""

    assert tm.step_back() is True
    assert tm.step_count == 0
    assert tm.state == "q0"
    assert tm.tape.content() == "1"
    assert tm.is_halted is False
    assert tm.step_back() is False


def test_missing_transition_raises():
    tm = TuringMachine(_simple_prog(), "0")
    with pytest.raises(MissingTransitionError):
        tm.step()


def test_infinite_loop_hits_step_limit():
    loop_prog = TuringProgram(
        name="Цикл",
        description="Бесконечный сдвиг вправо",
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=(TransitionRule("q0", "_", "_", Direction.RIGHT, "q0"),),
    )
    tm = TuringMachine(loop_prog, "", max_steps=15)
    with pytest.raises(StepLimitExceededError):
        tm.run()


def test_rule_and_program_validation():
    with pytest.raises(InvalidDirectionError):
        Direction.parse("UP")
    with pytest.raises(InvalidStateError):
        TransitionRule("q 0", "1", "1", Direction.STAY, "qf")
    with pytest.raises(DuplicateRuleError):
        TuringProgram(
            name="Дубликат",
            description="",
            blank="_",
            initial_state="q0",
            accept_states=frozenset({"qf"}),
            rules=(
                TransitionRule("q0", "1", "0", Direction.RIGHT, "q0"),
                TransitionRule("q0", "1", "1", Direction.LEFT, "qf"),
            ),
        )


def test_json_roundtrip_and_invalid_json(tmp_path):
    prog = _simple_prog()
    assert len(prog) == 1
    out_file = tmp_path / "prog.json"
    prog.save_json(out_file)
    loaded = TuringProgram.load_json(out_file)
    assert loaded.name == prog.name
    assert len(loaded.rules) == 1

    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{not_json", encoding="utf-8")
    with pytest.raises(ProgramFormatError):
        TuringProgram.load_json(bad_file)
