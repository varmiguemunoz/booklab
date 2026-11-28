const PHASES = { queued: "En cola", done: "Listo" };
const POLL_MS = 3000;

const importInput = document.querySelector(".import input");
importInput?.addEventListener("change", () => {
  importInput.form.classList.add("is-busy");
  importInput.form.submit();
});

for (const form of document.querySelectorAll("[data-busy-form]")) {
  form.addEventListener("submit", () => {
    const button = form.querySelector("button");
    button.textContent = button.dataset.busyLabel;
    button.disabled = true;
  });
}

for (const cell of document.querySelectorAll("[data-reading]")) {
  const percent = localStorage.getItem(`booklab:${cell.dataset.reading}:progress`);
  cell.textContent = `${percent ?? 0}%`;
}

const counter = document.querySelector("[data-selected-count]");
document.querySelector(".chapters")?.addEventListener("change", (event) => {
  counter.textContent = event.currentTarget.querySelectorAll(":checked").length;
});

function phaseText(chapter) {
  if (PHASES[chapter.phase]) return PHASES[chapter.phase];
  return chapter.done ? `${chapter.done} de ${chapter.total}` : "Pendiente";
}

function statusText(report) {
  if (report.error) return report.error;
  if (!report.current) return "";
  return `Capítulo ${report.current.chapter} · sección ${report.current.section}`;
}

async function refreshStatus(statusLine, wasBusy) {
  const response = await fetch(`/books/${statusLine.dataset.status}/status`);
  const report = await response.json();
  for (const chapter of report.chapters) {
    const cell = document.querySelector(`[data-chapter="${chapter.n}"]`);
    cell.textContent = phaseText(chapter);
    cell.dataset.phase = chapter.phase;
  }
  statusLine.textContent = statusText(report);
  statusLine.classList.toggle("is-error", Boolean(report.error));
  statusLine.classList.toggle("is-live", Boolean(report.current));
  document.querySelector("[data-read]").hidden = !report.chapters.some((c) => c.done);
  const busy = report.chapters.some((c) => c.phase === "queued" || c.phase === "running");
  if (busy) setTimeout(() => refreshStatus(statusLine, true), POLL_MS);
  else if (wasBusy) location.reload();
}

const statusLine = document.querySelector("[data-status]");
if (statusLine) refreshStatus(statusLine, false);
