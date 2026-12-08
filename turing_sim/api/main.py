"""FastAPI-приложение симулятора Машины Тьюринга: REST API и веб-интерфейс."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query, Request, Response, status
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from turing_sim import __version__
from turing_sim.api.schemas import (
    ActivityLogCreateRequest,
    ActivityLogResponse,
    BookmarkCreateRequest,
    BookmarkResponse,
    ComplexityPointResponse,
    ComplexityReportResponse,
    ComplexitySeriesResponse,
    ExecutionStepResponse,
    InitTapeRequest,
    PresetItemResponse,
    PresetsCatalogResponse,
    ProgramSchema,
    RunSimulationRequest,
    RunSimulationResponse,
    StepExecutionResponse,
    StepRequest,
    TapeSnapshotResponse,
)
from turing_sim.core import (
    BookmarkNotFoundError,
    DatabaseError,
    DuplicateBookmarkError,
    ExecutionStep,
    MachineStatus,
    MissingTransitionError,
    StepLimitExceededError,
    TransitionRule,
    TuringError,
    TuringMachine,
    TuringProgram,
    ValidationError,
    get_presets,
    measure_all_presets_parallel,
)
from turing_sim.database import (
    ActivityLogRepository,
    BookmarkRepository,
    DatabaseManager,
    init_schema,
    seed_demo_bookmarks_if_empty,
)

PACKAGE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = PACKAGE_DIR.parent
WEB_DIR = PACKAGE_DIR / "web"
EXAMPLES_DIR = PROJECT_ROOT / "examples"


def _step_to_response(step: ExecutionStep) -> ExecutionStepResponse:
    return ExecutionStepResponse(
        step_number=step.step_number,
        state_before=step.state_before,
        read_symbol=step.read_symbol,
        write_symbol=step.write_symbol,
        direction=step.direction.value,
        state_after=step.state_after,
        head_before=step.head_before,
        head_after=step.head_after,
        tape_preview=step.tape_preview,
        transition_text=step.format_transition(),
    )


def _find_rule_index(program: TuringProgram, rule: TransitionRule | None) -> int | None:
    if rule is None:
        return None
    for idx, candidate in enumerate(program.rules):
        if candidate == rule:
            return idx
    return None


def _machine_to_snapshot(machine: TuringMachine, status_override: str | None = None) -> TapeSnapshotResponse:
    cells = {str(pos): sym for pos, sym in machine.tape.snapshot().items()}
    return TapeSnapshotResponse(
        state=machine.state,
        head_pos=machine.tape.head_pos,
        step_count=machine.step_count,
        status=status_override or machine.status.value,
        halted=machine.is_halted,
        tape_content=machine.tape.content(),
        head_span=machine.head_span,
        cells=cells,
        last_rule_index=_find_rule_index(machine.program, machine.last_rule),
        last_transition=(
            f"δ({machine.last_rule.state}, {machine.last_rule.read_symbol}) → "
            f"({machine.last_rule.next_state}, {machine.last_rule.write_symbol}, {machine.last_rule.direction.value})"
            if machine.last_rule is not None
            else ""
        ),
    )


def _load_external_examples() -> list[PresetItemResponse]:
    if not EXAMPLES_DIR.is_dir():
        return []
    items: list[PresetItemResponse] = []
    for path in sorted(EXAMPLES_DIR.glob("*.json")):
        try:
            prog = TuringProgram.load_json(path)
        except TuringError:
            continue
        samples: list[str] = []
        if prog.default_input:
            samples.append(prog.default_input)
        if prog.input_alphabet == ("(", ")"):
            for candidate in ("()", "((()())())", "(()", ")("):
                if candidate not in samples:
                    samples.append(candidate)
        elif "" not in samples:
            samples.append("")
        items.append(
            PresetItemResponse(
                key=f"example:{path.stem}",
                title=prog.name,
                short_description=prog.description or f"Внешний пример ({path.name})",
                expected_complexity="Зависит от загруженной таблицы переходов δ",
                sample_inputs=samples,
                source=f"examples/{path.name}",
                program=ProgramSchema.model_validate(prog.to_dict()),
            )
        )
    return items


def create_app(
    db: DatabaseManager | None = None,
    seed_demo: bool | None = None,
) -> FastAPI:
    """Фабрика FastAPI-приложения с внедрением менеджера БД."""
    db_manager = db or DatabaseManager()
    bookmark_repo = BookmarkRepository(db_manager)
    activity_repo = ActivityLogRepository(db_manager)

    should_seed = (
        seed_demo
        if seed_demo is not None
        else os.getenv("TURING_SEED_DEMO", "1").strip() not in ("0", "false", "False")
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        init_schema(db_manager)
        if should_seed:
            seed_demo_bookmarks_if_empty(db_manager)
        yield
        if db is None:
            db_manager.close()

    application = FastAPI(
        title="Симулятор Машины Тьюринга API",
        description="REST API и веб-интерфейс симулятора детерминированной Машины Тьюринга.",
        version=__version__,
        lifespan=lifespan,
    )

    @application.exception_handler(ValidationError)
    async def handle_validation_error(_request: Request, exc: ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": str(exc)},
        )

    @application.exception_handler(BookmarkNotFoundError)
    async def handle_not_found(_request: Request, exc: BookmarkNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @application.exception_handler(DuplicateBookmarkError)
    async def handle_duplicate(_request: Request, exc: DuplicateBookmarkError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": str(exc)},
        )

    @application.exception_handler(DatabaseError)
    async def handle_database_error(_request: Request, exc: DatabaseError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": str(exc)},
        )

    @application.exception_handler(TuringError)
    async def handle_turing_error(_request: Request, exc: TuringError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )

    @application.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        return RedirectResponse(url="/web/")

    @application.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "app": "TuringMachineSimulator",
            "version": __version__,
            "backend": db_manager.backend,
        }

    @application.get("/api/presets", response_model=PresetsCatalogResponse)
    def list_presets() -> PresetsCatalogResponse:
        presets = [
            PresetItemResponse(
                key=item.key,
                title=item.title,
                short_description=item.short_description,
                expected_complexity=item.expected_complexity,
                sample_inputs=list(item.sample_inputs),
                source="builtin",
                program=ProgramSchema.model_validate(item.program.to_dict()),
            )
            for item in get_presets().values()
        ]
        return PresetsCatalogResponse(presets=presets, examples=_load_external_examples())

    @application.post("/api/program/validate", response_model=ProgramSchema)
    def validate_program(payload: ProgramSchema) -> dict[str, Any]:
        program = TuringProgram.from_dict(payload.model_dump())
        return program.to_dict()

    @application.post("/api/simulate/init", response_model=TapeSnapshotResponse)
    def init_simulation(payload: InitTapeRequest) -> TapeSnapshotResponse:
        program = TuringProgram.from_dict(payload.program.model_dump())
        machine = TuringMachine(program, initial_input=payload.input_word)
        return _machine_to_snapshot(machine)

    @application.post("/api/simulate/step", response_model=StepExecutionResponse)
    def step_simulation(payload: StepRequest) -> StepExecutionResponse:
        program = TuringProgram.from_dict(payload.program.model_dump())
        machine = TuringMachine(program, initial_input="", max_steps=payload.max_steps)

        restored_cells: dict[int, str] = {}
        for key, val in payload.cells.items():
            try:
                pos = int(key)
            except ValueError as exc:
                raise ValidationError(f"Некорректный индекс ячейки ленты «{key}».") from exc
            restored_cells[pos] = val

        machine.tape.restore(restored_cells, payload.head_pos)
        machine._state = payload.state
        machine._step_count = payload.step_count
        machine._min_head = min(payload.min_head, payload.head_pos)
        machine._max_head = max(payload.max_head, payload.head_pos)
        machine.status = (
            MachineStatus.HALTED if machine.is_halted else MachineStatus.RUNNING
        )

        try:
            step_entry = machine.step()
            error_msg = ""
        except (MissingTransitionError, StepLimitExceededError) as exc:
            return StepExecutionResponse(
                snapshot=_machine_to_snapshot(machine, status_override=MachineStatus.ERROR.value),
                executed_step=None,
                error=str(exc),
            )

        return StepExecutionResponse(
            snapshot=_machine_to_snapshot(machine),
            executed_step=_step_to_response(step_entry) if step_entry is not None else None,
            error=error_msg,
        )

    @application.post("/api/simulate/run", response_model=RunSimulationResponse)
    def run_simulation(payload: RunSimulationRequest) -> RunSimulationResponse:
        program = TuringProgram.from_dict(payload.program.model_dump())
        limit = payload.max_steps
        if payload.target_steps is not None:
            limit = max(limit, payload.target_steps + 100)

        machine = TuringMachine(program, initial_input=payload.input_word, max_steps=limit)
        error_msg = ""
        status_override: str | None = None

        try:
            if payload.target_steps is None:
                machine.run()
            else:
                for _ in range(payload.target_steps):
                    if machine.is_halted:
                        break
                    machine.step()
        except (MissingTransitionError, StepLimitExceededError) as exc:
            error_msg = str(exc)
            status_override = MachineStatus.ERROR.value

        return RunSimulationResponse(
            snapshot=_machine_to_snapshot(machine, status_override=status_override),
            trace=[_step_to_response(st) for st in machine.trace],
            error=error_msg,
        )

    @application.get("/api/complexity", response_model=ComplexityReportResponse)
    def get_complexity() -> ComplexityReportResponse:
        presets = get_presets()
        curves = measure_all_presets_parallel()
        series = [
            ComplexitySeriesResponse(
                key=key,
                title=presets[key].title,
                expected_complexity=presets[key].expected_complexity,
                points=[
                    ComplexityPointResponse(n=n, steps=steps, head_span=span)
                    for n, steps, span in points
                ],
            )
            for key, points in curves.items()
        ]
        return ComplexityReportResponse(series=series)

    @application.get("/api/bookmarks", response_model=list[BookmarkResponse])
    def list_bookmarks(
        algo: str | None = Query(default=None),
        q: str | None = Query(default=None),
    ) -> list[dict[str, Any]]:
        items = bookmark_repo.get_all(algorithm_filter=algo, query=q)
        return [asdict(item) for item in items]

    @application.post(
        "/api/bookmarks",
        response_model=BookmarkResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_bookmark(payload: BookmarkCreateRequest) -> dict[str, Any]:
        # Валидируем program_json через ядро перед сохранением в БД
        program = TuringProgram.from_dict(json_loads_dict(payload.program_json))
        saved = bookmark_repo.add(
            label=payload.label,
            algorithm_name=payload.algorithm_name,
            preset_key=payload.preset_key,
            program_json=payload.program_json if payload.program_json else "",
            input_word=payload.input_word,
            output_word=payload.output_word,
            steps=payload.steps,
            head_span=payload.head_span,
            final_state=payload.final_state,
            notes=payload.notes,
        )
        _ = program
        return asdict(saved)

    @application.delete("/api/bookmarks/last", response_model=BookmarkResponse)
    def delete_last_bookmark() -> dict[str, Any]:
        removed = bookmark_repo.delete_last()
        return asdict(removed)

    @application.delete("/api/bookmarks/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_bookmark(bookmark_id: int) -> Response:
        bookmark_repo.delete(bookmark_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @application.get("/api/logs", response_model=list[ActivityLogResponse])
    def list_logs(limit: int = Query(default=120, ge=1, le=500)) -> list[dict[str, Any]]:
        return [asdict(entry) for entry in activity_repo.get_all(limit=limit)]

    @application.post(
        "/api/logs",
        response_model=ActivityLogResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_log(payload: ActivityLogCreateRequest) -> dict[str, Any]:
        created = activity_repo.record(
            action=payload.action,
            details=payload.details,
            bookmark_id=payload.bookmark_id,
        )
        return asdict(created)

    if WEB_DIR.is_dir():
        application.mount(
            "/web",
            StaticFiles(directory=str(WEB_DIR), html=True),
            name="web",
        )

    return application


def json_loads_dict(raw_json: str) -> dict[str, Any]:
    import json

    try:
        parsed = json.loads(raw_json)
    except Exception as exc:
        raise ValidationError(f"Некорректный JSON программы: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValidationError("JSON программы должен представлять собой объект.")
    return parsed


app = create_app()
