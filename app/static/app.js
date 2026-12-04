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
  element.textContent = message;
  element.classList.toggle("error", kind === "error");
  element.classList.toggle("warning", kind === "warning");
}

function table(selector, rows, columns) {
  const host = $(selector);
  host.replaceChildren();
  if (!rows.length) {
    const p = document.createElement("p");
    p.className = "muted";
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
    for (const [key] of columns) {
      const cell = row.insertCell();
      const value = item[key];
      if (value instanceof Node) cell.append(value);
      else cell.textContent = typeof value === "object" && value !== null ? JSON.stringify(value) : String(value ?? "—");
    }
  }
  host.append(element);
}

function runButton() {
  $("#run-button").disabled = state.busy || !state.uploadId;
}

function paintSteps(run) {
  const names = ["extract", "transform", "load"];
  const current = names.indexOf(run.current_step);
  document.querySelectorAll("[data-step]").forEach((element, index) => {
    element.classList.remove("active", "done", "failed");
    if (run.status === "completed" || index < current) element.classList.add("done");
    else if (index === current) element.classList.add(["failed", "interrupted"].includes(run.status) ? "failed" : "active");
    if (["failed", "interrupted"].includes(run.status) && index === current) element.classList.add("failed");
  });
  const status = labels[run.status] || run.status;
  const warning = run.status === "completed" && run.error
    ? ` · Dữ liệu đã commit; cảnh báo: ${run.error}`
    : run.error ? ` · ${run.error}` : "";
  $("#run-status").textContent = `${status} · ${run.run_id} · Bước: ${run.current_step}${warning}`;
}

async function overview() {
  const data = await api("/overview");
  $("#student-count").textContent = data.students;
  $("#payment-count").textContent = data.payments;
  const [whole = "0", fraction = ""] = String(data.total_amount).split(".");
  const formatter = new Intl.NumberFormat("vi-VN", {
    style: "currency", currency: "VND", minimumFractionDigits: 2, maximumFractionDigits: 2,
  });
  const exactWhole = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 0 }).format(BigInt(whole || "0"));
  const exactFraction = fraction.padEnd(2, "0").slice(0, 2);
  $("#total-amount").textContent = formatter.formatToParts(0).map((part) => {
    if (part.type === "integer") return exactWhole;
    if (part.type === "fraction") return exactFraction;
    return part.value;
  }).join("");
}

async function target() {
  const query = $("#student-search").value.trim();
  const [students, payments] = await Promise.all([
    api(`/students?q=${encodeURIComponent(query)}`),
    api(`/payments${query ? `?student_code=${encodeURIComponent(query)}` : ""}`),
  ]);
  table("#students", students, [["student_code", "Mã sinh viên"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"], ["email", "Email"]]);
  table("#payments", payments, [["payment_id", "Giao dịch"], ["student_code", "Sinh viên"], ["amount", "Số tiền (VND)"], ["payment_date", "Ngày thanh toán"]]);
}

function isPending(run) {
  return ["queued", "running"].includes(run.status) || (run.status === "completed" && !run.artifacts_ready && !run.error);
}

async function history() {
  const runs = await api("/runs");
  state.busy = runs.some(isPending);
  runButton();
  table("#history", runs.map((run) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "secondary";
    button.textContent = "Xem";
    button.setAttribute("aria-pressed", String(state.selectedRun === run.run_id));
    button.addEventListener("click", () => selectRun(run.run_id).catch((error) => notice(error.message, "error")));
    return {
      id: run.run_id.slice(0, 8), started: new Date(run.started_at).toLocaleString("vi-VN"),
      status: labels[run.status] || run.status, rejected: run.stats.rejected ?? "—", button,
    };
  }), [["id", "Mã lượt"], ["started", "Bắt đầu"], ["status", "Trạng thái"], ["rejected", "Bị loại"], ["button", "Chi tiết"]]);
  const active = runs.find(isPending);
  if (active) paintSteps(active);
  else if (runs.length && !state.selectedRun) paintSteps(runs[0]);
  return runs;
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
}

function renderArtifacts(runId, artifacts) {
  const links = $("#artifact-links");
  links.replaceChildren();
  for (const name of artifacts) {
    const wrap = document.createElement("span");
    wrap.className = "artifact-item";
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
  $("#lineage-raw").textContent = JSON.stringify(row.raw.data, null, 2);
  $("#lineage-clean").textContent = row.clean
    ? JSON.stringify({ source_row: row.clean.source_row, data: row.clean.data }, null, 2)
    : "Không có bản ghi clean trong lượt này.";
  $("#lineage-target").textContent = row.target
    ? JSON.stringify(row.target, null, 2)
    : "Không có bản ghi tương ứng trong snapshot đích của lượt này.";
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
  table("#rejections", rejections, rejectionColumns);
  table("#actions", actions.map((item) => ({
    ...item,
    entity: item.entity === "students" ? "Sinh viên" : "Thanh toán",
    action_label: actionLabels[item.action] || item.action,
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
  $("#lineage-state").textContent = `${state.evidenceRows.length} bản ghi nguồn của lượt ${runId} · dữ liệu artifacts và nhật ký cùng run_id.`;
  renderEvidenceSelector();
}

async function selectRun(id) {
  if (state.selectedRun !== id) {
    state.selectedRun = id;
    writeStorage("etlSelectedRunId", id);
    clearSelectedRunData();
  }
  $("#run-detail").hidden = false;
  $("#detail-title").textContent = `Lượt chạy ${id.slice(0, 8)}`;
  $("#detail-status").textContent = "Đang tải trạng thái lượt chạy…";
  $("#run-stats").textContent = "";
  $("#lineage-state").textContent = "Chỉ đọc artifacts khi backend báo đã sẵn sàng.";

  const run = await api(`/runs/${encodeURIComponent(id)}`);
  if (state.selectedRun !== id) return;
  $("#detail-status").textContent = `${labels[run.status] || run.status} · ${run.run_id}${run.error ? ` · ${run.status === "completed" ? "Dữ liệu đã commit; " : ""}${run.error}` : ""}`;
  $("#run-stats").textContent = JSON.stringify(run.stats, null, 2);
  paintSteps(run);

  if (["failed", "interrupted"].includes(run.status)) {
    $("#lineage-state").textContent = "Lượt chưa hoàn tất; chỉ có thể xem nhật ký database đã ghi nhận.";
    await showPartialDatabaseResults(id);
    return;
  }
  if (run.status !== "completed") {
    $("#lineage-state").textContent = "Lượt đang chạy. Giao diện sẽ chờ trạng thái backend trước khi tải kết quả.";
    return;
  }
  if (!run.artifacts_ready) {
    await showPartialDatabaseResults(id);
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
  $("#health").textContent = health.ready ? "Nguồn và đích đã sẵn sàng" : "Kiểm tra kết nối hoặc khởi tạo schema";
  $("#health").classList.toggle("good", health.ready);
  $("#health").classList.toggle("bad", !health.ready);
}

async function refresh() {
  const results = await Promise.allSettled([overview(), history(), target(), checkHealth()]);
  for (const result of results) if (result.status === "rejected") notice(result.reason.message, "error");
  if (state.selectedRun) {
    try { await selectRun(state.selectedRun); }
    catch (error) { notice(error.message, "error"); }
  }
}

$("#upload-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.submitter;
  button.disabled = true;
  try {
    const form = new FormData(event.currentTarget);
    const data = await api("/uploads/students", { method: "POST", body: form });
    state.uploadId = data.upload_id;
    writeStorage("etlUploadId", data.upload_id);
    runButton();
    $("#upload-info").textContent = `${data.rows} dòng đã nhận · Tệp ${data.upload_id.slice(0, 8)}`;
    table("#source-preview", data.preview.map((record) => record.data), [
      ["student_code", "Mã gốc"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"],
      ["email", "Email"], ["updated_at", "Phiên bản"],
    ]);
    $("details.preview").open = true;
    notice("Đã kiểm tra cấu trúc CSV. Quy tắc từng bản ghi sẽ được kiểm tra khi chạy ETL.");
  } catch (error) { notice(error.message, "error"); }
  finally { button.disabled = false; }
});

$("#preview-payments").addEventListener("click", async () => {
  const button = $("#preview-payments");
  button.disabled = true;
  try {
    const data = await api("/sources/payments");
    table("#source-preview", data.preview.map((record) => record.data), [
      ["payment_id", "Giao dịch"], ["student_code", "Mã gốc"], ["amount", "Số tiền"],
      ["payment_date", "Ngày"], ["updated_at", "Phiên bản"],
    ]);
    $("details.preview").open = true;
    notice(`Đã đọc ${data.rows} giao dịch từ MySQL nguồn.`);
  } catch (error) { notice(error.message, "error"); }
  finally { button.disabled = false; }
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
    notice(`Backend đã nhận lượt ${run.run_id.slice(0, 8)} (HTTP 202). Đang chờ kết quả thực tế.`);
    await selectRun(run.run_id);
    await history();
  } catch (error) {
    notice(error.message, "error");
    state.busy = false;
    runButton();
  }
});

$("#refresh").addEventListener("click", () => refresh());
$("#search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  target().catch((error) => notice(error.message, "error"));
});
$("#lineage-search").addEventListener("input", renderEvidenceSelector);
$("#lineage-record").addEventListener("change", (event) => renderEvidenceRecord(Number(event.currentTarget.value)));

if (state.uploadId) $("#upload-info").textContent = `Đang chọn tệp đã tải: ${state.uploadId.slice(0, 8)}. Có thể tải tệp khác để thay thế.`;
if (state.selectedRun) $("#run-detail").hidden = false;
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
