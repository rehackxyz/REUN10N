/* rectf26 shared UI script — progressive enhancement only.
   Nothing here is required for a challenge to be solvable. */
(function () {
  "use strict";

  // ---- theme: follows the OS until the user picks one -------------------
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem("ui-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (e) {}
  function current() {
    var t = root.getAttribute("data-theme");
    if (t) return t;
    return matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function toggleTheme() {
    var next = current() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("ui-theme", next); } catch (e) {}
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(next === "dark"));
      b.title = next === "dark" ? "Switch to light theme" : "Switch to dark theme";
    });
  }
  document.addEventListener("click", function (ev) {
    var t = ev.target.closest("[data-theme-toggle]");
    if (t) { ev.preventDefault(); toggleTheme(); }
  });

  // ---- submit buttons show a busy state (prevents double posts) --------
  document.addEventListener("submit", function (ev) {
    var form = ev.target;
    if (form.dataset.noBusy !== undefined) return;
    var btn = form.querySelector("button[type=submit], button:not([type])");
    if (!btn) return;
    btn.dataset.label = btn.textContent;
    btn.textContent = "Working…";
    btn.disabled = true;
    // if the page never navigates (validation failed server-side), recover
    setTimeout(function () {
      btn.disabled = false;
      if (btn.dataset.label) btn.textContent = btn.dataset.label;
    }, 8000);
  });

  // ---- "/" focuses the first search box --------------------------------
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "/" || ev.metaKey || ev.ctrlKey) return;
    var el = document.activeElement;
    if (el && /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)) return;
    var box = document.querySelector("input[type=search], input[name=q], input[name=user]");
    if (box) { ev.preventDefault(); box.focus(); }
  });

  // ---- toast helper, used by pages that want one -----------------------
  function toast(msg) {
    var host = document.querySelector(".toast-host");
    if (!host) { host = document.createElement("div"); host.className = "toast-host"; document.body.appendChild(host); }
    var el = document.createElement("div");
    el.className = "toast"; el.textContent = msg;
    host.appendChild(el);
    setTimeout(function () { el.remove(); }, 2600);
  }
  document.addEventListener("click", function (ev) {
    var c = ev.target.closest("[data-copy]");
    if (!c) return;
    var text = c.getAttribute("data-copy");
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { toast("Copied"); });
  });

  // ---- reflect the theme button state on load --------------------------
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(current() === "dark"));
    });
  });
})();
