// Progressive enhancement. No inline handlers (keeps CSP script-src 'self').

// data-confirm forms -> confirm dialog before submit.
document.addEventListener("submit", function (e) {
  var form = e.target;
  var msg = form.getAttribute("data-confirm");
  if (msg && !window.confirm(msg)) {
    e.preventDefault();
  }
});

// On-screen Hebrew keyboard (opt-in). Builds keys into #hebrew-keyboard and
// inserts characters at the caret of the target input.
(function () {
  var LETTERS = [
    "\u05d0", "\u05d1", "\u05d2", "\u05d3", "\u05d4", "\u05d5", "\u05d6",
    "\u05d7", "\u05d8", "\u05d9", "\u05db", "\u05dc", "\u05de", "\u05e0",
    "\u05e1", "\u05e2", "\u05e4", "\u05e6", "\u05e7", "\u05e8", "\u05e9",
    "\u05ea",
  ];
  var FINALS = ["\u05da", "\u05dd", "\u05df", "\u05e3", "\u05e5"]; // ך ם ן ף ץ

  function insertAtCaret(input, text) {
    var start = input.selectionStart == null ? input.value.length : input.selectionStart;
    var end = input.selectionEnd == null ? input.value.length : input.selectionEnd;
    input.value = input.value.slice(0, start) + text + input.value.slice(end);
    var pos = start + text.length;
    input.setSelectionRange(pos, pos);
    input.focus();
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function backspace(input) {
    var start = input.selectionStart == null ? input.value.length : input.selectionStart;
    var end = input.selectionEnd == null ? input.value.length : input.selectionEnd;
    if (start === end && start > 0) {
      input.value = input.value.slice(0, start - 1) + input.value.slice(end);
      input.setSelectionRange(start - 1, start - 1);
    } else {
      input.value = input.value.slice(0, start) + input.value.slice(end);
      input.setSelectionRange(start, start);
    }
    input.focus();
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function keyButton(label, onClick, wide, title) {
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    if (wide) b.className = "wide";
    if (title) b.title = title;
    b.addEventListener("click", function () {
      onClick();
    });
    return b;
  }

  function build(container) {
    var input = document.querySelector(container.getAttribute("data-target"));
    if (!input) return;

    LETTERS.concat(FINALS).forEach(function (ch) {
      container.appendChild(keyButton(ch, function () { insertAtCaret(input, ch); }));
    });
    // Quick helpers common to davening names.
    container.appendChild(keyButton("\u05d1\u05df · son of", function () { insertAtCaret(input, " \u05d1\u05df "); }, true, "son of")); // בן
    container.appendChild(keyButton("\u05d1\u05ea · daughter of", function () { insertAtCaret(input, " \u05d1\u05ea "); }, true, "daughter of")); // בת
    container.appendChild(keyButton("\u2423", function () { insertAtCaret(input, " "); }, true)); // space
    container.appendChild(keyButton("\u232b", function () { backspace(input); }, true)); // backspace
  }

  function syncMotionLabels() {
    var off = document.documentElement.classList.contains("no-anim");
    document.querySelectorAll("[data-motion-toggle]").forEach(function (b) {
      b.textContent = off ? "Enable motion" : "Reduce motion";
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var kb = document.getElementById("hebrew-keyboard");
    if (kb) build(kb);

    // Motion toggle (persists in localStorage; init class set by motion-init.js).
    syncMotionLabels();
    document.querySelectorAll("[data-motion-toggle]").forEach(function (toggle) {
      toggle.addEventListener("click", function () {
        var off = document.documentElement.classList.toggle("no-anim");
        try { localStorage.setItem("otodavar-motion", off ? "off" : "on"); } catch (e) {}
        syncMotionLabels();
      });
    });

    document.querySelectorAll("[data-hebrew-toggle]").forEach(function (toggle) {
      toggle.addEventListener("click", function () {
        var panel = document.getElementById("hebrew-keyboard");
        if (!panel) return;
        var showing = panel.hasAttribute("hidden");
        if (showing) {
          panel.removeAttribute("hidden");
        } else {
          panel.setAttribute("hidden", "");
        }
        toggle.setAttribute("aria-expanded", showing ? "true" : "false");
      });
    });
  });
})();
