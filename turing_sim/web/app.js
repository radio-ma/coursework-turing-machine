"use strict";

const STATUS_LABELS = {
    ready: { text: "Готова к запуску", cls: "status-badge is-state", stateMod: "" },
    running: { text: "Выполняется", cls: "status-badge is-state", stateMod: "" },
    halted: { text: "Остановлена (успешно)", cls: "status-badge is-halted", stateMod: "is-halted" },
    error: { text: "Ошибка выполнения", cls: "status-badge is-error", stateMod: "is-error" },
};

const DIRECTION_LABELS_RU = {
    R: "Вправо (R)",
    L: "Влево (L)",
    N: "На месте (N)",
};

const CHART_COLORS = [
    "#4a6fa5",
    "#3e8e68",
    "#8b6fb0",
    "#c27a3e",
    "#c25555",
];

const state = {
    catalog: new Map(),
    builtinKeys: [],
    complexitySeries: [],
    currentKey: "unary_increment",
    currentProgram: null,
    initialInput: "",
    snapshot: null,
    trace: [],
    history: [],
    minHead: 0,
    maxHead: 0,
    viewCenter: 0,
    autoplayActive: false,
    autoplayTimer: null,
    stepInFlight: false,
    bookmarks: [],
    selectedBookmarkId: null,
    complexityChart: null,
};

function $(id) {
    return document.getElementById(id);
}

function escapeHtml(text) {
    return String(text ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

async function apiRequest(url, options = {}) {
    const resp = await fetch(url, {
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {}),
        },
        ...options,
    });
    if (resp.status === 204) {
        return null;
    }
    const text = await resp.text();
    let data = null;
    if (text) {
        try {
            data = JSON.parse(text);
        } catch {
            data = { detail: text };
        }
    }
    if (!resp.ok) {
        const msg = (data && (data.detail || data.message)) || `HTTP ${resp.status}`;
        throw new Error(msg);
    }
    return data;
}

function showFeedback(elementId, message, kind = "normal") {
    const el = $(elementId);
    if (!el) return;
    el.textContent = message || "";
    el.className = "feedback-line";
    if (kind === "success") el.classList.add("is-success");
    if (kind === "error") el.classList.add("is-error");
}

function switchTab(tabName) {
    document.querySelectorAll(".tab-item").forEach((btn) => {
        btn.classList.toggle("is-active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
        panel.classList.toggle("is-active", panel.id === `panel-${tabName}`);
    });
    if (tabName === "trace" && !state.complexityChart) {
        loadComplexity();
    }
    if (tabName === "database") {
        refreshDatabaseTab();
    }
}

function openModal(title, htmlBody) {
    $("infoModalTitle").textContent = title;
    $("infoModalBody").innerHTML = htmlBody;
    $("infoModal").hidden = false;
}

function closeModal() {
    $("infoModal").hidden = true;
}

function stopAutoplay() {
    state.autoplayActive = false;
    if (state.autoplayTimer !== null) {
        clearTimeout(state.autoplayTimer);
        state.autoplayTimer = null;
    }
    $("playBtn").textContent = "Автопуск";
}

function updateSampleSelect(samples, selectedWord) {
    const sel = $("sampleSelect");
    sel.innerHTML = "";
    const list = Array.isArray(samples) && samples.length ? samples : [selectedWord || ""];
    for (const word of list) {
        const opt = document.createElement("option");
        opt.value = word;
        opt.textContent = `Пример: ${word || "λ"}`;
        if (word === selectedWord) opt.selected = true;
        sel.appendChild(opt);
    }
}

function renderRulesTable() {
    const tbody = $("rulesTableBody");
    tbody.innerHTML = "";
    $("selectAllRules").checked = false;
    const rules = state.currentProgram?.rules || [];
    const activeIdx = state.snapshot?.last_rule_index;

    rules.forEach((rule, idx) => {
        const tr = document.createElement("tr");
        if (activeIdx === idx) {
            tr.classList.add("is-active-rule");
        }
        tr.innerHTML = `
            <td class="col-check"><input type="checkbox" class="rule-row-check" data-idx="${idx}"></td>
            <td><input type="text" class="rule-input rule-state" value="${escapeHtml(rule.state)}"></td>
            <td><input type="text" class="rule-input rule-input-short rule-read" maxlength="1" value="${escapeHtml(rule.read)}"></td>
            <td><input type="text" class="rule-input rule-next" value="${escapeHtml(rule.next_state)}"></td>
            <td><input type="text" class="rule-input rule-input-short rule-write" maxlength="1" value="${escapeHtml(rule.write)}"></td>
            <td>
                <select class="rule-select rule-dir">
                    <option value="R" ${rule.direction === "R" ? "selected" : ""}>R (Вправо)</option>
                    <option value="L" ${rule.direction === "L" ? "selected" : ""}>L (Влево)</option>
                    <option value="N" ${rule.direction === "N" ? "selected" : ""}>N (На месте)</option>
                </select>
            </td>
            <td><input type="text" class="rule-input rule-comment" value="${escapeHtml(rule.comment)}"></td>
        `;
        tbody.appendChild(tr);
    });
}

function highlightActiveRuleRow() {
    const activeIdx = state.snapshot?.last_rule_index;
    const rows = $("rulesTableBody").querySelectorAll("tr");
    rows.forEach((row, idx) => {
        row.classList.toggle("is-active-rule", idx === activeIdx);
    });
}

function createHeadPointerSvg(colorHex) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "14");
    svg.setAttribute("height", "9");
    svg.setAttribute("viewBox", "0 0 14 9");
    svg.setAttribute("aria-hidden", "true");
    const poly = document.createElementNS(ns, "polygon");
    poly.setAttribute("points", "0.5,0 13.5,0 7,8.5");
    poly.setAttribute("fill", colorHex);
    svg.appendChild(poly);
    return svg;
}

function renderTapeAndStatus() {
    const snap = state.snapshot;
    if (!snap || !state.currentProgram) return;

    const statusInfo = STATUS_LABELS[snap.status] || STATUS_LABELS.ready;
    const statusBadge = $("statusBadge");
    statusBadge.textContent = statusInfo.text;
    statusBadge.className = statusInfo.cls;

    const transitionPart = snap.last_transition ? ` • ${snap.last_transition}` : "";
    $("metricsLabel").textContent =
        `Шаг: ${snap.step_count} • Головка: ${snap.head_pos} • Состояние: ${snap.state} • Ширина ленты: ${snap.head_span}${transitionPart}`;

    const pointerColor =
        snap.status === "halted" ? "#3e8e68" : snap.status === "error" ? "#c25555" : "#4a6fa5";

    const strip = $("tapeStrip");
    strip.innerHTML = "";
    const blank = state.currentProgram.blank || "_";
    const radius = 8;
    const start = state.viewCenter - radius;
    const end = state.viewCenter + radius;

    for (let pos = start; pos <= end; pos += 1) {
        const rawSym = snap.cells[String(pos)];
        const sym = rawSym !== undefined ? rawSym : blank;
        const isHead = pos === snap.head_pos;

        const wrap = document.createElement("div");
        wrap.className = "tape-cell-wrap";

        const headSlot = document.createElement("div");
        headSlot.className = "tape-head-slot";
        if (isHead) {
            const pill = document.createElement("div");
            pill.className = "tape-state-pill";
            if (statusInfo.stateMod) pill.classList.add(statusInfo.stateMod);
            pill.textContent = snap.state;
            headSlot.append(pill, createHeadPointerSvg(pointerColor));
        }

        const cell = document.createElement("div");
        cell.className = "tape-cell";
        if (sym === blank) cell.classList.add("is-blank");
        if (isHead) {
            cell.classList.add("is-head");
            if (statusInfo.stateMod) cell.classList.add(statusInfo.stateMod);
        }
        cell.textContent = sym;

        const indexLbl = document.createElement("div");
        indexLbl.className = "tape-index";
        if (isHead) indexLbl.classList.add("is-head");
        indexLbl.textContent = String(pos);

        wrap.append(headSlot, cell, indexLbl);
        strip.appendChild(wrap);
    }

    $("backBtn").disabled = state.history.length === 0;
    highlightActiveRuleRow();
}

function renderTraceTable() {
    const tbody = $("traceTableBody");
    $("traceSummaryLabel").textContent = `Выполнено шагов: ${state.trace.length}`;
    if (!state.trace.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-cell">Выполнено шагов: 0.</td></tr>';
        return;
    }
    tbody.innerHTML = state.trace
        .slice(-500)
        .map(
            (st) => `
            <tr>
                <td>${st.step_number}</td>
                <td>${escapeHtml(st.transition_text)}</td>
                <td>${st.head_before} → ${st.head_after}</td>
                <td>${escapeHtml(DIRECTION_LABELS_RU[st.direction] || st.direction)}</td>
                <td>${escapeHtml(st.tape_preview)}</td>
            </tr>`
        )
        .join("");
}

function syncViewToHead() {
    if (!state.snapshot) return;
    if (Math.abs(state.snapshot.head_pos - state.viewCenter) > 5) {
        state.viewCenter = state.snapshot.head_pos;
    }
}

async function initTapeWithProgram(program, inputWord, bannerMsg = "") {
    stopAutoplay();
    const snapshot = await apiRequest("/api/simulate/init", {
        method: "POST",
        body: JSON.stringify({ program, input_word: inputWord }),
    });
    state.currentProgram = program;
    state.initialInput = inputWord;
    state.snapshot = snapshot;
    state.trace = [];
    state.history = [];
    state.minHead = Math.min(0, snapshot.head_pos);
    state.maxHead = Math.max(0, inputWord.length - 1, snapshot.head_pos);
    state.viewCenter = snapshot.head_pos;
    renderRulesTable();
    renderTapeAndStatus();
    renderTraceTable();
    showFeedback("simFeedback", bannerMsg, bannerMsg ? "success" : "normal");
}

async function selectCatalogItem(key) {
    const item = state.catalog.get(key);
    if (!item) return;
    state.currentKey = key;
    const prog = structuredClone(item.program);
    const defaultWord = prog.default_input || "";
    $("inputWord").value = defaultWord;
    updateSampleSelect(item.sample_inputs, defaultWord);
    try {
        await initTapeWithProgram(prog, defaultWord, "");
    } catch (err) {
        showFeedback("simFeedback", err.message, "error");
    }
}

async function applyInputWord() {
    if (!state.currentProgram) return;
    const word = $("inputWord").value.trim();
    try {
        await initTapeWithProgram(
            state.currentProgram,
            word,
            `Лента инициализирована словом «${word || "λ"}».`
        );
    } catch (err) {
        showFeedback("simFeedback", err.message, "error");
    }
}

function collectRulesFromTable() {
    const rows = Array.from($("rulesTableBody").querySelectorAll("tr"));
    return rows.map((row) => ({
        state: row.querySelector(".rule-state").value.trim(),
        read: row.querySelector(".rule-read").value.trim(),
        next_state: row.querySelector(".rule-next").value.trim(),
        write: row.querySelector(".rule-write").value.trim(),
        direction: row.querySelector(".rule-dir").value,
        comment: row.querySelector(".rule-comment").value.trim(),
    }));
}

async function applyEditedRules() {
    if (!state.currentProgram) return;
    stopAutoplay();
    try {
        const rules = collectRulesFromTable();
        const word = $("inputWord").value.trim();
        const candidate = {
            ...state.currentProgram,
            default_input: word,
            rules,
        };
        const validated = await apiRequest("/api/program/validate", {
            method: "POST",
            body: JSON.stringify(candidate),
        });
        await initTapeWithProgram(validated, word, `Применено правил: ${validated.rules.length}.`);
    } catch (err) {
        showFeedback("simFeedback", err.message, "error");
    }
}

async function stepForward() {
    if (!state.currentProgram || !state.snapshot || state.stepInFlight) return false;
    if (state.snapshot.halted || state.snapshot.status === "error") {
        stopAutoplay();
        return false;
    }

    state.stepInFlight = true;
    try {
        const prevSnap = structuredClone(state.snapshot);
        const resp = await apiRequest("/api/simulate/step", {
            method: "POST",
            body: JSON.stringify({
                program: state.currentProgram,
                cells: state.snapshot.cells,
                head_pos: state.snapshot.head_pos,
                state: state.snapshot.state,
                step_count: state.snapshot.step_count,
                min_head: state.minHead,
                max_head: state.maxHead,
            }),
        });

        if (resp.error) {
            state.snapshot = resp.snapshot;
            stopAutoplay();
            renderTapeAndStatus();
            showFeedback("simFeedback", resp.error, "error");
            return false;
        }

        state.history.push({
            snapshot: prevSnap,
            traceLen: state.trace.length,
            minHead: state.minHead,
            maxHead: state.maxHead,
        });
        state.snapshot = resp.snapshot;
        state.minHead = Math.min(state.minHead, resp.snapshot.head_pos);
        state.maxHead = Math.max(state.maxHead, resp.snapshot.head_pos);
        if (resp.executed_step) {
            state.trace.push(resp.executed_step);
        }
        syncViewToHead();
        renderTapeAndStatus();
        renderTraceTable();

        if (state.snapshot.halted) {
            stopAutoplay();
            showFeedback(
                "simFeedback",
                `Выполнение завершено за ${state.snapshot.step_count} шагов. Итог: «${state.snapshot.tape_content || state.currentProgram.blank}».`,
                "success"
            );
            return false;
        }
        return true;
    } catch (err) {
        stopAutoplay();
        showFeedback("simFeedback", err.message, "error");
        return false;
    } finally {
        state.stepInFlight = false;
    }
}

function stepBackward() {
    stopAutoplay();
    const prev = state.history.pop();
    if (!prev) return;
    state.snapshot = prev.snapshot;
    state.trace = state.trace.slice(0, prev.traceLen);
    state.minHead = prev.minHead;
    state.maxHead = prev.maxHead;
    syncViewToHead();
    renderTapeAndStatus();
    renderTraceTable();
    showFeedback("simFeedback", "Выполнен возврат на 1 шаг назад.");
}

async function runToEnd() {
    if (!state.currentProgram) return;
    stopAutoplay();
    try {
        const word = $("inputWord").value.trim();
        const resp = await apiRequest("/api/simulate/run", {
            method: "POST",
            body: JSON.stringify({
                program: state.currentProgram,
                input_word: word,
                max_steps: 100000,
            }),
        });
        state.initialInput = word;
        state.snapshot = resp.snapshot;
        state.trace = resp.trace || [];
        state.history = [];
        state.minHead = Math.min(0, resp.snapshot.head_pos);
        state.maxHead = Math.max(0, word.length - 1, resp.snapshot.head_pos);
        state.viewCenter = resp.snapshot.head_pos;
        renderTapeAndStatus();
        renderTraceTable();

        if (resp.error) {
            showFeedback("simFeedback", resp.error, "error");
        } else {
            showFeedback(
                "simFeedback",
                `Выполнено за ${resp.snapshot.step_count} шагов. Итог: «${resp.snapshot.tape_content || state.currentProgram.blank}».`,
                "success"
            );
        }
    } catch (err) {
        showFeedback("simFeedback", err.message, "error");
    }
}

function scheduleNextAutoplayTick() {
    if (!state.autoplayActive) return;
    const delay = Number($("speedSlider").value) || 280;
    state.autoplayTimer = setTimeout(async () => {
        if (!state.autoplayActive) return;
        const canContinue = await stepForward();
        if (canContinue && state.autoplayActive) {
            scheduleNextAutoplayTick();
        }
    }, delay);
}

async function toggleAutoplay() {
    if (state.autoplayActive) {
        stopAutoplay();
        return;
    }
    if (!state.snapshot || state.snapshot.halted || state.snapshot.status === "error") {
        await applyInputWord();
    }
    state.autoplayActive = true;
    $("playBtn").textContent = "Пауза";
    scheduleNextAutoplayTick();
}

async function importJsonFile(file) {
    if (!file) return;
    try {
        const text = await file.text();
        const raw = JSON.parse(text);
        const validated = await apiRequest("/api/program/validate", {
            method: "POST",
            body: JSON.stringify(raw),
        });
        state.currentKey = "custom";
        const word = validated.default_input || "";
        $("inputWord").value = word;
        updateSampleSelect([word], word);
        await initTapeWithProgram(
            validated,
            word,
            `Загружена программа «${validated.name}».`
        );
        await apiRequest("/api/logs", {
            method: "POST",
            body: JSON.stringify({
                action: "json_imported",
                details: `Импорт программы «${validated.name}» (${validated.rules.length} правил)`,
            }),
        }).catch(() => {});
    } catch (err) {
        showFeedback("simFeedback", `Ошибка импорта: ${err.message}`, "error");
    } finally {
        $("jsonFileInput").value = "";
    }
}

function exportJsonFile() {
    if (!state.currentProgram) return;
    const blob = new Blob([JSON.stringify(state.currentProgram, null, 2)], {
        type: "application/json;charset=utf-8",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${state.currentKey.replace(":", "_")}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

function renderComplexityChart() {
    const selected = $("complexityAlgoCombo").value || "all";
    const seriesList =
        selected === "all"
            ? state.complexitySeries
            : state.complexitySeries.filter((s) => s.key === selected);

    if (!seriesList.length) return;
    const labels = seriesList[0].points.map((pt) => pt.n);
    const datasets = seriesList.map((s, idx) => ({
        label: s.title,
        data: s.points.map((pt) => pt.steps),
        borderColor: CHART_COLORS[idx % CHART_COLORS.length],
        backgroundColor: CHART_COLORS[idx % CHART_COLORS.length],
        tension: 0.1,
        borderWidth: 2,
        pointRadius: 4,
    }));

    if (state.complexityChart) {
        state.complexityChart.destroy();
    }
    const ctx = $("complexityChart").getContext("2d");
    if (window.Chart) {
        state.complexityChart = new window.Chart(ctx, {
            type: "line",
            data: { labels, datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: "Зависимость числа тактов МТ от длины входного слова n",
                        color: "#1f2937",
                        font: { size: 13, weight: "600" },
                    },
                    legend: {
                        position: "top",
                        align: "start",
                        labels: { boxWidth: 16, color: "#1f2937" },
                    },
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: "rgba(203, 213, 225, 0.45)" },
                        ticks: { color: "#64748b" },
                        title: { display: true, text: "Число шагов T(n)", color: "#64748b" },
                    },
                    x: {
                        grid: { color: "rgba(203, 213, 225, 0.45)" },
                        ticks: { color: "#64748b" },
                        title: { display: true, text: "Размер входа n (символов)", color: "#64748b" },
                    },
                },
            },
        });
    }
}

async function loadComplexity() {
    try {
        const report = await apiRequest("/api/complexity");
        state.complexitySeries = report.series || [];
        renderComplexityChart();
    } catch (err) {
        showFeedback("simFeedback", `Ошибка расчёта графика: ${err.message}`, "error");
    }
}

async function refreshDatabaseTab() {
    try {
        const q = $("bookmarkSearchInput").value.trim();
        const queryStr = q ? `?q=${encodeURIComponent(q)}` : "";

        const [bookmarks, logs] = await Promise.all([
            apiRequest(`/api/bookmarks${queryStr}`),
            apiRequest("/api/logs?limit=120"),
        ]);
        state.bookmarks = bookmarks;

        const bmBody = $("bookmarksTableBody");
        if (!bookmarks.length) {
            bmBody.innerHTML = '<tr><td colspan="7" class="empty-cell">Сохранённых меток нет.</td></tr>';
            state.selectedBookmarkId = null;
        } else {
            if (!bookmarks.some((b) => b.bookmark_id === state.selectedBookmarkId)) {
                state.selectedBookmarkId = bookmarks[0].bookmark_id;
            }
            bmBody.innerHTML = bookmarks
                .map((bm) => {
                    const selected = bm.bookmark_id === state.selectedBookmarkId ? "is-selected" : "";
                    return `
                        <tr class="${selected}" data-id="${bm.bookmark_id}">
                            <td>${bm.bookmark_id}</td>
                            <td>${escapeHtml(bm.label)}</td>
                            <td>${escapeHtml(bm.algorithm_name)}</td>
                            <td>${escapeHtml(bm.input_word || "_")} → ${escapeHtml(bm.output_word || "_")}</td>
                            <td>${bm.steps}</td>
                            <td>${escapeHtml(bm.notes)}</td>
                            <td>${escapeHtml(bm.created_at)}</td>
                        </tr>`;
                })
                .join("");

            bmBody.querySelectorAll("tr[data-id]").forEach((row) => {
                row.addEventListener("click", () => {
                    state.selectedBookmarkId = Number(row.dataset.id);
                    bmBody.querySelectorAll("tr").forEach((r) => r.classList.remove("is-selected"));
                    row.classList.add("is-selected");
                });
                row.addEventListener("dblclick", () => {
                    state.selectedBookmarkId = Number(row.dataset.id);
                    loadSelectedBookmarkIntoSimulator();
                });
            });
        }

        const logsBody = $("logsTableBody");
        if (!logs.length) {
            logsBody.innerHTML = '<tr><td colspan="4" class="empty-cell">Журнал пуст.</td></tr>';
        } else {
            logsBody.innerHTML = logs
                .map(
                    (entry) => `
                    <tr>
                        <td>${entry.log_id}</td>
                        <td>${escapeHtml(entry.action)}</td>
                        <td>${escapeHtml(entry.created_at)}</td>
                        <td>${escapeHtml(entry.details)}</td>
                    </tr>`
                )
                .join("");
        }
    } catch (err) {
        showFeedback("dbFeedback", `Ошибка БД: ${err.message}`, "error");
    }
}

async function saveCurrentBookmark(customLabel = null, customNotes = null) {
    if (!state.currentProgram || !state.snapshot) return;
    const rawLabel = customLabel !== null ? customLabel : $("bookmarkLabelInput").value.trim();
    const rawNotes = customNotes !== null ? customNotes : $("bookmarkNotesInput").value.trim();

    let label = rawLabel;
    if (!label) {
        const wordLabel = state.initialInput || "λ";
        label = `${state.currentProgram.name} (${wordLabel})`;
    }

    try {
        const created = await apiRequest("/api/bookmarks", {
            method: "POST",
            body: JSON.stringify({
                label,
                algorithm_name: state.currentProgram.name,
                preset_key: state.currentKey,
                program_json: JSON.stringify(state.currentProgram),
                input_word: state.initialInput,
                output_word: state.snapshot.tape_content,
                steps: state.snapshot.step_count,
                head_span: state.snapshot.head_span,
                final_state: state.snapshot.state,
                notes: rawNotes,
            }),
        });
        $("bookmarkLabelInput").value = "";
        $("bookmarkNotesInput").value = "";
        state.selectedBookmarkId = created.bookmark_id;
        showFeedback("simFeedback", `Метка #${created.bookmark_id} «${created.label}» сохранена в БД.`, "success");
        showFeedback("dbFeedback", `Метка #${created.bookmark_id} «${created.label}» сохранена в БД.`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showFeedback("simFeedback", err.message, "error");
        showFeedback("dbFeedback", err.message, "error");
    }
}

async function loadSelectedBookmarkIntoSimulator() {
    const bm = state.bookmarks.find((item) => item.bookmark_id === state.selectedBookmarkId);
    if (!bm) {
        showFeedback("dbFeedback", "Выберите метку в таблице выше.", "error");
        return;
    }
    try {
        stopAutoplay();
        const prog = JSON.parse(bm.program_json);
        const resp = await apiRequest("/api/simulate/run", {
            method: "POST",
            body: JSON.stringify({
                program: prog,
                input_word: bm.input_word,
                target_steps: bm.steps,
                max_steps: Math.max(100000, bm.steps + 100),
            }),
        });

        state.currentKey = bm.preset_key || "custom";
        if (state.catalog.has(state.currentKey)) {
            $("algoSelect").value = state.currentKey;
            updateSampleSelect(state.catalog.get(state.currentKey).sample_inputs, bm.input_word);
        } else {
            updateSampleSelect([bm.input_word], bm.input_word);
        }
        $("inputWord").value = bm.input_word;
        state.currentProgram = prog;
        state.initialInput = bm.input_word;
        state.snapshot = resp.snapshot;
        state.trace = resp.trace || [];
        state.history = [];
        state.minHead = Math.min(0, resp.snapshot.head_pos);
        state.maxHead = Math.max(0, bm.input_word.length - 1, resp.snapshot.head_pos);
        state.viewCenter = resp.snapshot.head_pos;

        renderRulesTable();
        renderTapeAndStatus();
        renderTraceTable();
        switchTab("simulator");
        showFeedback(
            "simFeedback",
            `Загружена метка из БД: «${bm.label}» (шаг ${resp.snapshot.step_count}).`,
            "success"
        );
    } catch (err) {
        showFeedback("dbFeedback", `Не удалось загрузить метку: ${err.message}`, "error");
    }
}

async function deleteSelectedBookmark() {
    if (!state.selectedBookmarkId) {
        showFeedback("dbFeedback", "Выберите метку для удаления.", "error");
        return;
    }
    try {
        await apiRequest(`/api/bookmarks/${state.selectedBookmarkId}`, { method: "DELETE" });
        showFeedback("dbFeedback", `Метка #${state.selectedBookmarkId} удалена.`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showFeedback("dbFeedback", err.message, "error");
    }
}

async function deleteLastBookmark() {
    try {
        const removed = await apiRequest("/api/bookmarks/last", { method: "DELETE" });
        showFeedback("dbFeedback", `Удалена последняя метка #${removed.bookmark_id} «${removed.label}».`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showFeedback("dbFeedback", err.message, "error");
    }
}

function wireEvents() {
    document.querySelectorAll(".tab-item").forEach((btn) => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    $("algoSelect").addEventListener("change", (e) => selectCatalogItem(e.target.value));
    $("sampleSelect").addEventListener("change", (e) => {
        $("inputWord").value = e.target.value;
        applyInputWord();
    });
    $("applyInputBtn").addEventListener("click", applyInputWord);
    $("inputWord").addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            applyInputWord();
        }
    });

    $("algoInfoBtn").addEventListener("click", () => {
        const prog = state.currentProgram;
        if (!prog) return;
        const catalogItem = state.catalog.get(state.currentKey);
        const alpha = (prog.input_alphabet || []).join(", ") || "любые";
        const extra =
            catalogItem && catalogItem.source === "builtin"
                ? `<p><b>Кратко:</b> ${escapeHtml(catalogItem.short_description)}</p>
                   <p><b>Оценка сложности:</b> ${escapeHtml(catalogItem.expected_complexity)}</p>`
                : "";
        openModal(
            `Справка: ${prog.name}`,
            `
            <p><b>${escapeHtml(prog.name)}</b></p>
            <p>${escapeHtml(prog.description || "Пользовательская таблица переходов.")}</p>
            ${extra}
            <p><b>Входной алфавит Σ:</b> {${escapeHtml(alpha)}}</p>
            <p><b>Количество правил δ:</b> ${prog.rules.length}</p>
            `
        );
    });

    $("helpButton").addEventListener("click", () => {
        openModal(
            "Краткая справка",
            `
            <p><b>Симулятор Машины Тьюринга</b></p>
            <ul>
                <li>Выберите один из готовых алгоритмов или отредактируйте таблицу переходов δ(q, s).</li>
                <li>Укажите входное слово на ленте и нажмите <b>Загрузить на ленту</b>.</li>
                <li>Используйте <b>Вперёд</b>, <b>Назад</b>, <b>Автопуск</b> или <b>Выполнить до конца</b>.</li>
                <li>На вкладке <b>Метки и журнал (БД)</b> можно сохранять метки состояния в БД (PostgreSQL / SQLite), загружать их на ленту, выполнять последнее удаление и просматривать журнал действий.</li>
                <li>На вкладке <b>Трассировка и сложность</b> доступны журнал конфигураций и график T(n).</li>
            </ul>
            `
        );
    });

    $("aboutButton").addEventListener("click", () => {
        openModal(
            "О программе",
            `
            <p><b>Симулятор Машины Тьюринга</b></p>
            <p>Веб-интерфейс и REST API на базе FastAPI, единое ядро выполнения на Python и хранилище меток PostgreSQL / SQLite.</p>
            `
        );
    });

    $("infoModalClose").addEventListener("click", closeModal);
    $("infoModalOk").addEventListener("click", closeModal);
    $("infoModal").addEventListener("click", (e) => {
        if (e.target === $("infoModal")) closeModal();
    });

    $("importJsonBtn").addEventListener("click", () => $("jsonFileInput").click());
    $("jsonFileInput").addEventListener("change", (e) => importJsonFile(e.target.files?.[0]));
    $("exportJsonBtn").addEventListener("click", exportJsonFile);

    $("viewLeftBtn").addEventListener("click", () => {
        state.viewCenter -= 3;
        renderTapeAndStatus();
    });
    $("viewRightBtn").addEventListener("click", () => {
        state.viewCenter += 3;
        renderTapeAndStatus();
    });
    $("viewCenterBtn").addEventListener("click", () => {
        if (state.snapshot) {
            state.viewCenter = state.snapshot.head_pos;
            renderTapeAndStatus();
        }
    });

    $("stepBtn").addEventListener("click", stepForward);
    $("backBtn").addEventListener("click", stepBackward);
    $("playBtn").addEventListener("click", toggleAutoplay);
    $("runAllBtn").addEventListener("click", runToEnd);
    $("resetBtn").addEventListener("click", applyInputWord);

    $("speedSlider").addEventListener("input", (e) => {
        $("speedValueLabel").textContent = `${e.target.value} мс`;
    });

    $("selectAllRules").addEventListener("change", (e) => {
        $("rulesTableBody").querySelectorAll(".rule-row-check").forEach((cb) => {
            cb.checked = e.target.checked;
        });
    });

    $("addRuleBtn").addEventListener("click", () => {
        if (!state.currentProgram) return;
        state.currentProgram.rules = collectRulesFromTable();
        state.currentProgram.rules.push({
            state: "q0",
            read: "_",
            write: "_",
            direction: "N",
            next_state: "qf",
            comment: "",
        });
        renderRulesTable();
    });

    $("delRuleBtn").addEventListener("click", () => {
        if (!state.currentProgram) return;
        const currentRules = collectRulesFromTable();
        const checked = new Set(
            Array.from($("rulesTableBody").querySelectorAll(".rule-row-check:checked")).map((cb) =>
                Number(cb.dataset.idx)
            )
        );
        if (!checked.size) return;
        state.currentProgram.rules = currentRules.filter((_, idx) => !checked.has(idx));
        renderRulesTable();
    });

    $("applyRulesBtn").addEventListener("click", applyEditedRules);
    $("complexityAlgoCombo").addEventListener("change", () => {
        if (state.complexitySeries.length) {
            renderComplexityChart();
        } else {
            loadComplexity();
        }
    });
    $("recalcComplexityBtn").addEventListener("click", loadComplexity);

    $("quickSaveBtn").addEventListener("click", () => saveCurrentBookmark("", ""));
    $("saveBookmarkForm").addEventListener("submit", (e) => {
        e.preventDefault();
        saveCurrentBookmark();
    });
    $("bookmarkSearchInput").addEventListener("input", refreshDatabaseTab);
    $("loadBookmarkBtn").addEventListener("click", loadSelectedBookmarkIntoSimulator);
    $("deleteBookmarkBtn").addEventListener("click", deleteSelectedBookmark);
    $("deleteLastBookmarkBtn").addEventListener("click", deleteLastBookmark);
    $("refreshDbBtn").addEventListener("click", refreshDatabaseTab);
}

async function bootstrap() {
    wireEvents();
    try {
        const [health, catalog] = await Promise.all([
            apiRequest("/health"),
            apiRequest("/api/presets"),
        ]);

        const badge = $("dbBackendBadge");
        if (health.backend === "postgres") {
            badge.textContent = "БД: PostgreSQL (Docker)";
            badge.classList.add("is-postgres");
        } else {
            badge.textContent = "БД: SQLite (локально)";
            badge.classList.remove("is-postgres");
        }

        const sel = $("algoSelect");
        sel.innerHTML = "";
        const chartSel = $("complexityAlgoCombo");
        chartSel.innerHTML = '<option value="all">Все алгоритмы (параллельный расчёт)</option>';

        (catalog.presets || []).forEach((item) => {
            state.catalog.set(item.key, item);
            state.builtinKeys.push(item.key);

            const opt = document.createElement("option");
            opt.value = item.key;
            opt.textContent = item.title;
            sel.appendChild(opt);

            const chartOpt = document.createElement("option");
            chartOpt.value = item.key;
            chartOpt.textContent = item.title;
            chartSel.appendChild(chartOpt);
        });

        if ((catalog.examples || []).length) {
            catalog.examples.forEach((item) => {
                state.catalog.set(item.key, item);
                const opt = document.createElement("option");
                opt.value = item.key;
                opt.textContent = item.title;
                sel.appendChild(opt);
            });
        }

        const firstKey = catalog.presets?.[0]?.key || catalog.examples?.[0]?.key;
        if (firstKey) {
            sel.value = firstKey;
            await selectCatalogItem(firstKey);
        }
        await refreshDatabaseTab();
    } catch (err) {
        showFeedback("simFeedback", `Ошибка инициализации веб-интерфейса: ${err.message}`, "error");
    }
}

document.addEventListener("DOMContentLoaded", bootstrap);
