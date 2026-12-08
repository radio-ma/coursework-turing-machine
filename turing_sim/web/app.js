"use strict";

const STATUS_LABELS = {
    ready: { text: "Готова к запуску", cls: "badge badge-soft" },
    running: { text: "Выполняется", cls: "badge badge-soft" },
    halted: { text: "Остановлена (успешно)", cls: "badge badge-success" },
    error: { text: "Ошибка выполнения", cls: "badge badge-error" },
};

const CHART_COLORS = [
    "#4a6fa5",
    "#3e8e68",
    "#c25555",
    "#b07d32",
    "#6b5b95",
];

const state = {
    catalog: new Map(),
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

function showBanner(elementId, message, kind = "normal") {
    const el = $(elementId);
    if (!el) return;
    if (!message) {
        el.hidden = true;
        el.textContent = "";
        el.className = "feedback-banner";
        return;
    }
    el.hidden = false;
    el.textContent = message;
    el.className = "feedback-banner";
    if (kind === "success") el.classList.add("is-success");
    if (kind === "error") el.classList.add("is-error");
}

function switchTab(tabName) {
    document.querySelectorAll(".nav-tab").forEach((btn) => {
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

function renderTapeAndStatus() {
    const snap = state.snapshot;
    if (!snap || !state.currentProgram) return;

    $("stateBadge").textContent = snap.state;
    $("stepsBadge").textContent = String(snap.step_count);
    $("headBadge").textContent = String(snap.head_pos);
    $("spanBadge").textContent = String(snap.head_span);

    const statusInfo = STATUS_LABELS[snap.status] || STATUS_LABELS.ready;
    const statusBadge = $("statusBadge");
    statusBadge.textContent = statusInfo.text;
    statusBadge.className = statusInfo.cls;

    $("lastTransitionCode").textContent = snap.last_transition || "—";
    $("tapePreviewCode").textContent = snap.tape_content || state.currentProgram.blank || "_";

    const strip = $("tapeStrip");
    strip.innerHTML = "";
    const blank = state.currentProgram.blank || "_";
    const radius = 7;
    const start = state.viewCenter - radius;
    const end = state.viewCenter + radius;

    for (let pos = start; pos <= end; pos += 1) {
        const rawSym = snap.cells[String(pos)];
        const sym = rawSym !== undefined ? rawSym : blank;
        const isHead = pos === snap.head_pos;

        const wrap = document.createElement("div");
        wrap.className = "tape-cell-wrap";

        const marker = document.createElement("div");
        marker.className = "tape-head-marker";
        marker.textContent = isHead ? `▼ ${snap.state}` : "";

        const cell = document.createElement("div");
        cell.className = "tape-cell";
        if (sym === blank) cell.classList.add("is-blank");
        if (isHead) cell.classList.add("is-head");
        cell.textContent = sym;

        const indexLbl = document.createElement("div");
        indexLbl.className = "tape-index";
        indexLbl.textContent = String(pos);

        wrap.append(marker, cell, indexLbl);
        strip.appendChild(wrap);
    }

    $("backBtn").disabled = state.history.length === 0;
    highlightActiveRuleRow();
}

function renderTraceTable() {
    const tbody = $("traceTableBody");
    $("traceSummaryLabel").textContent = `Выполнено шагов: ${state.trace.length}`;
    if (!state.trace.length) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-cell">Выполните один или несколько шагов симуляции.</td></tr>';
        return;
    }
    tbody.innerHTML = state.trace
        .map(
            (st) => `
            <tr>
                <td>${st.step_number}</td>
                <td><code>${escapeHtml(st.transition_text)}</code></td>
                <td>${st.head_before} → ${st.head_after}</td>
                <td><code>${escapeHtml(st.tape_preview)}</code></td>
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
    $("programDesc").textContent = program.description || program.name;
    renderRulesTable();
    renderTapeAndStatus();
    renderTraceTable();
    showBanner("simFeedback", bannerMsg, bannerMsg ? "success" : "normal");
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
        showBanner("simFeedback", err.message, "error");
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
        showBanner("simFeedback", err.message, "error");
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
        showBanner("simFeedback", err.message, "error");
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
            showBanner("simFeedback", resp.error, "error");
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
            showBanner(
                "simFeedback",
                `Выполнение завершено за ${state.snapshot.step_count} шагов. Итог: «${state.snapshot.tape_content || state.currentProgram.blank}».`,
                "success"
            );
            return false;
        }
        return true;
    } catch (err) {
        stopAutoplay();
        showBanner("simFeedback", err.message, "error");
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
    showBanner("simFeedback", "Выполнен откат на 1 шаг назад.");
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
            showBanner("simFeedback", resp.error, "error");
        } else {
            showBanner(
                "simFeedback",
                `Выполнено за ${resp.snapshot.step_count} шагов. Итог: «${resp.snapshot.tape_content || state.currentProgram.blank}».`,
                "success"
            );
        }
    } catch (err) {
        showBanner("simFeedback", err.message, "error");
    }
}

function scheduleNextAutoplayTick() {
    if (!state.autoplayActive) return;
    const delay = Number($("speedSlider").value) || 240;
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
            `Импортирована программа «${validated.name}» (${validated.rules.length} правил).`
        );
        await apiRequest("/api/logs", {
            method: "POST",
            body: JSON.stringify({
                action: "json_imported",
                details: `Веб-импорт программы «${validated.name}» (${validated.rules.length} правил)`,
            }),
        }).catch(() => {});
    } catch (err) {
        showBanner("simFeedback", `Ошибка импорта JSON: ${err.message}`, "error");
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

async function loadComplexity() {
    const summaryEl = $("complexitySummaryList");
    summaryEl.innerHTML = '<div class="complexity-item">Вычисление кривых трудоёмкости...</div>';
    try {
        const report = await apiRequest("/api/complexity");
        const labels = report.series[0]?.points.map((pt) => `n=${pt.n}`) || [];
        const datasets = report.series.map((s, idx) => ({
            label: s.title,
            data: s.points.map((pt) => pt.steps),
            borderColor: CHART_COLORS[idx % CHART_COLORS.length],
            backgroundColor: CHART_COLORS[idx % CHART_COLORS.length],
            tension: 0.25,
            borderWidth: 2,
            pointRadius: 3,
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
                        legend: { position: "bottom" },
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: { display: true, text: "Число шагов T(n)" },
                        },
                        x: {
                            title: { display: true, text: "Длина входного слова n" },
                        },
                    },
                },
            });
        }

        summaryEl.innerHTML = report.series
            .map(
                (s) =>
                    `<div class="complexity-item"><strong>${escapeHtml(s.title)}</strong><br><span class="muted">${escapeHtml(s.expected_complexity)}</span></div>`
            )
            .join("");
    } catch (err) {
        summaryEl.innerHTML = `<div class="complexity-item">Ошибка расчёта: ${escapeHtml(err.message)}</div>`;
    }
}

async function refreshDatabaseTab() {
    try {
        const algo = $("bookmarkAlgoFilter").value;
        const q = $("bookmarkSearchInput").value.trim();
        const params = new URLSearchParams();
        if (algo && algo !== "Все алгоритмы") params.set("algo", algo);
        if (q) params.set("q", q);
        const queryStr = params.toString() ? `?${params.toString()}` : "";

        const [bookmarks, logs] = await Promise.all([
            apiRequest(`/api/bookmarks${queryStr}`),
            apiRequest("/api/logs?limit=120"),
        ]);
        state.bookmarks = bookmarks;

        // Обновляем фильтр алгоритмов по всем доступным в каталоге + текущим меткам
        const filterSel = $("bookmarkAlgoFilter");
        const prevFilter = filterSel.value;
        const algoNames = new Set();
        state.catalog.forEach((item) => algoNames.add(item.title));
        bookmarks.forEach((b) => algoNames.add(b.algorithm_name));
        filterSel.innerHTML = '<option value="Все алгоритмы">Все алгоритмы</option>';
        Array.from(algoNames).forEach((name) => {
            const opt = document.createElement("option");
            opt.value = name;
            opt.textContent = name;
            if (name === prevFilter) opt.selected = true;
            filterSel.appendChild(opt);
        });

        const bmBody = $("bookmarksTableBody");
        if (!bookmarks.length) {
            bmBody.innerHTML = '<tr><td colspan="7" class="empty-cell">Сохранённых меток не найдено.</td></tr>';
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
                            <td><strong>${escapeHtml(bm.label)}</strong></td>
                            <td>${escapeHtml(bm.notes || "—")}</td>
                            <td>${escapeHtml(bm.algorithm_name)}</td>
                            <td><code>${escapeHtml(bm.input_word || "_")} → ${escapeHtml(bm.output_word || "_")}</code></td>
                            <td>${bm.steps}</td>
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
            });
        }

        const logsBody = $("logsTableBody");
        if (!logs.length) {
            logsBody.innerHTML = '<tr><td colspan="4" class="empty-cell">Журнал действий пуст.</td></tr>';
        } else {
            logsBody.innerHTML = logs
                .map(
                    (entry) => `
                    <tr>
                        <td>${entry.log_id}</td>
                        <td>${escapeHtml(entry.created_at)}</td>
                        <td><code>${escapeHtml(entry.action)}</code></td>
                        <td>${escapeHtml(entry.details)}</td>
                    </tr>`
                )
                .join("");
        }
    } catch (err) {
        showBanner("dbFeedback", `Ошибка БД: ${err.message}`, "error");
    }
}

async function saveCurrentBookmark(customLabel = null, customNotes = null) {
    if (!state.currentProgram || !state.snapshot) return;
    const rawLabel = customLabel !== null ? customLabel : $("bookmarkLabelInput").value.trim();
    const rawNotes = customNotes !== null ? customNotes : $("bookmarkNotesInput").value.trim();

    let label = rawLabel;
    if (!label) {
        const wordLabel = state.initialInput || "λ";
        label = `${state.currentProgram.name} (${wordLabel}) [шаг ${state.snapshot.step_count}]`;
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
        showBanner("simFeedback", `Метка #${created.bookmark_id} «${created.label}» сохранена в БД.`, "success");
        showBanner("dbFeedback", `Метка #${created.bookmark_id} «${created.label}» сохранена в БД.`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showBanner("simFeedback", err.message, "error");
        showBanner("dbFeedback", err.message, "error");
    }
}

async function loadSelectedBookmarkIntoSimulator() {
    const bm = state.bookmarks.find((item) => item.bookmark_id === state.selectedBookmarkId);
    if (!bm) {
        showBanner("dbFeedback", "Выберите метку в таблице выше.", "error");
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
        $("programDesc").textContent = prog.description || prog.name;

        renderRulesTable();
        renderTapeAndStatus();
        renderTraceTable();
        switchTab("simulator");
        showBanner(
            "simFeedback",
            `Загружена метка «${bm.label}» (шаг ${resp.snapshot.step_count}).`,
            "success"
        );
    } catch (err) {
        showBanner("dbFeedback", `Не удалось загрузить метку: ${err.message}`, "error");
    }
}

async function deleteSelectedBookmark() {
    if (!state.selectedBookmarkId) {
        showBanner("dbFeedback", "Выберите метку для удаления.", "error");
        return;
    }
    try {
        await apiRequest(`/api/bookmarks/${state.selectedBookmarkId}`, { method: "DELETE" });
        showBanner("dbFeedback", `Метка #${state.selectedBookmarkId} удалена.`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showBanner("dbFeedback", err.message, "error");
    }
}

async function deleteLastBookmark() {
    try {
        const removed = await apiRequest("/api/bookmarks/last", { method: "DELETE" });
        showBanner("dbFeedback", `Удалена последняя метка #${removed.bookmark_id} «${removed.label}».`, "success");
        await refreshDatabaseTab();
    } catch (err) {
        showBanner("dbFeedback", err.message, "error");
    }
}

function wireEvents() {
    document.querySelectorAll(".nav-tab").forEach((btn) => {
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
        const alpha = (prog.input_alphabet || []).join(", ") || "любые символы";
        const extra = catalogItem
            ? `<p><strong>Оценка сложности:</strong> ${escapeHtml(catalogItem.expected_complexity)}</p>`
            : "";
        openModal(
            `Справка: ${prog.name}`,
            `
            <p>${escapeHtml(prog.description || "Пользовательская таблица переходов.")}</p>
            ${extra}
            <p><strong>Входной алфавит Σ:</strong> {${escapeHtml(alpha)}}</p>
            <p><strong>Пустой символ:</strong> <code>${escapeHtml(prog.blank)}</code>, <strong>число правил δ:</strong> ${prog.rules.length}</p>
            `
        );
    });

    $("helpButton").addEventListener("click", () => {
        openModal(
            "Краткая справка по веб-симулятору МТ",
            `
            <ul>
                <li>Выберите готовый алгоритм или внешний пример из <code>examples/*.json</code> в верхнем списке, либо загрузите свой JSON кнопкой <strong>Импорт JSON</strong>.</li>
                <li>Укажите входное слово и нажмите <strong>Загрузить на ленту</strong>.</li>
                <li>Управляйте выполнением пошагово (<strong>Вперёд →</strong>, <strong>← Назад</strong>), в авторежиме (<strong>Автопуск</strong>) или сразу до остановки (<strong>До конца</strong>).</li>
                <li>Во вкладке <strong>Трассировка и сложность</strong> отображаются журнал конфигураций и сравнительный график <code>T(n)</code>.</li>
                <li>Во вкладке <strong>Метки и журнал (БД)</strong> можно сохранять состояние (включая номер шага и комментарий) и восстанавливать его обратно на ленту.</li>
            </ul>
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
    $("recalcComplexityBtn").addEventListener("click", loadComplexity);

    $("quickSaveBtn").addEventListener("click", () => saveCurrentBookmark("", ""));
    $("saveBookmarkForm").addEventListener("submit", (e) => {
        e.preventDefault();
        saveCurrentBookmark();
    });
    $("bookmarkSearchInput").addEventListener("input", refreshDatabaseTab);
    $("bookmarkAlgoFilter").addEventListener("change", refreshDatabaseTab);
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
        $("dbBackendBadge").textContent = `БД: ${String(health.backend || "sqlite").toUpperCase()}`;

        const sel = $("algoSelect");
        sel.innerHTML = "";

        const builtinGroup = document.createElement("optgroup");
        builtinGroup.label = "Встроенные алгоритмы";
        (catalog.presets || []).forEach((item) => {
            state.catalog.set(item.key, item);
            const opt = document.createElement("option");
            opt.value = item.key;
            opt.textContent = item.title;
            builtinGroup.appendChild(opt);
        });
        sel.appendChild(builtinGroup);

        if ((catalog.examples || []).length) {
            const exGroup = document.createElement("optgroup");
            exGroup.label = "Примеры из файла (examples/*.json)";
            catalog.examples.forEach((item) => {
                state.catalog.set(item.key, item);
                const opt = document.createElement("option");
                opt.value = item.key;
                opt.textContent = item.title;
                exGroup.appendChild(opt);
            });
            sel.appendChild(exGroup);
        }

        const firstKey = catalog.presets?.[0]?.key || catalog.examples?.[0]?.key;
        if (firstKey) {
            sel.value = firstKey;
            await selectCatalogItem(firstKey);
        }
        await refreshDatabaseTab();
    } catch (err) {
        showBanner("simFeedback", `Ошибка инициализации веб-интерфейса: ${err.message}`, "error");
    }
}

document.addEventListener("DOMContentLoaded", bootstrap);
