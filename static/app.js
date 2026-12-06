"use strict";

/* ---------------------------------------------------------------------------
 * TransLide frontend
 *
 * Two slides render on top (Original | Translated). The controls below hold a
 * single Markdown editor plus a toggle that picks which side you are editing.
 * Each side keeps its own Markdown. Editing the active side debounces a
 * translation request into the OTHER side, so input is possible in either
 * language and translates back to the other.
 * ------------------------------------------------------------------------- */

const els = {
  editor: document.getElementById("editor"),
  renderOriginal: document.getElementById("render-original"),
  renderTranslated: document.getElementById("render-translated"),
  labelSource: document.getElementById("label-source"),
  labelTarget: document.getElementById("label-target"),
  sourceLang: document.getElementById("source-language"),
  targetLang: document.getElementById("target-language"),
  fontsize: document.getElementById("fontsize"),
  fontsizeVal: document.getElementById("fontsize-val"),
  status: document.getElementById("status"),
  swap: document.getElementById("swap"),
  translateNow: document.getElementById("translate-now"),
  modelName: document.getElementById("model-name"),
  editToggle: document.getElementById("edit-toggle"),
};

// Per-side Markdown source. The editor mirrors whichever side is active.
const md = {
  original: els.editor.value,
  translated: "",
};
let activeSide = "original"; // which side the editor is currently editing

/* ----------------------------- Markdown ---------------------------------- */
// Minimal, dependency-free renderer: headers, ordered/unordered lists,
// bold/italic, and paragraphs. Enough for slide content and fully offline.

function escapeHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function inlineMd(s) {
  // Order matters: escape first, then bold (**), then italic (*).
  s = escapeHtml(s);
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
  return s;
}

function renderMarkdown(src) {
  const lines = src.split("\n");
  const out = [];
  let listType = null; // 'ul' | 'ol' | null

  const closeList = () => {
    if (listType) { out.push(`</${listType}>`); listType = null; }
  };

  for (const raw of lines) {
    const line = raw.replace(/\s+$/, "");

    const h = /^(#{1,6})\s+(.*)$/.exec(line);
    if (h) {
      closeList();
      const level = h[1].length;
      out.push(`<h${level}>${inlineMd(h[2])}</h${level}>`);
      continue;
    }

    const ul = /^\s*[-*+]\s+(.*)$/.exec(line);
    if (ul) {
      if (listType !== "ul") { closeList(); out.push("<ul>"); listType = "ul"; }
      out.push(`<li>${inlineMd(ul[1])}</li>`);
      continue;
    }

    const ol = /^\s*\d+[.)]\s+(.*)$/.exec(line);
    if (ol) {
      if (listType !== "ol") { closeList(); out.push("<ol>"); listType = "ol"; }
      out.push(`<li>${inlineMd(ol[1])}</li>`);
      continue;
    }

    if (line.trim() === "") { closeList(); continue; }

    closeList();
    out.push(`<p>${inlineMd(line)}</p>`);
  }
  closeList();
  return out.join("\n");
}

function renderBoth() {
  els.renderOriginal.innerHTML = renderMarkdown(md.original);
  els.renderTranslated.innerHTML = renderMarkdown(md.translated);
}

/* ----------------------------- Translation ------------------------------- */

let timer = null;
let inFlight = false;
let pending = false;

function setStatus(text, isError) {
  els.status.textContent = text || "";
  els.status.classList.toggle("error", !!isError);
}

async function translateActive() {
  // Direction depends on which side is being edited.
  const fromOriginal = activeSide === "original";
  const text = fromOriginal ? md.original : md.translated;
  const source = fromOriginal ? els.sourceLang.value : els.targetLang.value;
  const target = fromOriginal ? els.targetLang.value : els.sourceLang.value;

  if (!text.trim()) {
    if (fromOriginal) md.translated = ""; else md.original = "";
    renderBoth();
    setStatus("");
    return;
  }

  if (inFlight) { pending = true; return; }
  inFlight = true;
  setStatus("Translating…");

  try {
    const resp = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, source_language: source, target_language: target }),
    });
    const data = await resp.json();
    if (data.error) {
      setStatus("Error", true);
      console.error(data.error);
    } else {
      if (fromOriginal) md.translated = data.translated || "";
      else md.original = data.translated || "";
      renderBoth();
      setStatus("Up to date");
    }
  } catch (err) {
    setStatus("Error", true);
    console.error(err);
  } finally {
    inFlight = false;
    if (pending) { pending = false; scheduleTranslate(0); }
  }
}

function scheduleTranslate(delay = 700) {
  clearTimeout(timer);
  timer = setTimeout(translateActive, delay);
}

/* ------------------------------ Editing ---------------------------------- */

function onEditorInput() {
  md[activeSide] = els.editor.value;
  renderBoth();
  scheduleTranslate();
}

function switchSide(side) {
  activeSide = side;
  els.editor.value = md[side];
  // Reflect the active side in the toggle button label.
  els.editToggle.textContent = side === "original"
    ? "Editing: Original ▸ switch to Translated"
    : "Editing: Translated ▸ switch to Original";
  els.editor.focus();
}

/* Markdown toolbar — operate on the active editor's selection. */
function applyMarkdown(kind) {
  const ta = els.editor;
  const start = ta.selectionStart;
  const end = ta.selectionEnd;
  const value = ta.value;
  const selected = value.slice(start, end);

  const lineStart = value.lastIndexOf("\n", start - 1) + 1;
  let prefixInsert = "";

  const wrap = (marker) => {
    const text = selected || "text";
    const replacement = marker + text + marker;
    ta.value = value.slice(0, start) + replacement + value.slice(end);
    ta.selectionStart = start + marker.length;
    ta.selectionEnd = start + marker.length + text.length;
  };

  switch (kind) {
    case "h1": prefixInsert = "# "; break;
    case "h2": prefixInsert = "## "; break;
    case "h3": prefixInsert = "### "; break;
    case "ul": prefixInsert = "- "; break;
    case "ol": prefixInsert = "1. "; break;
    case "bold": wrap("**"); onEditorInput(); return;
    case "italic": wrap("*"); onEditorInput(); return;
  }

  // Line-prefix styles (headers, lists): insert at the start of the line.
  ta.value = value.slice(0, lineStart) + prefixInsert + value.slice(lineStart);
  ta.selectionStart = ta.selectionEnd = start + prefixInsert.length;
  onEditorInput();
  ta.focus();
}

/* ------------------------------ Wiring ----------------------------------- */

function syncLabels() {
  els.labelSource.textContent = els.sourceLang.value || "Original";
  els.labelTarget.textContent = els.targetLang.value || "Translated";
}

function init() {
  // Font size control drives a CSS variable on both slides.
  const applyFont = () => {
    document.documentElement.style.setProperty("--slide-font-size", els.fontsize.value + "px");
    els.fontsizeVal.textContent = els.fontsize.value + "px";
  };
  els.fontsize.addEventListener("input", applyFont);
  applyFont();

  els.editor.addEventListener("input", onEditorInput);

  els.editToggle.addEventListener("click", () => {
    switchSide(activeSide === "original" ? "translated" : "original");
  });

  document.getElementById("md-toolbar").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-md]");
    if (btn) applyMarkdown(btn.dataset.md);
  });

  els.translateNow.addEventListener("click", () => scheduleTranslate(0));

  els.sourceLang.addEventListener("input", syncLabels);
  els.targetLang.addEventListener("input", syncLabels);

  els.swap.addEventListener("click", () => {
    const s = els.sourceLang.value;
    els.sourceLang.value = els.targetLang.value;
    els.targetLang.value = s;
    // Swap the slide contents too, so each language stays on its labelled side.
    const tmp = md.original; md.original = md.translated; md.translated = tmp;
    syncLabels();
    els.editor.value = md[activeSide];
    renderBoth();
  });

  // Pull non-secret config (model id + default languages) from the server.
  fetch("/api/config").then((r) => r.json()).then((cfg) => {
    if (cfg.model) els.modelName.textContent = cfg.model;
    const d = cfg.defaults || {};
    if (d.source_language) els.sourceLang.value = d.source_language;
    if (d.target_language) els.targetLang.value = d.target_language;
    syncLabels();
  }).catch(() => {});

  syncLabels();
  switchSide("original");
  renderBoth();
}

init();
