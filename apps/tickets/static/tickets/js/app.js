(() => {
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.querySelector("#primary-navigation");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      }
    });
  }

  const stats = document.querySelector("[data-dashboard-stats]");
  const refresh = document.querySelector("[data-refresh-stats]");
  const status = document.querySelector("[data-stats-status]");
  async function refreshStats() {
    if (!stats) return;
    if (status) status.textContent = "Đang cập nhật…";
    try {
      const response = await fetch(stats.dataset.statsUrl, { headers: { Accept: "application/json" } });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      Object.entries(data.totals || {}).forEach(([key, value]) => {
        const node = stats.querySelector(`[data-stat="${key}"]`);
        if (node) node.textContent = value;
      });
      if (status) status.textContent = "Đã cập nhật";
    } catch {
      if (status) status.textContent = "Không thể cập nhật số liệu";
    }
  }
  refresh?.addEventListener("click", refreshStats);
})();
