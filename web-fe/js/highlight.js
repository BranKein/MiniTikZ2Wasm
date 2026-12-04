// Red wavy underlines in the source box for diagnostics that carry a line and column.
// A <textarea> cannot style part of its text, so a transparent copy of the text sits behind it
// (the "backdrop") and the marked ranges are drawn there. Both use the same font and `white-space: pre`.

const escapeHtml = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// How many characters to underline from `start` (0-based) on `line`: a whole word or number,
// a bracketed group like `(B)` or `{1/0}`, or a single character.
function markLength(line, start) {
  const ch = line[start];
  if (ch === undefined) return 0;
  if (/[\w\\.]/.test(ch)) return line.slice(start).match(/^[\w\\.]+/)[0].length;
  const close = { "(": ")", "{": "}" }[ch];
  if (close) {
    const end = line.indexOf(close, start);
    if (end !== -1) return end - start + 1;
  }
  return 1;
}

export function createHighlighter(textarea, backdrop) {
  let diagnostics = [];

  function render() {
    const lines = textarea.value.split("\n");
    const ranges = new Map(); // 0-based line -> [[start, length]]
    for (const { line, column } of diagnostics) {
      if (!Number.isInteger(line) || !Number.isInteger(column) || line < 1 || line > lines.length) continue;
      const start = Math.max(column - 1, 0);
      const length = Math.max(markLength(lines[line - 1], start), 1);
      ranges.set(line - 1, [...(ranges.get(line - 1) ?? []), [start, length]]);
    }
    backdrop.innerHTML = lines.map((text, i) => {
      const marks = (ranges.get(i) ?? []).sort((a, b) => a[0] - b[0]);
      let html = "";
      let pos = 0;
      for (const [start, length] of marks) {
        if (start < pos) continue; // overlapping range, already underlined
        html += escapeHtml(text.slice(pos, start));
        const end = Math.min(start + length, text.length);
        // An error past the end of the line (e.g. a missing `;`) underlines a trailing space.
        html += `<mark>${end > start ? escapeHtml(text.slice(start, end)) : " "}</mark>`;
        pos = Math.max(end, start);
      }
      return html + escapeHtml(text.slice(pos));
    }).join("\n") + "\n";
    syncScroll();
  }

  function syncScroll() {
    backdrop.scrollTop = textarea.scrollTop;
    backdrop.scrollLeft = textarea.scrollLeft;
  }

  textarea.addEventListener("scroll", syncScroll);
  // Editing moves the text, so stale marks would point at the wrong place.
  textarea.addEventListener("input", () => { diagnostics = []; render(); });

  return {
    set(list) { diagnostics = list ?? []; render(); },
    clear() { diagnostics = []; render(); },
  };
}
