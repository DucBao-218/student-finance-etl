"use strict";
const $ = (selector) => document.querySelector(selector);
const state = { uploadId: localStorage.getItem("etlUploadId"), busy: false, selectedRun: null, polling: false };
const labels = { queued: "Chờ xử lý", running: "Đang chạy", completed: "Hoàn tất", failed: "Thất bại", interrupted: "Bị gián đoạn" };

async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, options);
  const body = await response.json();
  if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Yêu cầu không hợp lệ.");
  return body;
}
function notice(message, error = false) {
  const element = $("#notice"); element.hidden = false; element.textContent = message;
  element.classList.toggle("error", error);
}
function table(selector, rows, columns) {
  const host = $(selector); host.replaceChildren();
  if (!rows.length) { const p = document.createElement("p"); p.className = "muted"; p.textContent = "Chưa có dữ liệu."; host.append(p); return; }
  const element = document.createElement("table"); const head = element.createTHead().insertRow();
  for (const [, title] of columns) { const th = document.createElement("th"); th.scope = "col"; th.textContent = title; head.append(th); }
  const body = element.createTBody();
  for (const item of rows) { const row = body.insertRow(); for (const [key] of columns) { const cell = row.insertCell(); const value = item[key]; if (value instanceof Node) cell.append(value); else cell.textContent = typeof value === "object" && value !== null ? JSON.stringify(value) : String(value ?? "—"); } }
  host.append(element);
}
function runButton() { $("#run-button").disabled = state.busy || !state.uploadId; }
function paintSteps(run) {
  const names = ["extract", "transform", "load"]; const current = names.indexOf(run.current_step);
  document.querySelectorAll("[data-step]").forEach((element, index) => {
    element.classList.remove("active", "done", "failed");
    if (run.status === "completed" || index < current) element.classList.add("done");
    else if (index === current) element.classList.add(["failed", "interrupted"].includes(run.status) ? "failed" : "active");
  });
  $("#run-status").textContent = `${labels[run.status] || run.status} · ${run.run_id} · Bước: ${run.current_step}${run.error ? ` · ${run.error}` : ""}`;
}
async function overview() {
  const data = await api("/overview");
  $("#student-count").textContent = data.students; $("#payment-count").textContent = data.payments;
  $("#total-amount").textContent = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(Number(data.total_amount));
}
async function target() {
  const query = $("#student-search").value.trim();
  const [students, payments] = await Promise.all([api(`/students?q=${encodeURIComponent(query)}`), api(`/payments${query ? `?student_code=${encodeURIComponent(query)}` : ""}`)]);
  table("#students", students, [["student_code", "Mã sinh viên"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"], ["email", "Email"]]);
  table("#payments", payments, [["payment_id", "Giao dịch"], ["student_code", "Sinh viên"], ["amount", "Số tiền (VND)"], ["payment_date", "Ngày thanh toán"]]);
}
async function history() {
  const runs = await api("/runs");
  const pending = (run) => ["queued", "running"].includes(run.status) || (run.status === "completed" && !run.artifacts_ready && !run.error);
  state.busy = runs.some(pending); runButton();
  table("#history", runs.map((run) => {
    const button = document.createElement("button"); button.type = "button"; button.className = "secondary"; button.textContent = "Xem";
    button.addEventListener("click", () => selectRun(run.run_id).catch((error) => notice(error.message, true)));
    return { id: run.run_id.slice(0, 8), started: new Date(run.started_at).toLocaleString("vi-VN"), status: labels[run.status], rejected: run.stats.rejected ?? "—", button };
  }), [["id", "Mã lượt"], ["started", "Bắt đầu"], ["status", "Trạng thái"], ["rejected", "Bị loại"], ["button", "Chi tiết"]]);
  const active = runs.find(pending);
  if (active) paintSteps(active);
  else if (runs.length && !state.selectedRun) paintSteps(runs[0]);
  return runs;
}
async function selectRun(id) {
  if (state.selectedRun !== id) { $("#artifact-preview").hidden = true; $("#artifact-preview").textContent = ""; }
  state.selectedRun = id;
  const [run, rejected, artifacts] = await Promise.all([api(`/runs/${id}`), api(`/runs/${id}/rejections`), api(`/runs/${id}/artifacts`)]);
  if (state.selectedRun !== id) return;
  $("#run-detail").hidden = false; $("#detail-title").textContent = `Lượt chạy ${id.slice(0, 8)}`;
  $("#detail-status").textContent = `${labels[run.status]}${run.error ? ` · ${run.error}` : ""}`;
  $("#run-stats").textContent = JSON.stringify(run.stats, null, 2);
  table("#rejections", rejected, [["source", "Nguồn"], ["source_row", "Dòng / ID"], ["error_code", "Mã lỗi"], ["reason", "Lý do"], ["raw_data", "Dữ liệu gốc"]]);
  const links = $("#artifact-links"); links.replaceChildren();
  for (const name of artifacts) {
    const wrap = document.createElement("span"); wrap.className = "artifact-item";
    const url = `/api/runs/${id}/artifacts/${name}`;
    const view = document.createElement("button"); view.type = "button"; view.textContent = name;
    view.addEventListener("click", async () => { try { const response = await fetch(url); if (!response.ok) throw new Error("Không đọc được tệp kết quả."); const data = await response.json(); $("#artifact-preview").hidden = false; $("#artifact-preview").textContent = JSON.stringify(data, null, 2); } catch (error) { notice(error.message, true); } });
    const download = document.createElement("a"); download.href = url; download.download = name.split("/").pop(); download.textContent = "Tải"; download.setAttribute("aria-label", `Tải ${name}`);
    wrap.append(view, download); links.append(wrap);
  }
  if (!artifacts.length) links.textContent = "Chưa có tệp kết quả cho lượt chạy này.";
  paintSteps(run);
}
async function checkHealth() {
  const health = await api("/health");
  $("#health").textContent = health.ready ? "Nguồn và đích đã sẵn sàng" : "Kiểm tra kết nối hoặc khởi tạo schema";
  $("#health").classList.toggle("good", health.ready); $("#health").classList.toggle("bad", !health.ready);
}
async function refresh() {
  const results = await Promise.allSettled([overview(), history(), target(), checkHealth()]);
  for (const result of results) if (result.status === "rejected") notice(result.reason.message, true);
}
$("#upload-form").addEventListener("submit", async (event) => {
  event.preventDefault(); const button = event.submitter; button.disabled = true;
  try { const form = new FormData(event.currentTarget); const data = await api("/uploads/students", { method: "POST", body: form });
    state.uploadId = data.upload_id; localStorage.setItem("etlUploadId", data.upload_id); runButton();
    $("#upload-info").textContent = `${data.rows} dòng đã nhận · Tệp ${data.upload_id.slice(0, 8)}`;
    table("#source-preview", data.preview.map((r) => r.data), [["student_code", "Mã gốc"], ["full_name", "Họ tên"], ["birth_date", "Ngày sinh"], ["email", "Email"], ["updated_at", "Phiên bản"]]);
    $("details.preview").open = true; notice("Đã kiểm tra cấu trúc CSV. Quy tắc từng bản ghi sẽ được kiểm tra khi chạy ETL.");
  } catch (error) { notice(error.message, true); } finally { button.disabled = false; }
});
$("#preview-payments").addEventListener("click", async () => {
  try { const data = await api("/sources/payments"); table("#source-preview", data.preview.map((r) => r.data), [["payment_id", "Giao dịch"], ["student_code", "Mã gốc"], ["amount", "Số tiền"], ["payment_date", "Ngày"], ["updated_at", "Phiên bản"]]); $("details.preview").open = true; notice(`Đã đọc ${data.rows} giao dịch từ MySQL nguồn.`); } catch (error) { notice(error.message, true); }
});
$("#run-button").addEventListener("click", async () => {
  state.busy = true; runButton();
  try { const run = await api("/runs", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ upload_id: state.uploadId }) });
    state.selectedRun = run.run_id; $("#artifact-preview").hidden = true; notice(`Đã tạo lượt chạy ${run.run_id.slice(0, 8)}.`); await selectRun(run.run_id); await refresh();
  } catch (error) { notice(error.message, true); state.busy = false; runButton(); }
});
$("#refresh").addEventListener("click", () => refresh());
$("#search-form").addEventListener("submit", (event) => { event.preventDefault(); target().catch((error) => notice(error.message, true)); });
if (state.uploadId) $("#upload-info").textContent = `Đang chọn tệp đã tải: ${state.uploadId.slice(0, 8)}. Có thể tải tệp khác để thay thế.`;
runButton();
refresh();
setInterval(async () => {
  if (!state.busy || state.polling) return;
  state.polling = true;
  try { await history(); if (state.selectedRun) await selectRun(state.selectedRun); if (!state.busy) { await overview(); await target(); } } catch (error) { notice(error.message, true); } finally { state.polling = false; }
}, 1500);
