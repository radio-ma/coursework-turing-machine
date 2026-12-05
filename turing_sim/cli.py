"""Консольный интерфейс (CLI) симулятора Машины Тьюринга и работы с БД."""

from __future__ import annotations

import argparse
import json
import sys

from turing_sim.core import (
    TuringError,
    TuringMachine,
    TuringProgram,
    get_presets,
    measure_all_presets_parallel,
    measure_complexity_curve,
)
from turing_sim.database import (
    ActivityLogRepository,
    BookmarkRepository,
    DatabaseManager,
    init_schema,
    seed_demo_bookmarks_if_empty,
)


def _cmd_list(_args: argparse.Namespace) -> int:
    presets = get_presets()
    print("Доступные классические алгоритмы Машины Тьюринга:")
    for key, item in presets.items():
        print(f"  - {key:<22} | {item.title} | {item.expected_complexity}")
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    presets = get_presets()
    if args.program_file:
        program = TuringProgram.load_json(args.program_file)
    elif args.algo in presets:
        program = presets[args.algo].program
    else:
        print(f"Ошибка: неизвестный алгоритм «{args.algo}».", file=sys.stderr)
        return 2

    input_word = program.default_input if args.input is None else args.input
    machine = TuringMachine(program, initial_input=input_word, max_steps=args.max_steps)
    result = machine.run()

    print(f"Алгоритм:       {result.program_name}")
    print(f"Входное слово:  {result.initial_input or program.blank}")
    print(f"Результат:      {result.final_output or program.blank}")
    print(f"Шагов / ширина: {result.steps} шагов / {result.max_head_span} ячеек")
    print(f"Состояние:      {result.final_state}")

    if args.trace:
        print("Трассировка:")
        for st in result.trace:
            print(
                f"  {st.step_number:>3}. {st.format_transition():<36} "
                f"[головка {st.head_before}->{st.head_after}] {st.tape_preview}"
            )
    return 0


def _cmd_bench(args: argparse.Namespace) -> int:
    presets = get_presets()
    if args.parallel or args.algo == "all":
        curves = measure_all_presets_parallel()
        print("Параллельный анализ трудоёмкости всех алгоритмов (ProcessPoolExecutor):")
        for key, curve in curves.items():
            summary = ", ".join(f"n={n}:{steps}" for n, steps, _ in curve)
            print(f"  {presets[key].title:<28} | {summary}")
        return 0

    if args.algo not in presets:
        print(f"Ошибка: неизвестный алгоритм «{args.algo}».", file=sys.stderr)
        return 2
    curve = measure_complexity_curve(args.algo)
    print(f"Анализ трудоёмкости: {presets[args.algo].title}")
    for n, steps, span in curve:
        print(f"  n = {n:>2} -> шагов: {steps:>4}, ширина ленты: {span:>2} яч.")
    return 0


def _open_db(seed: bool = False) -> DatabaseManager:
    db = DatabaseManager()
    init_schema(db)
    if seed:
        seed_demo_bookmarks_if_empty(db)
    return db


def _cmd_bookmarks(args: argparse.Namespace) -> int:
    db = _open_db(seed=args.seed)
    try:
        repo = BookmarkRepository(db)
        items = repo.get_all(query=args.query)
        print(f"БД ({db.backend.upper()}) — сохранённые метки ({len(items)}):")
        for bm in items:
            print(
                f"  #{bm.bookmark_id:<3} | {bm.label} | {bm.algorithm_name} | "
                f"{bm.input_word or '_'} -> {bm.output_word or '_'} ({bm.steps} шаг.)"
            )
        return 0
    finally:
        db.close()


def _cmd_save_bookmark(args: argparse.Namespace) -> int:
    presets = get_presets()
    if args.algo not in presets:
        print(f"Ошибка: неизвестный алгоритм «{args.algo}».", file=sys.stderr)
        return 2
    preset = presets[args.algo]
    input_word = preset.program.default_input if args.input is None else args.input
    machine = TuringMachine(preset.program, initial_input=input_word)
    result = machine.run()

    db = _open_db(seed=False)
    try:
        repo = BookmarkRepository(db)
        saved = repo.add(
            label=args.label,
            algorithm_name=preset.program.name,
            preset_key=preset.key,
            program_json=json.dumps(preset.program.to_dict(), ensure_ascii=False),
            input_word=result.initial_input,
            output_word=result.final_output,
            steps=result.steps,
            head_span=result.max_head_span,
            final_state=result.final_state,
            notes=args.notes or "",
        )
        print(
            f"Сохранена метка #{saved.bookmark_id} «{saved.label}» "
            f"в {db.backend.upper()} ({saved.input_word} -> {saved.output_word}, {saved.steps} шаг.)."
        )
        return 0
    finally:
        db.close()


def _cmd_delete_last(_args: argparse.Namespace) -> int:
    db = _open_db(seed=False)
    try:
        repo = BookmarkRepository(db)
        removed = repo.delete_last()
        print(f"Удалена последняя метка #{removed.bookmark_id} «{removed.label}» ({db.backend.upper()}).")
        return 0
    finally:
        db.close()


def _cmd_logs(args: argparse.Namespace) -> int:
    db = _open_db(seed=False)
    try:
        repo = ActivityLogRepository(db)
        entries = repo.get_all(limit=args.limit)
        print(f"Журнал действий БД ({db.backend.upper()}, записей: {len(entries)}):")
        for entry in entries:
            print(f"  #{entry.log_id:<3} [{entry.action:<16}] {entry.created_at} | {entry.details}")
        return 0
    finally:
        db.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m turing_sim.cli",
        description="Симулятор Машины Тьюринга (консольный режим и работа с БД).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="Показать встроенные алгоритмы.")
    p_list.set_defaults(func=_cmd_list)

    p_run = sub.add_parser("run", help="Запустить алгоритм на Машине Тьюринга.")
    p_run.add_argument("--algo", default="unary_addition", help="Ключ встроенного алгоритма")
    p_run.add_argument("--program-file", default=None, help="Путь к JSON-файлу программы")
    p_run.add_argument("--input", default=None, help="Входное слово на ленте")
    p_run.add_argument("--max-steps", type=int, default=100_000, help="Лимит шагов")
    p_run.add_argument("--trace", action="store_true", help="Вывести пошаговую трассировку")
    p_run.set_defaults(func=_cmd_run)

    p_bench = sub.add_parser("bench", help="Измерить рост числа шагов от длины входа n.")
    p_bench.add_argument("--algo", default="binary_palindrome", help="Ключ алгоритма или 'all'")
    p_bench.add_argument("--parallel", action="store_true", help="Параллельный расчёт всех алгоритмов")
    p_bench.set_defaults(func=_cmd_bench)

    p_bm = sub.add_parser("bookmarks", help="Показать сохранённые метки из БД.")
    p_bm.add_argument("--query", default=None, help="Фильтр по названию/слову")
    p_bm.add_argument("--seed", action="store_true", help="Инициализировать стартовыми метками при пустой БД")
    p_bm.set_defaults(func=_cmd_bookmarks)

    p_save = sub.add_parser("save-bookmark", help="Выполнить алгоритм и сохранить метку в БД.")
    p_save.add_argument("--label", required=True, help="Название метки")
    p_save.add_argument("--algo", default="unary_multiplication", help="Ключ встроенного алгоритма")
    p_save.add_argument("--input", default=None, help="Входное слово")
    p_save.add_argument("--notes", default="", help="Примечание")
    p_save.set_defaults(func=_cmd_save_bookmark)

    p_del_last = sub.add_parser("delete-last", help="Удалить последнюю сохранённую метку в БД.")
    p_del_last.set_defaults(func=_cmd_delete_last)

    p_logs = sub.add_parser("logs", help="Показать журнал действий из БД.")
    p_logs.add_argument("--limit", type=int, default=30, help="Максимум записей")
    p_logs.set_defaults(func=_cmd_logs)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except TuringError as exc:
        print(f"Ошибка Машины Тьюринга: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
