(() => {
  "use strict";
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-toggle-nav]")) document.body.classList.toggle("nav-open");
    if (event.target.closest("[data-dismiss]")) event.target.closest(".toast").remove();
    if (event.target.closest("[data-print]")) window.print();
    const full = event.target.closest("[data-fullscreen]");
    if (full) document.querySelector(full.dataset.fullscreen).requestFullscreen?.();
  });
  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (form.dataset.confirm && !window.confirm(form.dataset.confirm)) {
      event.preventDefault();
      return;
    }
    if ("once" in form.dataset) {
      // Disable after the browser has collected the form data, to stop double submissions.
      setTimeout(() => form.querySelectorAll("button").forEach((b) => (b.disabled = true)), 0);
    }
  });
  window.addEventListener("pageshow", () =>
    document.querySelectorAll("form[data-once] button").forEach((b) => (b.disabled = false)));
  document.querySelectorAll(".toast:not(.toast-error)").forEach((t) => setTimeout(() => t.remove(), 6000));
})();
