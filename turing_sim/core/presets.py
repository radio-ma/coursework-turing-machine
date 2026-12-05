"""Набор классических алгоритмов для Машины Тьюринга и измерение их сложности."""

from __future__ import annotations

from dataclasses import dataclass

from turing_sim.core.machine import TuringMachine
from turing_sim.core.rules import Direction, TransitionRule, TuringProgram


@dataclass(frozen=True)
class PresetAlgorithm:
    """Готовый алгоритм на Машине Тьюринга с описанием и набором тестов."""

    key: str
    title: str
    short_description: str
    expected_complexity: str
    program: TuringProgram
    sample_inputs: tuple[str, ...]


def build_unary_increment() -> PresetAlgorithm:
    """Алгоритм 1: Унарный инкремент (прибавление единицы к унарному числу)."""
    rules = (
        TransitionRule("q0", "1", "1", Direction.RIGHT, "q0", "Пропускаем все единицы вправо"),
        TransitionRule("q0", "_", "1", Direction.STAY, "qf", "Дописываем новую единицу и останавливаемся"),
    )
    prog = TuringProgram(
        name="Унарный инкремент (+1)",
        description=(
            "Увеличивает число в унарной системе счисления на 1 (n единичек -> n+1 единичек). "
            "Головка проходит вправо до первого пустого символа и записывает 1."
        ),
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=rules,
        default_input="111",
        input_alphabet=("1",),
    )
    return PresetAlgorithm(
        key="unary_increment",
        title="Унарный инкремент (+1)",
        short_description="n → n + 1 в унарной записи (пример: 111 → 1111).",
        expected_complexity="O(n), точное число шагов: n + 1",
        program=prog,
        sample_inputs=("111", "1", "", "11111"),
    )


def build_unary_addition() -> PresetAlgorithm:
    """Алгоритм 2: Сложение двух чисел в унарной системе счисления (a + b)."""
    rules = (
        TransitionRule("q0", "1", "1", Direction.RIGHT, "q0", "Идём вправо по первому слагаемому"),
        TransitionRule("q0", "+", "1", Direction.RIGHT, "q1", "Заменяем разделитель '+' на '1'"),
        TransitionRule("q1", "1", "1", Direction.RIGHT, "q1", "Проходим второе слагаемое до конца"),
        TransitionRule("q1", "_", "_", Direction.LEFT, "q2", "Возвращаемся на последнюю единицу"),
        TransitionRule("q2", "1", "_", Direction.STAY, "qf", "Удаляем лишнюю единицу и завершаем работу"),
    )
    prog = TuringProgram(
        name="Унарное сложение (a + b)",
        description=(
            "Складывает два унарных числа, разделённых знаком '+'. "
            "Заменяет '+' на '1', доходит до правого края и стирает одну крайнюю единицу."
        ),
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=rules,
        default_input="111+11",
        input_alphabet=("1", "+"),
    )
    return PresetAlgorithm(
        key="unary_addition",
        title="Унарное сложение (a + b)",
        short_description="a + b в унарной записи (пример: 111+11 → 11111).",
        expected_complexity="O(a + b), точное число шагов: a + b + 3",
        program=prog,
        sample_inputs=("111+11", "1+1111", "+11", "111+"),
    )


def build_bitwise_inversion() -> PresetAlgorithm:
    """Алгоритм 3: Побитовая инверсия двоичного слова (0 ↔ 1)."""
    rules = (
        TransitionRule("q0", "0", "1", Direction.RIGHT, "q0", "Заменяем 0 на 1 и сдвигаемся вправо"),
        TransitionRule("q0", "1", "0", Direction.RIGHT, "q0", "Заменяем 1 на 0 и сдвигаемся вправо"),
        TransitionRule("q0", "_", "_", Direction.STAY, "qf", "Дошли до конца слова — остановка"),
    )
    prog = TuringProgram(
        name="Побитовая инверсия (¬x)",
        description=(
            "Инвертирует каждый бит входного двоичного слова: заменяет 0 на 1 и 1 на 0 "
            "за один линейный проход слева направо."
        ),
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=rules,
        default_input="1011001",
        input_alphabet=("0", "1"),
    )
    return PresetAlgorithm(
        key="bitwise_inversion",
        title="Побитовая инверсия (¬x)",
        short_description="Замена всех 0 на 1 и 1 на 0 (пример: 1011001 → 0100110).",
        expected_complexity="O(n), точное число шагов: n + 1",
        program=prog,
        sample_inputs=("1011001", "0000", "1111", ""),
    )


def build_binary_palindrome() -> PresetAlgorithm:
    """Алгоритм 4: Распознавание двоичного палиндрома (результат Y или N)."""
    rules = (
        TransitionRule("q0", "_", "Y", Direction.STAY, "qf", "Пустое слово является палиндромом"),
        TransitionRule("q0", "0", "_", Direction.RIGHT, "q_right_0", "Стираем левый '0' и запоминаем его"),
        TransitionRule("q0", "1", "_", Direction.RIGHT, "q_right_1", "Стираем левую '1' и запоминаем её"),
        TransitionRule("q_right_0", "0", "0", Direction.RIGHT, "q_right_0", "Идём к правому концу слова"),
        TransitionRule("q_right_0", "1", "1", Direction.RIGHT, "q_right_0", "Идём к правому концу слова"),
        TransitionRule("q_right_0", "_", "_", Direction.LEFT, "q_check_0", "Шаг назад к последнему символу"),
        TransitionRule("q_check_0", "_", "Y", Direction.STAY, "qf", "Середина из одного '0' — палиндром"),
        TransitionRule("q_check_0", "0", "_", Direction.LEFT, "q_back", "Края совпали ('0' == '0')"),
        TransitionRule("q_check_0", "1", "_", Direction.LEFT, "q_fail", "Несовпадение ('0' != '1')"),
        TransitionRule("q_right_1", "0", "0", Direction.RIGHT, "q_right_1", "Идём к правому концу слова"),
        TransitionRule("q_right_1", "1", "1", Direction.RIGHT, "q_right_1", "Идём к правому концу слова"),
        TransitionRule("q_right_1", "_", "_", Direction.LEFT, "q_check_1", "Шаг назад к последнему символу"),
        TransitionRule("q_check_1", "_", "Y", Direction.STAY, "qf", "Середина из одной '1' — палиндром"),
        TransitionRule("q_check_1", "1", "_", Direction.LEFT, "q_back", "Края совпали ('1' == '1')"),
        TransitionRule("q_check_1", "0", "_", Direction.LEFT, "q_fail", "Несовпадение ('1' != '0')"),
        TransitionRule("q_back", "0", "0", Direction.LEFT, "q_back", "Возврат к левому краю слова"),
        TransitionRule("q_back", "1", "1", Direction.LEFT, "q_back", "Возврат к левому краю слова"),
        TransitionRule("q_back", "_", "_", Direction.RIGHT, "q0", "Переходим к следующей паре символов"),
        TransitionRule("q_fail", "0", "_", Direction.LEFT, "q_fail", "Очищаем остаток ленты"),
        TransitionRule("q_fail", "1", "_", Direction.LEFT, "q_fail", "Очищаем остаток ленты"),
        TransitionRule("q_fail", "_", "N", Direction.STAY, "qf", "Записываем 'N' (не палиндром)"),
    )
    prog = TuringProgram(
        name="Проверка палиндрома (Y / N)",
        description=(
            "Проверяет, читается ли двоичная строка одинаково слева направо и справа налево. "
            "Попарно сравнивает крайние символы; итог на ленте: 'Y' (да) или 'N' (нет)."
        ),
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=rules,
        default_input="10101",
        input_alphabet=("0", "1"),
    )
    return PresetAlgorithm(
        key="binary_palindrome",
        title="Проверка палиндрома (Y / N)",
        short_description="Распознавание двоичного палиндрома (10101 → Y, 1011 → N).",
        expected_complexity="O(n²) шагов на одноленточной МТ",
        program=prog,
        sample_inputs=("10101", "110011", "1011", "0"),
    )


def build_unary_multiplication() -> PresetAlgorithm:
    """Алгоритм 5: Умножение чисел в унарной системе счисления (a * b)."""
    rules = (
        TransitionRule("q0", "1", "1", Direction.RIGHT, "q0", "Двигаемся к правому краю входа"),
        TransitionRule("q0", "*", "*", Direction.RIGHT, "q0", "Проходим знак умножения '*'"),
        TransitionRule("q0", "_", "=", Direction.LEFT, "q_rewind_a", "Ставим '=' после второго множителя"),
        TransitionRule("q_rewind_a", "1", "1", Direction.LEFT, "q_rewind_a", "Возвращаемся в начало ленты"),
        TransitionRule("q_rewind_a", "*", "*", Direction.LEFT, "q_rewind_a", "Переходим к первому множителю"),
        TransitionRule("q_rewind_a", "_", "_", Direction.RIGHT, "q_pick_a", "Встаём на первый символ A"),
        TransitionRule("q_pick_a", "X", "X", Direction.RIGHT, "q_pick_a", "Пропускаем уже учтённые единицы A"),
        TransitionRule("q_pick_a", "1", "X", Direction.RIGHT, "q_to_b", "Помечаем очередную единицу A как 'X'"),
        TransitionRule("q_pick_a", "*", "*", Direction.LEFT, "q_restore_a", "Все единицы A учтены"),
        TransitionRule("q_to_b", "1", "1", Direction.RIGHT, "q_to_b", "Идём к разделителю '*'"),
        TransitionRule("q_to_b", "*", "*", Direction.RIGHT, "q_pick_b", "Переходим к копированию множителя B"),
        TransitionRule("q_pick_b", "Y", "Y", Direction.RIGHT, "q_pick_b", "Пропускаем скопированные единицы B"),
        TransitionRule("q_pick_b", "1", "Y", Direction.RIGHT, "q_append", "Помечаем единицу B как 'Y' и переносим в ответ"),
        TransitionRule("q_pick_b", "=", "=", Direction.LEFT, "q_restore_b", "Множитель B полностью скопирован"),
        TransitionRule("q_append", "1", "1", Direction.RIGHT, "q_append", "Идём к правому краю результата"),
        TransitionRule("q_append", "=", "=", Direction.RIGHT, "q_append", "Переходим за знак '='"),
        TransitionRule("q_append", "_", "1", Direction.LEFT, "q_back_b", "Дописываем '1' в произведение"),
        TransitionRule("q_back_b", "1", "1", Direction.LEFT, "q_back_b", "Возвращаемся к метке 'Y'"),
        TransitionRule("q_back_b", "=", "=", Direction.LEFT, "q_back_b", "Переходим обратно через '='"),
        TransitionRule("q_back_b", "Y", "Y", Direction.RIGHT, "q_pick_b", "Ищем следующую единицу B"),
        TransitionRule("q_restore_b", "Y", "1", Direction.LEFT, "q_restore_b", "Восстанавливаем 'Y' -> '1' в B"),
        TransitionRule("q_restore_b", "*", "*", Direction.LEFT, "q_back_a", "Возвращаемся к первому множителю A"),
        TransitionRule("q_back_a", "1", "1", Direction.LEFT, "q_back_a", "Идём к последней метке 'X'"),
        TransitionRule("q_back_a", "X", "X", Direction.RIGHT, "q_pick_a", "Переходим к следующей единице A"),
        TransitionRule("q_restore_a", "X", "1", Direction.LEFT, "q_restore_a", "Восстанавливаем 'X' -> '1' в A"),
        TransitionRule("q_restore_a", "_", "_", Direction.RIGHT, "qf", "Завершаем вычисление на начале ленты"),
    )
    prog = TuringProgram(
        name="Унарное умножение (a * b)",
        description=(
            "Умножает два числа в унарной системе счисления, разделённых символом '*'. "
            "Для каждой единицы первого множителя дописывает копию второго после '='."
        ),
        blank="_",
        initial_state="q0",
        accept_states=frozenset({"qf"}),
        rules=rules,
        default_input="111*11",
        input_alphabet=("1", "*"),
    )
    return PresetAlgorithm(
        key="unary_multiplication",
        title="Унарное умножение (a * b)",
        short_description="a × b в унарной записи (пример: 111*11 → 111*11=111111).",
        expected_complexity="O(a · (a + b) · b) шагов",
        program=prog,
        sample_inputs=("111*11", "11*111", "111*", "*11"),
    )


def get_presets() -> dict[str, PresetAlgorithm]:
    """Вернуть словарь всех встроенных алгоритмов Машины Тьюринга."""
    items = (
        build_unary_increment(),
        build_unary_addition(),
        build_bitwise_inversion(),
        build_binary_palindrome(),
        build_unary_multiplication(),
    )
    return {item.key: item for item in items}


def measure_complexity_curve(
    preset_key: str,
    sizes: tuple[int, ...] = (1, 2, 4, 6, 8, 10, 12),
) -> list[tuple[int, int, int]]:
    """Измерить число шагов и ширину ленты алгоритма при увеличении размера входа n."""
    preset = get_presets()[preset_key]
    results: list[tuple[int, int, int]] = []
    for n in sizes:
        if preset_key == "unary_increment":
            inp = "1" * n
        elif preset_key == "unary_addition":
            a = max(1, n // 2)
            b = max(1, n - a)
            inp = f"{'1' * a}+{'1' * b}"
        elif preset_key == "bitwise_inversion":
            inp = "".join("1" if i % 2 == 0 else "0" for i in range(n))
        elif preset_key == "binary_palindrome":
            half = "".join("1" if i % 2 == 0 else "0" for i in range((n + 1) // 2))
            inp = half + (half[:-1][::-1] if n % 2 else half[::-1])
        else:
            a = max(1, n // 2)
            b = max(1, n - a)
            inp = f"{'1' * a}*{'1' * b}"

        res = TuringMachine(preset.program, inp).run()
        results.append((n, res.steps, res.max_head_span))
    return results


def _measure_single_preset_task(args: tuple[str, tuple[int, ...]]) -> tuple[str, list[tuple[int, int, int]]]:
    key, sizes = args
    return key, measure_complexity_curve(key, sizes=sizes)


def measure_all_presets_parallel(
    sizes: tuple[int, ...] = (1, 2, 4, 6, 8, 10, 12),
    workers: int | None = None,
) -> dict[str, list[tuple[int, int, int]]]:
    """Вычислить кривые трудоёмкости всех алгоритмов параллельно через ProcessPoolExecutor."""
    from concurrent.futures import ProcessPoolExecutor
    import os

    keys = list(get_presets().keys())
    actual_workers = workers or min(len(keys), max(2, os.cpu_count() or 2))
    tasks = list(zip(keys, [sizes] * len(keys)))
    with ProcessPoolExecutor(max_workers=actual_workers) as pool:
        results = list(pool.map(_measure_single_preset_task, tasks))
    return dict(results)
