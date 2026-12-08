"""Pydantic-схемы запросов и ответов REST API симулятора Машины Тьюринга."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TransitionRuleSchema(BaseModel):
    state: str = Field(..., min_length=1, max_length=64)
    read: str = Field(..., min_length=1, max_length=1)
    write: str = Field(..., min_length=1, max_length=1)
    direction: str = Field(..., pattern="^[LRN]$")
    next_state: str = Field(..., min_length=1, max_length=64)
    comment: str = Field(default="", max_length=256)


class ProgramSchema(BaseModel):
    name: str = Field(default="Пользовательская программа", min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)
    blank: str = Field(default="_", min_length=1, max_length=1)
    initial_state: str = Field(default="q0", min_length=1, max_length=64)
    accept_states: list[str] = Field(default_factory=lambda: ["qf"])
    input_alphabet: list[str] = Field(default_factory=list)
    default_input: str = Field(default="", max_length=512)
    rules: list[TransitionRuleSchema] = Field(..., min_length=1)


class PresetItemResponse(BaseModel):
    key: str
    title: str
    short_description: str
    expected_complexity: str
    sample_inputs: list[str]
    source: str
    program: ProgramSchema


class PresetsCatalogResponse(BaseModel):
    presets: list[PresetItemResponse]
    examples: list[PresetItemResponse]


class InitTapeRequest(BaseModel):
    program: ProgramSchema
    input_word: str = Field(default="", max_length=512)


class ExecutionStepResponse(BaseModel):
    step_number: int
    state_before: str
    read_symbol: str
    write_symbol: str
    direction: str
    state_after: str
    head_before: int
    head_after: int
    tape_preview: str
    transition_text: str


class TapeSnapshotResponse(BaseModel):
    state: str
    head_pos: int
    step_count: int
    status: str
    halted: bool
    tape_content: str
    head_span: int
    cells: dict[str, str]
    last_rule_index: int | None = None
    last_transition: str = ""


class StepRequest(BaseModel):
    program: ProgramSchema
    cells: dict[str, str] = Field(default_factory=dict)
    head_pos: int = 0
    state: str = Field(..., min_length=1, max_length=64)
    step_count: int = Field(default=0, ge=0)
    min_head: int = 0
    max_head: int = 0
    max_steps: int = Field(default=100_000, ge=1, le=500_000)


class StepExecutionResponse(BaseModel):
    snapshot: TapeSnapshotResponse
    executed_step: ExecutionStepResponse | None = None
    error: str = ""


class RunSimulationRequest(BaseModel):
    program: ProgramSchema
    input_word: str = Field(default="", max_length=512)
    max_steps: int = Field(default=100_000, ge=1, le=500_000)
    target_steps: int | None = Field(default=None, ge=0, le=500_000)


class RunSimulationResponse(BaseModel):
    snapshot: TapeSnapshotResponse
    trace: list[ExecutionStepResponse]
    error: str = ""


class ComplexityPointResponse(BaseModel):
    n: int
    steps: int
    head_span: int


class ComplexitySeriesResponse(BaseModel):
    key: str
    title: str
    expected_complexity: str
    points: list[ComplexityPointResponse]


class ComplexityReportResponse(BaseModel):
    series: list[ComplexitySeriesResponse]


class BookmarkCreateRequest(BaseModel):
    label: str = Field(..., min_length=1, max_length=120)
    algorithm_name: str = Field(..., min_length=1, max_length=120)
    preset_key: str = Field(default="custom", max_length=64)
    program_json: str = Field(..., min_length=2)
    input_word: str = Field(default="", max_length=512)
    output_word: str = Field(default="", max_length=512)
    steps: int = Field(..., ge=0)
    head_span: int = Field(..., ge=1)
    final_state: str = Field(..., min_length=1, max_length=64)
    notes: str = Field(default="", max_length=500)


class BookmarkResponse(BaseModel):
    bookmark_id: int
    label: str
    algorithm_name: str
    preset_key: str
    program_json: str
    input_word: str
    output_word: str
    steps: int
    head_span: int
    final_state: str
    notes: str
    created_at: str


class ActivityLogCreateRequest(BaseModel):
    action: str = Field(..., min_length=1, max_length=40)
    details: str = Field(..., min_length=1, max_length=500)
    bookmark_id: int | None = None


class ActivityLogResponse(BaseModel):
    log_id: int
    bookmark_id: int | None
    action: str
    details: str
    created_at: str
