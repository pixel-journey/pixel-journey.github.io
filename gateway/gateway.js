(function () {
  var THEME_KEY = "pj-theme";
  var root = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle");

  function currentTheme() {
    var stored = null;
    try { stored = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (stored === "light" || stored === "dark") return stored;
    return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
      themeBtn.setAttribute("aria-label", theme === "light" ? "Switch to dark theme" : "Switch to light theme");
    }
  }

  applyTheme(currentTheme());
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = currentTheme() === "light" ? "dark" : "light";
      try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
      applyTheme(next);
    });
  }

  function setAll(open) {
    document.querySelectorAll("details.group, details.portal, details.more").forEach(function (el) {
      el.open = open;
    });
  }

  var expandBtn = document.getElementById("expand-all");
  var collapseBtn = document.getElementById("collapse-all");
  if (expandBtn) expandBtn.addEventListener("click", function () { setAll(true); });
  if (collapseBtn) collapseBtn.addEventListener("click", function () { setAll(false); });

  var live = document.getElementById("filter-status");
  function applyFilter(mode) {
    var shown = 0;
    document.querySelectorAll("[data-portal]").forEach(function (el) {
      var phase = el.getAttribute("data-phase");
      var hasPublic = el.getAttribute("data-public") === "true";
      var available = (phase === "alpha" || phase === "beta" || phase === "live") && hasPublic;
      var coming = !available;
      var match = mode === "all" || (mode === "available" && available) || (mode === "soon" && coming);
      el.hidden = !match;
      if (match) shown += 1;
    });
    document.querySelectorAll(".filter-btn").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-filter") === mode ? "true" : "false");
    });
    if (live) live.textContent = shown + " portals shown";
  }

  document.querySelectorAll(".filter-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyFilter(btn.getAttribute("data-filter"));
    });
  });

  function openHash() {
    var hash = (location.hash || "").replace(/^#/, "");
    if (!hash) return;
    var target = document.getElementById(hash);
    if (!target) return;
    var node = target;
    while (node) {
      if (node.tagName === "DETAILS") node.open = true;
      node = node.parentElement;
    }
    target.scrollIntoView({ block: "start" });
    var summary = target.querySelector("summary");
    if (summary) summary.focus();
  }

  window.addEventListener("hashchange", openHash);
  openHash();
})();
