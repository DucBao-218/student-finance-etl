"use strict";

const $ = (selector) => document.querySelector(selector);
const readStorage = (key) => {
  try { return localStorage.getItem(key); } catch { return null; }
};
const writeStorage = (key, value) => {
  try { localStorage.setItem(key, value); } catch { /* The page still works without saved browser state. */ }
};
const state = {
  uploadId: readStorage("etlUploadId"),
  selectedRun: readStorage("etlSelectedRunId"),
  busy: false,
  polling: false,
  evidenceRows: [],
  runs: [],
  uploading: false,
};
const labels = {
  queued: "Chờ xử lý", running: "Đang chạy", completed: "Hoàn tất",
  failed: "Thất bại", interrupted: "Bị gián đoạn",
};
const actionLabels = {
  inserted: "Đã thêm", updated: "Đã cập nhật", version_only: "Chỉ cập nhật phiên bản",
  unchanged: "Không đổi", stale: "Nguồn cũ hơn · giữ nguyên đích",
  conflict: "Xung đột · giữ nguyên đích", rejected: "Bị loại khi nạp",
};
const sourceLabels = { students: "CSV sinh viên", payments: "MySQL thanh toán" };
const actionColumns = [["entity", "Thực thể"], ["business_key", "Khóa nghiệp vụ"], ["action_label", "Kết quả nạp"]];
const rejectionColumns = [
  ["source", "Nguồn"], ["source_row", "Dòng / ID"], ["error_code", "Mã lỗi"],
  ["reason", "Lý do"], ["raw_data", "Dữ liệu gốc"],
];

const stepLabels = { queued: "Chờ xử lý", extract: "Đọc nguồn", transform: "Chuẩn hóa", load: "Nạp dữ liệu", completed: "Hoàn tất" };
const fieldLabels = { student_code: "Mã sinh viên", full_name: "Họ tên", birth_date: "Ngày sinh", email: "Email", updated_at: "Phiên bản nguồn", source_updated_at: "Phiên bản nguồn", payment_id: "Mã giao dịch", amount: "Số tiền", payment_date: "Ngày thanh toán" };

function icon(name) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  for (const [key, value] of Object.entries({ class: "icon", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "1.7", "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" })) element.setAttribute(key, value);
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", `/static/icons.svg#${name}`);
  element.append(use);
  return element;
}

function badge(text, kind = "muted-badge") {
  const element = document.createElement("span");
  element.className = `badge ${kind}`;
  element.textContent = text;
  return element;
}

function formatMoney(value) {
  const match = /^(-?)(\d+)(?:\.(\d+))?$/.exec(String(value));
  if (!match) return String(value);
  const whole = new Intl.NumberFormat("vi-VN").format(BigInt(match[2]));
  const fraction = (match[3] || "").padEnd(2, "0").slice(0, 2);
  const parts = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND", minimumFractionDigits: 2 }).formatToParts(0);
  return (match[1] || "") + parts.map(part => part.type === "integer" ? whole : part.type === "fraction" ? fraction : part.value).join("");
}

function setButtonLoading(button, busy, text) {
  button.classList.toggle("is-loading", busy);
  button.setAttribute("aria-busy", String(busy));
  button.disabled = busy;
  if (text) button.querySelector(".button-label").textContent = text;
}

function applyView() {
  const requested = window.location.hash.slice(1) || "overview";
  if (requested === "main-content") return;
  const key = ["overview", "results", "target"].includes(requested) ? requested : "overview";
  document.querySelectorAll("[data-view]").forEach(element => { element.hidden = element.dataset.view !== key; });
  document.querySelectorAll("[data-view-link]").forEach(element => {
    if (element.dataset.viewLink === key) element.setAttribute("aria-current", "page");
    else element.removeAttribute("aria-current");
  });
  $("#page-location").textContent = { overview: "Đồng bộ dữ liệu", results: "Lịch sử & đối soát", target: "Dữ liệu tổng hợp" }[key];
  document.title = `${$("#page-location").textContent} · Student Finance`;
}

function resultTab(key, focus = false) {
  document.querySelectorAll("[data-result-tab]").forEach(button => {
    const selected = button.dataset.resultTab === key;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
    document.getElementById(button.getAttribute("aria-controls")).hidden = !selected;
    if (selected && focus) button.focus();
  });
}

function renderRecordFields(selector, record, empty, original = null) {
  const host = $(selector);
  host.replaceChildren();
  if (!record) {
    const message = document.createElement("p");
    message.className = "field-empty";
    message.textContent = empty;
    host.append(message);
    return;
  }
  for (const [key, value] of Object.entries(record)) {
    const row = document.createElement("div");
    const label = document.createElement("dt");
    const content = document.createElement("dd");
    label.textContent = fieldLabels[key] || key;
    label.title = key;
    content.textContent = value === null || value === "" ? "(trống)" : String(value);
    if (original && key in original && String(original[key]) !== String(value)) {
      row.className = "changed";
      content.title = "Giá trị đã được chuẩn hóa so với nguồn";
    }
    row.append(label, content);
    host.append(row);
  }
}

async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, options);
  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("json") ? await response.json() : null;
  if (!response.ok) {
    const detail = body?.detail;
    const message = typeof detail === "string"
      ? detail
      : Array.isArray(detail) ? detail.map((item) => item.msg || item.detail || "Dữ liệu không hợp lệ.").join(" · ")
        : "Yêu cầu không hợp lệ.";
    throw new Error(message);
  }
  return body;
}

function artifactPath(runId, name) {
  const safeName = name.split("/").map(encodeURIComponent).join("/");
  return `/runs/${encodeURIComponent(runId)}/artifacts/${safeName}`;
}

function notice(message, kind = "success") {
  const element = $("#notice");
  element.hidden = false;
  $("#notice-message").textContent = message;
  element.dataset.runId = "";
  element.classList.toggle("error", kind === "error");
  element.classList.toggle("warning", kind === "warning");
  element.classList.toggle("info", kind === "info");
}

function table(selector, rows, columns) {
  const host = $(selector);
  host.replaceChildren();
  if (!rows.length) {
    const p = document.createElement("p");
    p.className = "empty-text";
    p.textContent = "Chưa có dữ liệu.";
    host.append(p);
    return;
  }
  const element = document.createElement("table");
  const head = element.createTHead().insertRow();
  for (const [, title] of columns) {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = title;
    head.append(th);
  }
  const body = element.createTBody();
  for (const item of rows) {
    const row = body.insertRow();
    if (item._runId) row.setAttribute("aria-selected", String(state.selectedRun === item._runId));
    for (const [key] of columns) {
      const cell = row.insertCell();
      const value = item[key];
      if (value instanceof Node) cell.append(value);
      else if (typeof value === "object" && value !== null) {
        const details = document.createElement("details");
        details.className = "raw-details";
        const summary = document.createElement("summary");
        summary.textContent = "Xem dữ liệu gốc";
        const content = document.createElement("pre");
        content.textContent = JSON.stringify(value, null, 2);
        details.append(summary, content);
        cell.append(details);
      } else if (key === "amount") {
        cell.textContent = formatMoney(value);
        cell.className = "numeric";
      } else if (key === "error_code") {
        const code = document.createElement("span");
        code.className = "error-code";
        code.textContent = String(value);
        cell.append(code);
      } else cell.textContent = String(value ?? "—");
    }
  }
  host.append(element);
}

function runButton() {
  const button = $("#run-button");
  setButtonLoading(button, state.busy, state.busy ? "Đang xử lý…" : "Chạy ETL");
  button.disabled = state.busy || state.uploading || !state.uploadId;
  $("#run-hint").textContent = state.busy ? "Một lượt đang hoạt động. Đợi hoàn tất trước khi chạy tiếp." : state.uploadId ? "CSV đã sẵn sàng. Dữ liệu đích được giữ khi chạy lại." : "Tải lên và kiểm tra CSV để bắt đầu.";
}

function paintSteps(run) {
  const names = ["extract", "transform", "load"];
  const current = names.indexOf(run.current_step);
  document.querySelectorAll("[data-step]").forEach((element, index) => {
    element.classList.remove("active", "done", "failed");
    if (run.status === "completed" || index < current) element.classList.add("done");
    else if (index === current) element.classList.add(["failed", "interrupted"].includes(run.status) ? "failed" : "active");
    if (["failed", "interrupted"].includes(run.status) && index === current) element.classList.add("failed");
    if (index === current) element.setAttribute("aria-current", "step");
    else element.removeAttribute("aria-current");
  });
  const status = labels[run.status] || run.status;
  const warning = run.status === "completed" && run.error
    ? ` · Dữ liệu đã commit; cảnh báo: ${run.error}`
    : run.error ? ` · ${run.error}` : "";
  $("#run-status").textContent = `${status} · ${run.run_id.slice(0, 8)} · ${stepLabels[run.current_step] || run.current_step}${warning}`;
}

async function overview() {
  const data = await api("/overview");
  $("#student-count").textContent = data.students;
  $("#payment-count").textContent = data.payments;
  $("#total-amount").textContent = formatMoney(data.total_amount);
  $("#latest-run").textContent = data.latest_run ? `Lượt gần nhất: ${labels[data.latest_run.status] || data.latest_run.status} · ${new Date(data.latest_run.started_at).toLocaleString("vi-VN")}` : "Chưa có lượt đồng bộ. Bắt đầu bằng việc tải CSV sinh viên.";
}

async function target() {
  const query = $("#student-search").value.trim();
  const [students, payments] = await Promise.all([
    api(`/students?q=${encodeURIComponent(query)}`),
    api(`/payments${query ? `?student_code=${encodeURIComponent(query)}` : ""}`),
  ]);
  if ($("#student-search").value.trim() !== query) return;
  table("#students", students, [["student_code", "Mã sinh viên"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"], ["email", "Email"]]);
  table("#payments", payments, [["payment_id", "Giao dịch"], ["student_code", "Sinh viên"], ["amount", "Số tiền (VND)"], ["payment_date", "Ngày thanh toán"]]);
  $("#students-shown").textContent = `${students.length} dòng đang hiển thị`;
  $("#payments-shown").textContent = `${payments.length} dòng đang hiển thị`;
}

function isPending(run) {
  return ["queued", "running"].includes(run.status) || (run.status === "completed" && !run.artifacts_ready && !run.error);
}

async function history() {
  const runs = await api("/runs");
  state.runs = runs;
  state.busy = runs.some(isPending);
  runButton();
  renderHistory();
  $("#nav-run-count").hidden = !runs.length;
  $("#nav-run-count").textContent = String(runs.length);
  const active = runs.find(isPending);
  if (active) paintSteps(active);
  else if (runs.length && !state.selectedRun) paintSteps(runs[0]);
  return runs;
}

function renderHistory() {
  const query = $("#history-search").value.trim().toLowerCase();
  const status = $("#history-status").value;
  const runs = state.runs.filter(run => (!query || run.run_id.toLowerCase().includes(query)) && (!status || run.status === status));
  $("#history-count").textContent = `${runs.length}/${state.runs.length} lượt đã tải`;
  table("#history", runs.map((run) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "button secondary";
    button.textContent = "Xem";
    button.append(icon("arrow-up-right"));
    button.setAttribute("aria-label", `Xem lượt ${run.run_id}`);
    button.setAttribute("aria-pressed", String(state.selectedRun === run.run_id));
    button.addEventListener("click", () => selectRun(run.run_id).catch((error) => notice(error.message, "error")));
    return {
      _runId: run.run_id, id: run.run_id.slice(0, 8), started: new Date(run.started_at).toLocaleString("vi-VN"),
      status: badge(labels[run.status] || run.status, run.status === "completed" ? "success" : run.status === "failed" ? "danger" : isPending(run) ? "info" : "warning"), rejected: run.stats.rejected ?? "—", button,
    };
  }), [["id", "Mã lượt"], ["started", "Bắt đầu"], ["status", "Trạng thái"], ["rejected", "Bị loại"], ["button", "Chi tiết"]]);
}

function clearSelectedRunData() {
  $("#artifact-links").replaceChildren();
  $("#artifact-preview").hidden = true;
  $("#artifact-preview").textContent = "";
  $("#actions").replaceChildren();
  $("#rejections").replaceChildren();
  $("#lineage-search").value = "";
  $("#lineage-search").disabled = true;
  $("#lineage-record").replaceChildren();
  $("#lineage-record").disabled = true;
  $("#lineage-compare").hidden = true;
  $("#lineage-source").textContent = "";
  $("#lineage-raw").textContent = "";
  $("#lineage-clean").textContent = "";
  $("#lineage-target").textContent = "";
  $("#lineage-outcome").textContent = "";
  state.evidenceRows = [];
  $("#rejection-count").textContent = "—";
  $("#action-count").textContent = "—";
  $("#run-error").hidden = true;
}

function renderArtifacts(runId, artifacts) {
  const links = $("#artifact-links");
  links.replaceChildren();
  for (const name of artifacts) {
    const wrap = document.createElement("span");
    wrap.className = "artifact-item";
    wrap.append(icon("file-json"));
    const path = artifactPath(runId, name);
    const view = document.createElement("button");
    view.type = "button";
    view.textContent = name;
    view.addEventListener("click", async () => {
      try {
        const data = await api(path);
        if (state.selectedRun !== runId) return;
        $("#artifact-preview").hidden = false;
        $("#artifact-preview").textContent = JSON.stringify(data, null, 2);
      } catch (error) { notice(error.message, "error"); }
    });
    const download = document.createElement("a");
    download.href = `/api${path}`;
    download.download = name.split("/").pop();
    download.textContent = "Tải";
    download.setAttribute("aria-label", `Tải ${name}`);
    wrap.append(view, download);
    links.append(wrap);
  }
  if (!artifacts.length) links.textContent = "Lượt này chưa có tệp kết quả.";
}

function targetKey(entity, record) {
  const data = record?.data || {};
  return entity === "students" ? data.student_code : data.payment_id;
}

function buildEvidenceRows(data) {
  const sources = [
    { entity: "students", raw: data.studentsRaw, clean: data.studentsClean, target: data.snapshot.students },
    { entity: "payments", raw: data.paymentsRaw, clean: data.paymentsClean, target: data.snapshot.payments },
  ];
  const rows = [];
  for (const source of sources) {
    const cleanByRow = new Map(source.clean.map((item) => [String(item.source_row), item]));
    const rejectionsByRow = new Map();
    for (const item of data.rejections) {
      if (item.source !== source.entity) continue;
      const key = String(item.source_row);
      if (!rejectionsByRow.has(key)) rejectionsByRow.set(key, []);
      rejectionsByRow.get(key).push(item);
    }
    const actionsByKey = new Map(data.actions
      .filter((item) => item.entity === source.entity)
      .map((item) => [String(item.business_key), item]));
    const keyName = source.entity === "students" ? "student_code" : "payment_id";
    const targetsByKey = new Map(source.target.map((item) => [String(item[keyName]), item]));
    for (const raw of source.raw) {
      const clean = cleanByRow.get(String(raw.source_row)) || null;
      const key = targetKey(source.entity, clean);
      const rejection = rejectionsByRow.get(String(raw.source_row)) || [];
      const action = key ? actionsByKey.get(String(key)) || null : null;
      const targetRecord = key ? targetsByKey.get(String(key)) || null : null;
      const rawKey = source.entity === "students" ? raw.data?.student_code : raw.data?.payment_id;
      const relatedCode = source.entity === "payments" ? raw.data?.student_code : "";
      rows.push({
        entity: source.entity, sourceRow: String(raw.source_row), raw, clean, key: key || rawKey || "", relatedCode,
        action, target: targetRecord, rejections: rejection,
        searchText: `${source.entity} ${raw.source_row} ${String(rawKey || "")} ${String(key || "")} ${String(relatedCode || "")}`.toLocaleLowerCase("vi"),
      });
    }
  }
  return rows;
}

function renderEvidenceRecord(index) {
  const row = state.evidenceRows[index];
  if (!row) return;
  $("#lineage-compare").hidden = false;
  $("#lineage-source").textContent = `${sourceLabels[row.entity]} · dòng/ID nguồn ${row.sourceRow} · khóa ${row.key || "chưa xác định"}`;
  renderRecordFields("#lineage-raw", row.raw.data, "Không có dữ liệu nguồn.");
  renderRecordFields("#lineage-clean", row.clean?.data, "Dòng này không được giữ sau bước chuẩn hóa.", row.raw.data);
  renderRecordFields("#lineage-target", row.target, "Không có bản đích để đối chiếu từ dòng này.");
  const outcomes = [];
  if (row.action) outcomes.push(`Hành động Load: ${actionLabels[row.action.action] || row.action.action}.`);
  if (row.rejections.length) {
    for (const rejected of row.rejections) outcomes.push(`${rejected.error_code}: ${rejected.reason}`);
  } else if (!row.action && !row.clean) outcomes.push("Bản ghi bị loại ở bước Transform.");
  else if (!row.action && row.clean) outcomes.push("Lượt chưa có kết quả Load cho bản ghi này.");
  else if (row.action && !row.target) outcomes.push("Không có bản ghi trong snapshot đích sau lượt này.");
  $("#lineage-outcome").textContent = outcomes.join(" ");
}

function renderEvidenceSelector() {
  const query = $("#lineage-search").value.trim().toLocaleLowerCase("vi");
  const select = $("#lineage-record");
  const selectedIndex = Number(select.value);
  const matching = state.evidenceRows
    .map((row, index) => ({ row, index }))
    .filter(({ row }) => !query || row.searchText.includes(query));
  select.replaceChildren();
  if (!matching.length) {
    const option = document.createElement("option");
    option.textContent = "Không tìm thấy bản ghi phù hợp";
    option.value = "";
    select.append(option);
    $("#lineage-compare").hidden = true;
    $("#lineage-outcome").textContent = "";
    return;
  }
  for (const { row, index } of matching) {
    const option = document.createElement("option");
    const entity = row.entity === "students" ? "Sinh viên" : "Thanh toán";
    option.value = String(index);
    option.textContent = `${entity} · ${row.key || "không có mã"}${row.relatedCode ? ` · ${row.relatedCode}` : ""} · nguồn ${row.sourceRow}`;
    select.append(option);
  }
  const chosen = matching.some(({ index }) => index === selectedIndex) ? selectedIndex : matching[0].index;
  select.value = String(chosen);
  renderEvidenceRecord(chosen);
}

function renderRunTables(rejections, actions) {
  $("#rejection-count").textContent = String(rejections.length);
  $("#action-count").textContent = String(actions.length);
  table("#rejections", rejections, rejectionColumns);
  table("#actions", actions.map((item) => ({
    ...item,
    entity: item.entity === "students" ? "Sinh viên" : "Thanh toán",
    action_label: badge(actionLabels[item.action] || item.action, ["inserted", "updated"].includes(item.action) ? "success" : ["conflict", "rejected"].includes(item.action) ? "warning" : "muted-badge"),
  })), actionColumns);
}

async function showPartialDatabaseResults(runId) {
  const [rejections, actions] = await Promise.all([
    api(`/runs/${encodeURIComponent(runId)}/rejections`),
    api(`/runs/${encodeURIComponent(runId)}/actions`),
  ]);
  if (state.selectedRun !== runId) return;
  renderRunTables(rejections, actions);
}

async function showCompletedEvidence(runId) {
  const artifacts = await api(`/runs/${encodeURIComponent(runId)}/artifacts`);
  if (state.selectedRun !== runId) return;
  renderArtifacts(runId, artifacts);
  const required = [
    "extract/students_raw.json", "extract/payments_raw.json",
    "transform/students_clean.json", "transform/payments_clean.json", "load/target_snapshot.json",
  ];
  if (!required.every((name) => artifacts.includes(name))) throw new Error("Thiếu tệp cần thiết để đối chiếu bản ghi.");
  const [studentsRaw, paymentsRaw, studentsClean, paymentsClean, snapshot, rejections, actions] = await Promise.all([
    api(artifactPath(runId, required[0])), api(artifactPath(runId, required[1])),
    api(artifactPath(runId, required[2])), api(artifactPath(runId, required[3])),
    api(artifactPath(runId, required[4])),
    api(`/runs/${encodeURIComponent(runId)}/rejections`), api(`/runs/${encodeURIComponent(runId)}/actions`),
  ]);
  if (state.selectedRun !== runId) return;
  renderRunTables(rejections, actions);
  state.evidenceRows = buildEvidenceRows({ studentsRaw, paymentsRaw, studentsClean, paymentsClean, snapshot, rejections, actions });
  $("#lineage-search").disabled = false;
  $("#lineage-record").disabled = false;
  $("#lineage-state").textContent = `${state.evidenceRows.length} dòng nguồn trong lượt này. Nền xanh nhạt đánh dấu giá trị đã chuẩn hóa so với nguồn.`;
  renderEvidenceSelector();
}

async function selectRun(id) {
  if (state.selectedRun !== id) {
    state.selectedRun = id;
    writeStorage("etlSelectedRunId", id);
    clearSelectedRunData();
    resultTab("lineage");
  }
  $("#run-detail").hidden = false;
  $("#run-placeholder").hidden = true;
  $("#detail-title").textContent = id.slice(0, 8);
  $("#detail-title").title = id;
  renderHistory();
  $("#detail-status").textContent = "Đang tải trạng thái lượt chạy…";
  $("#run-stats").textContent = "";
  $("#lineage-state").textContent = "Chỉ đọc artifacts khi backend báo đã sẵn sàng.";

  const run = await api(`/runs/${encodeURIComponent(id)}`);
  if (state.selectedRun !== id) return;
  $("#detail-status").textContent = `${labels[run.status] || run.status} · ${new Date(run.started_at).toLocaleString("vi-VN")}`;
  $("#detail-step").textContent = stepLabels[run.current_step] || run.current_step;
  $("#detail-step").className = `badge ${run.status === "failed" ? "danger" : run.status === "completed" ? "success" : "info"}`;
  const stats = run.stats || {};
  const sum = (a, b) => Number.isFinite(stats[a]) && Number.isFinite(stats[b]) ? String(stats[a] + stats[b]) : "—";
  $("#run-input").textContent = sum("input_students", "input_payments");
  $("#run-clean").textContent = sum("clean_students", "clean_payments");
  $("#run-target").textContent = sum("target_students", "target_payments");
  $("#run-rejected").textContent = String(stats.rejected ?? "—");
  $("#run-error").hidden = !run.error;
  $("#run-error").classList.toggle("warning", run.status === "completed");
  $("#run-error-title").textContent = run.status === "completed" ? "Dữ liệu đã nạp, tệp kết quả chưa đầy đủ" : `Lượt dừng tại bước ${stepLabels[run.current_step] || run.current_step}`;
  $("#run-error-message").textContent = run.error || "";
  $("#run-stats").textContent = JSON.stringify(run.stats, null, 2);
  paintSteps(run);
  if ($("#notice").dataset.runId === id) {
    if (run.status === "completed" && run.artifacts_ready) notice(`Lượt ${id.slice(0, 8)} đã hoàn tất. ${run.stats.rejected ?? 0} dòng bị loại; xem chi tiết để đối soát.`);
    else if (["failed", "interrupted"].includes(run.status)) notice(`Lượt ${id.slice(0, 8)} dừng tại bước ${stepLabels[run.current_step] || run.current_step}. Xem lỗi và nhật ký bên dưới.`, "error");
    else if (run.status === "completed" && run.error) notice(`Lượt ${id.slice(0, 8)} đã nạp dữ liệu nhưng chưa xuất đủ tệp kết quả.`, "warning");
  }

  if (["failed", "interrupted"].includes(run.status)) {
    $("#lineage-state").textContent = "Lượt chưa hoàn tất. Xem bước lỗi ở trên và nhật ký đã ghi nhận ở các thẻ bên cạnh.";
    $("#artifact-links").textContent = "Tệp của lượt này chưa sẵn sàng để xem hoặc tải. Xem nhật ký máy chủ để chẩn đoán.";
    await showPartialDatabaseResults(id);
    return;
  }
  if (run.status !== "completed") {
    $("#lineage-state").textContent = "Lượt đang chạy. Giao diện sẽ chờ trạng thái backend trước khi tải kết quả.";
    return;
  }
  if (!run.artifacts_ready) {
    await showPartialDatabaseResults(id);
    $("#artifact-links").textContent = run.error
      ? "Tệp kết quả chưa được xuất đầy đủ sau khi commit. Xem nhật ký database ở các thẻ bên cạnh; dữ liệu đã nạp vẫn được giữ."
      : "Backend đang xuất kết quả sau khi commit. Vui lòng chờ đủ tệp trước khi xem hoặc tải.";
    if (run.error) {
      $("#lineage-state").textContent = "Dữ liệu nghiệp vụ đã commit nhưng xuất artifacts chưa hoàn tất; chưa thể xem/tải tệp.";
      notice(`Lượt ${id.slice(0, 8)} đã commit dữ liệu. Cảnh báo xuất artifacts: ${run.error}`, "warning");
    } else {
      $("#lineage-state").textContent = "Load đã commit; đang chờ backend xuất đủ artifacts.";
    }
    return;
  }
  $("#lineage-state").textContent = "Đang tải artifacts và nhật ký của lượt này…";
  await showCompletedEvidence(id);
}

async function checkHealth() {
  const health = await api("/health");
  $("#health").textContent = health.ready ? "Nguồn & đích sẵn sàng" : "Kết nối chưa sẵn sàng";
  $("#health").classList.toggle("good", health.ready);
  $("#health").classList.toggle("bad", !health.ready);
  const sourceReady = health.databases.source === "connected" && health.schema.source === "ready";
  $("#mysql-state").textContent = sourceReady ? "Đã kết nối" : "Chưa sẵn sàng";
  $("#mysql-state").className = `badge ${sourceReady ? "success" : "warning"}`;
}

async function refresh() {
  const results = await Promise.allSettled([overview(), history(), target(), checkHealth()]);
  for (const result of results) if (result.status === "rejected") notice(result.reason.message, "error");
  if (results.every(result => result.status === "fulfilled")) $("#last-refreshed").textContent = `Cập nhật ${new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" })}`;
  if (state.selectedRun) {
    try { await selectRun(state.selectedRun); }
    catch (error) { notice(error.message, "error"); }
  }
}

$("#upload-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.submitter;
  const file = $("#csv-file").files[0];
  if (!file) return;
  state.uploading = true;
  $("#csv-file").disabled = true;
  setButtonLoading(button, true, "Đang kiểm tra…");
  runButton();
  try {
    const form = new FormData(event.currentTarget);
    // Disabled inputs are not included by FormData. Capture this selected file.
    form.set("file", file, file.name);
    const data = await api("/uploads/students", { method: "POST", body: form });
    state.uploadId = data.upload_id;
    writeStorage("etlUploadId", data.upload_id);
    writeStorage("etlUploadName", file.name);
    runButton();
    $("#upload-info").textContent = `${data.rows} dòng đã nhận. Sẵn sàng đồng bộ.`;
    $("#csv-state").textContent = `${data.rows} dòng`;
    $("#csv-state").className = "badge success";
    $("#preview-title").textContent = `Sinh viên · ${data.preview.length}/${data.rows} dòng xem trước`;
    table("#source-preview", data.preview.map((record) => record.data), [
      ["student_code", "Mã gốc"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"],
      ["email", "Email"], ["updated_at", "Phiên bản"],
    ]);
    $("details.preview").open = true;
    notice("Đã kiểm tra cấu trúc CSV. Quy tắc từng bản ghi sẽ được kiểm tra khi chạy ETL.");
  } catch (error) {
    state.uploadId = null;
    writeStorage("etlUploadId", "");
    $("#csv-state").textContent = "Cần kiểm tra lại";
    $("#csv-state").className = "badge danger";
    $("#upload-info").textContent = "Tệp chưa được chấp nhận. Chỉnh lại hoặc chọn tệp khác.";
    notice(error.message, "error");
  } finally {
    state.uploading = false;
    $("#csv-file").disabled = false;
    setButtonLoading(button, false, "Tải lên & kiểm tra");
    runButton();
  }
});

$("#preview-payments").addEventListener("click", async () => {
  const button = $("#preview-payments");
  setButtonLoading(button, true, "Đang đọc…");
  try {
    const data = await api("/sources/payments");
    table("#source-preview", data.preview.map((record) => record.data), [
      ["payment_id", "Giao dịch"], ["student_code", "Mã gốc"], ["amount", "Số tiền"],
      ["payment_date", "Ngày"], ["updated_at", "Phiên bản"],
    ]);
    $("details.preview").open = true;
    $("#source-payment-info").textContent = `${data.rows} giao dịch đã đọc từ nguồn.`;
    $("#preview-title").textContent = `Thanh toán · ${data.preview.length}/${data.rows} dòng xem trước`;
    notice(`Đã đọc ${data.rows} giao dịch từ MySQL nguồn.`);
  } catch (error) { notice(error.message, "error"); }
  finally { setButtonLoading(button, false, "Xem dữ liệu nguồn"); }
});

$("#run-button").addEventListener("click", async () => {
  state.busy = true;
  runButton();
  try {
    const run = await api("/runs", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ upload_id: state.uploadId }),
    });
    state.selectedRun = run.run_id;
    writeStorage("etlSelectedRunId", run.run_id);
    clearSelectedRunData();
    $("#artifact-preview").hidden = true;
    notice(`Đã tiếp nhận lượt ${run.run_id.slice(0, 8)}. Đang xử lý dữ liệu…`, "info");
    $("#notice").dataset.runId = run.run_id;
    window.location.hash = "results";
    await selectRun(run.run_id);
    await history();
  } catch (error) {
    notice(error.message, "error");
    try { await history(); } catch { state.busy = false; runButton(); }
  }
});

$("#refresh").addEventListener("click", async () => {
  const button = $("#refresh");
  setButtonLoading(button, true, "Đang tải…");
  try { await refresh(); } finally { setButtonLoading(button, false, "Làm mới dữ liệu"); }
});
$("#search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  target().catch((error) => notice(error.message, "error"));
});
$("#lineage-search").addEventListener("input", renderEvidenceSelector);
$("#lineage-record").addEventListener("change", (event) => renderEvidenceRecord(Number(event.currentTarget.value)));

$("#history-search").addEventListener("input", renderHistory);
$("#history-status").addEventListener("change", renderHistory);
$("#notice-close").addEventListener("click", () => { $("#notice").hidden = true; $("#notice").dataset.runId = ""; });
$("#copy-run-id").addEventListener("click", async () => {
  if (!state.selectedRun) return;
  try { await navigator.clipboard.writeText(state.selectedRun); notice("Đã sao chép mã lượt chạy."); }
  catch { notice(`Mã lượt chạy: ${state.selectedRun}`, "info"); }
});

function fileSelected() {
  if (state.uploading) return;
  const file = $("#csv-file").files[0];
  if (!file) return;
  state.uploadId = null;
  writeStorage("etlUploadId", "");
  $("#file-name").textContent = file.name;
  $("#upload-info").textContent = "Tải lên & kiểm tra tệp mới trước khi đồng bộ.";
  $("#csv-state").textContent = "Chưa kiểm tra";
  $("#csv-state").className = "badge muted-badge";
  runButton();
}
$("#csv-file").addEventListener("change", fileSelected);
const uploadZone = $("#upload-zone");
uploadZone.addEventListener("dragover", event => { event.preventDefault(); if (!state.uploading) uploadZone.classList.add("dragging"); });
uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("dragging"));
uploadZone.addEventListener("drop", event => {
  event.preventDefault();
  uploadZone.classList.remove("dragging");
  if (state.uploading || !event.dataTransfer?.files.length) return;
  const transfer = new DataTransfer();
  transfer.items.add(event.dataTransfer.files[0]);
  $("#csv-file").files = transfer.files;
  fileSelected();
});

const resultTabs = [...document.querySelectorAll("[data-result-tab]")];
for (const [index, button] of resultTabs.entries()) {
  button.addEventListener("click", () => resultTab(button.dataset.resultTab));
  button.addEventListener("keydown", event => {
    let next;
    if (event.key === "ArrowRight") next = (index + 1) % resultTabs.length;
    if (event.key === "ArrowLeft") next = (index - 1 + resultTabs.length) % resultTabs.length;
    if (event.key === "Home") next = 0;
    if (event.key === "End") next = resultTabs.length - 1;
    if (next === undefined) return;
    event.preventDefault();
    resultTab(resultTabs[next].dataset.resultTab, true);
  });
}
window.addEventListener("hashchange", applyView);
applyView();
if (state.uploadId) {
  $("#file-name").textContent = readStorage("etlUploadName") || "CSV đã tải lên";
  $("#upload-info").textContent = `Đang dùng tệp đã nhận · ${state.uploadId.slice(0, 8)}`;
  $("#csv-state").textContent = "Đã tải lên";
  $("#csv-state").className = "badge success";
}
if (state.selectedRun) { $("#run-detail").hidden = false; $("#run-placeholder").hidden = true; }
runButton();
refresh();

setInterval(async () => {
  if (!state.busy || state.polling) return;
  state.polling = true;
  try {
    await history();
    if (state.selectedRun) await selectRun(state.selectedRun);
    if (!state.busy) await Promise.all([overview(), target()]);
  } catch (error) { notice(error.message, "error"); }
  finally { state.polling = false; }
}, 1500);
