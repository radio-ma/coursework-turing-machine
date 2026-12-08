"""Тесты FastAPI REST API и статических файлов веб-интерфейса."""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from turing_sim.api.main import create_app
from turing_sim.database import DatabaseConfig, DatabaseManager


@pytest.fixture()
def api_client():
    db = DatabaseManager(DatabaseConfig(backend="sqlite", dsn=":memory:"))
    app = create_app(db=db, seed_demo=True)
    with TestClient(app) as client:
        yield client
    db.close()


def test_health_presets_examples_and_web_assets(api_client: TestClient) -> None:
    health = api_client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["backend"] == "sqlite"

    root = api_client.get("/", follow_redirects=False)
    assert root.status_code in (302, 307)
    assert root.headers["location"] == "/web/"

    web_html = api_client.get("/web/")
    assert web_html.status_code == 200
    assert "Симулятор Машины Тьюринга" in web_html.text

    for asset in ("/web/style.css", "/web/app.js", "/web/vendor/chart.umd.min.js"):
        resp = api_client.get(asset)
        assert resp.status_code == 200

    catalog = api_client.get("/api/presets").json()
    preset_keys = {p["key"] for p in catalog["presets"]}
    assert {
        "unary_increment",
        "unary_addition",
        "bitwise_inversion",
        "binary_palindrome",
        "unary_multiplication",
    }.issubset(preset_keys)
    example_keys = {ex["key"] for ex in catalog["examples"]}
    assert "example:balanced_parentheses" in example_keys


def test_simulate_step_run_and_replay_via_api(api_client: TestClient) -> None:
    catalog = api_client.get("/api/presets").json()
    parens = next(ex for ex in catalog["examples"] if ex["key"] == "example:balanced_parentheses")
    program = parens["program"]

    init_resp = api_client.post(
        "/api/simulate/init",
        json={"program": program, "input_word": "(())()"},
    )
    assert init_resp.status_code == 200
    snap = init_resp.json()
    assert snap["step_count"] == 0
    assert snap["state"] == "q0"

    step1 = api_client.post(
        "/api/simulate/step",
        json={
            "program": program,
            "cells": snap["cells"],
            "head_pos": snap["head_pos"],
            "state": snap["state"],
            "step_count": snap["step_count"],
            "min_head": 0,
            "max_head": 5,
        },
    )
    assert step1.status_code == 200
    s1_body = step1.json()
    assert s1_body["error"] == ""
    assert s1_body["snapshot"]["step_count"] == 1
    assert s1_body["snapshot"]["head_pos"] == 1
    assert s1_body["executed_step"]["step_number"] == 1

    # Полный запуск
    full_run = api_client.post(
        "/api/simulate/run",
        json={"program": program, "input_word": "(())()"},
    )
    assert full_run.status_code == 200
    full_body = full_run.json()
    assert full_body["error"] == ""
    assert full_body["snapshot"]["halted"] is True
    assert full_body["snapshot"]["tape_content"] == "Y"
    assert full_body["snapshot"]["step_count"] == 24

    # Реплей до шага 2 (для загрузки метки БД)
    replay = api_client.post(
        "/api/simulate/run",
        json={"program": program, "input_word": "(())()", "target_steps": 2},
    )
    assert replay.status_code == 200
    rep_body = replay.json()
    assert rep_body["snapshot"]["step_count"] == 2
    assert rep_body["snapshot"]["halted"] is False
    assert len(rep_body["trace"]) == 2

    # Недопустимый символ во входном слове -> 422 ValidationError
    bad_inp = api_client.post(
        "/api/simulate/init",
        json={"program": program, "input_word": "111"},
    )
    assert bad_inp.status_code == 422


def test_bookmarks_crud_logs_and_complexity_via_api(api_client: TestClient) -> None:
    bookmarks = api_client.get("/api/bookmarks").json()
    assert len(bookmarks) == 5

    parens = next(
        ex
        for ex in api_client.get("/api/presets").json()["examples"]
        if ex["key"] == "example:balanced_parentheses"
    )
    create_payload = {
        "label": "Веб-метка скобки шаг 2",
        "algorithm_name": parens["program"]["name"],
        "preset_key": "example:balanced_parentheses",
        "program_json": json.dumps(parens["program"], ensure_ascii=False),
        "input_word": "(())()",
        "output_word": "(())()",
        "steps": 2,
        "head_span": 6,
        "final_state": "q0",
        "notes": "Промежуточный шаг веб-теста",
    }
    created = api_client.post("/api/bookmarks", json=create_payload)
    assert created.status_code == 201
    created_data = created.json()
    assert created_data["notes"] == "Промежуточный шаг веб-теста"
    assert created_data["steps"] == 2

    dup = api_client.post("/api/bookmarks", json=create_payload)
    assert dup.status_code == 409

    filtered = api_client.get("/api/bookmarks", params={"q": "веб-теста"}).json()
    assert len(filtered) == 1

    del_last = api_client.delete("/api/bookmarks/last")
    assert del_last.status_code == 200
    assert del_last.json()["bookmark_id"] == created_data["bookmark_id"]

    not_found = api_client.delete(f"/api/bookmarks/{created_data['bookmark_id']}")
    assert not_found.status_code == 404

    logs = api_client.get("/api/logs").json()
    assert any(entry["action"] == "deleted_last" for entry in logs)

    complexity = api_client.get("/api/complexity")
    assert complexity.status_code == 200
    assert len(complexity.json()["series"]) == 5
