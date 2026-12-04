// Output visualizers. A visualizer is `(container, data) => void` that renders a step's output
// into `container`. Register new ones here and reference them by key in steps.js.
function text(container, data) {
  const pre = document.createElement("pre");
  pre.textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
  container.replaceChildren(pre);
}

function el(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

const position = (n) => (n.line == null ? "" : `${n.line}:${n.column}`);

// One tree row: a <details> with children, or a plain <div> for a leaf.
function row(labelParts, children, open) {
  const label = el("span", "tree-label");
  for (const [className, content] of labelParts) label.append(el("span", className, content), " ");
  if (!children.length) {
    const leaf = el("div", "tree-leaf");
    leaf.append(label);
    return leaf;
  }
  const details = el("details", "tree-node");
  details.open = open;
  const summary = el("summary");
  summary.append(label);
  details.append(summary, ...children);
  return details;
}

function outlineView(root) {
  const wrapper = el("div");
  wrapper.actions = [];
  for (const [name, open] of [["Expand all", true], ["Collapse all", false]]) {
    const button = el("button", "", name);
    button.type = "button";
    button.addEventListener("click", () => {
      for (const d of root.querySelectorAll("details")) d.open = open;
    });
    wrapper.actions.push(button);
  }
  if (!root.querySelector("details")) wrapper.actions = [];
  wrapper.append(root);
  return wrapper;
}

// ---- Node-link diagram -------------------------------------------------------------------
// A generic tree `{ lines: [string], kind, title, terminal, children }` drawn as SVG: each node
// owns a slot as wide as its subtree, parents are centered over their children.
const SVG_NS = "http://www.w3.org/2000/svg";
const CHAR_W = 7.2, PAD = 16, NODE_H = 36, GAP = 10, ROW = 64, MARGIN = 16;

function svgEl(tag, attrs = {}) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
}

function diagramSvg(root, { alignTerminals }) {
  const measure = (n) => {
    n.w = Math.max(...n.lines.map((l) => l.length)) * CHAR_W + PAD;
    n.children.forEach(measure);
    const kids = n.children.reduce((sum, c) => sum + c.slot, 0) + GAP * Math.max(0, n.children.length - 1);
    n.slot = Math.max(n.w, kids);
    n.kidsWidth = kids;
  };
  let maxDepth = 0;
  const place = (n, left, depth) => {
    n.cx = left + n.slot / 2;
    n.depth = depth;
    maxDepth = Math.max(maxDepth, depth);
    let x = left + (n.slot - n.kidsWidth) / 2;
    for (const c of n.children) { place(c, x, depth + 1); x += c.slot + GAP; }
  };
  measure(root);
  place(root, MARGIN, 0);

  const width = root.slot + 2 * MARGIN;
  const height = maxDepth * ROW + NODE_H + 2 * MARGIN;
  const svg = svgEl("svg", { class: "diagram", width, height, viewBox: `0 0 ${width} ${height}` });
  svg.dataset.width = width;
  const edges = svgEl("g"), nodes = svgEl("g");
  svg.append(edges, nodes);
  const topOf = (n) => MARGIN + (alignTerminals && n.terminal ? maxDepth : n.depth) * ROW;
  const draw = (n) => {
    const y = topOf(n);
    for (const c of n.children) {
      edges.append(svgEl("line", { x1: n.cx, y1: y + NODE_H, x2: c.cx, y2: topOf(c), class: "edge" }));
      draw(c);
    }
    const g = svgEl("g", { class: `dnode ${n.kind}` });
    const title = svgEl("title");
    title.textContent = n.title;
    g.append(title, svgEl("rect", { x: n.cx - n.w / 2, y, width: n.w, height: NODE_H, rx: 6 }));
    n.lines.forEach((line, i) => {
      const t = svgEl("text", { x: n.cx, y: y + (n.lines.length === 1 ? 22 : 15 + i * 13), "text-anchor": "middle" });
      t.textContent = line;
      g.append(t);
    });
    nodes.append(g);
  };
  draw(root);
  return svg;
}

function diagramView(root, options) {
  const wrapper = el("div");
  const toolbar = el("div", "tree-toolbar");
  const svg = diagramSvg(root, options);
  // Starts fitted to the panel width; zoom buttons switch to pixel sizes, Reset fits again.
  const naturalWidth = Number(svg.dataset.width);
  const naturalHeight = Number(svg.getAttribute("viewBox").split(" ")[3]);
  let zoom = options.fit ? null : 1;
  const apply = () => {
    if (zoom === null) {
      svg.style.width = "100%";
      svg.style.maxWidth = `${naturalWidth}px`;
      svg.style.height = "auto";
      svg.removeAttribute("width");
      svg.removeAttribute("height");
    } else {
      svg.style.width = `${naturalWidth * zoom}px`;
      svg.style.maxWidth = "none";
      svg.style.height = `${naturalHeight * zoom}px`;
    }
  };
  const currentScale = () => svg.getBoundingClientRect().width / naturalWidth || 1;
  for (const [name, factor] of [["Zoom out", 0.8], ["Zoom in", 1.25], ["Fit", 0]]) {
    const button = el("button", "", name);
    button.type = "button";
    button.addEventListener("click", () => {
      zoom = factor ? Math.min(4, Math.max(0.05, (zoom ?? currentScale()) * factor)) : null;
      apply();
    });
    toolbar.append(button);
  }
  apply();
  wrapper.append(toolbar, svg);
  return wrapper;
}

function openModal(title, content) {
  const dialog = el("dialog", "modal");
  const header = el("div", "modal-header");
  const close = el("button", "", "Close");
  close.type = "button";
  close.addEventListener("click", () => dialog.close());
  header.append(el("strong", "", title), close);
  const body = el("div", "modal-body");
  body.append(content);
  dialog.append(header, body);
  dialog.addEventListener("close", () => dialog.remove());
  dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); });
  document.body.append(dialog);
  dialog.showModal();
}

// ---- View switcher: Diagram / Outline / Raw JSON ------------------------------------------
function withViews(container, data, views) {
  const tabs = el("div", "tree-toolbar view-tabs");
  const actions = el("span", "view-actions");
  const panes = {};
  const show = (name) => {
    for (const [key, view] of Object.entries(panes)) {
      const active = key === name;
      view.button.classList.toggle("active", active);
      if (active && !view.pane) { view.pane = view.build(); container.append(view.pane); }
      if (view.pane) view.pane.hidden = !active;
      if (active) actions.replaceChildren(...(view.pane.firstChild.actions ?? []));
    }
  };
  for (const [name, view] of Object.entries(views)) {
    const button = el("button", "", view.modal ? `${name} \u2197` : name);
    button.type = "button";
    if (view.modal) {
      button.addEventListener("click", () => openModal(name, view.modal()));
    } else {
      button.addEventListener("click", () => show(name));
      panes[name] = { button, build: () => { const pane = el("div", "view-pane"); pane.append(view()); return pane; } };
    }
    tabs.append(button);
  }
  tabs.append(actions);
  container.replaceChildren(tabs);
  show(Object.keys(views)[0]);
}

// A titled column; every step puts its raw JSON in the rightmost one.
function column(title, content, className = "") {
  const box = el("div", `col ${className}`.trim());
  box.append(el("h3", "", title), content);
  return box;
}

function rawColumn(data) {
  const holder = el("div", "raw-pane");
  text(holder, data);
  return column("Raw JSON", holder, "col-raw");
}

function layout(modifier, ...columns) {
  const grid = el("div", `cols ${modifier}`);
  grid.append(...columns);
  return grid;
}

// Left column of the parser and the AST: the view tabs plus their content.
function viewsColumn(title, data, views) {
  const holder = el("div");
  withViews(holder, data, views);
  return column(title, holder);
}

// Parser output: `{ rule, children, line, column }` rule nodes with lexer-token leaves
// `{ kind, text, line, column }`.
const OPEN_DEPTH = 3;

function parseNode(node, depth) {
  if (node.rule === undefined) {
    return row([["tok-kind", node.kind], ["tok-text", JSON.stringify(node.text)], ["pos", position(node)]], [], false);
  }
  const children = node.children.map((child) => parseNode(child, depth + 1));
  return row([["rule", node.rule], ["pos", position(node)]], children, depth < OPEN_DEPTH);
}

function parseDiagramNode(node) {
  if (node.rule === undefined) {
    return { lines: [node.kind, JSON.stringify(node.text)], kind: "terminal", terminal: true, title: `${node.kind} ${position(node)}`, children: [] };
  }
  return { lines: [node.rule], kind: "rule", title: `${node.rule} ${position(node)}`, children: node.children.map(parseDiagramNode) };
}

function parseTree(container, data) {
  const outline = () => { const root = el("div", "tree"); root.append(parseNode(data, 0)); return outlineView(root); };
  container.replaceChildren(layout("cols-2",
    viewsColumn("Parse tree", data, {
      Outline: outline,
      Diagram: { modal: () => diagramView(parseDiagramNode(data), { alignTerminals: false }) },
    }),
    rawColumn(data)));
}

// AST: `{ kind, ...fields, line, column }`. Scalar fields are shown on the row; object and
// array fields become child rows named after the field.
const HIDDEN = new Set(["kind", "line", "column"]);
const isNode = (v) => v !== null && typeof v === "object" && !Array.isArray(v) && "kind" in v;

function astNode(node, fieldName, depth) {
  const parts = [];
  if (fieldName) parts.push(["field", `${fieldName}:`]);
  parts.push(["rule", node.kind]);
  const children = [];
  for (const [key, value] of Object.entries(node)) {
    if (HIDDEN.has(key)) continue;
    if (Array.isArray(value)) {
      const items = value.map((item, i) => (isNode(item) ? astNode(item, `[${i}]`, depth + 2) : row([["tok-text", JSON.stringify(item)]], [], false)));
      children.push(row([["field", `${key}:`], ["pos", `${value.length} item${value.length === 1 ? "" : "s"}`]], items, depth + 1 < OPEN_DEPTH + 1));
    } else if (isNode(value)) {
      children.push(astNode(value, key, depth + 1));
    } else {
      parts.push(["attr", `${key}=${JSON.stringify(value)}`]);
    }
  }
  parts.push(["pos", position(node)]);
  return row(parts, children, depth < OPEN_DEPTH + 1);
}

function astOutline(data) {
  const root = el("div", "tree");
  root.append(astNode(data, null, 0));
  return outlineView(root);
}

// AST as a diagram: scalar fields go on a second line, node and array fields become children.
function astDiagramNode(node, fieldName) {
  const attrs = [];
  const children = [];
  for (const [key, value] of Object.entries(node)) {
    if (HIDDEN.has(key)) continue;
    if (Array.isArray(value)) {
      value.forEach((item, i) => { if (isNode(item)) children.push(astDiagramNode(item, `${key}[${i}]`)); });
    } else if (isNode(value)) {
      children.push(astDiagramNode(value, key));
    } else {
      attrs.push(`${key}=${JSON.stringify(value)}`);
    }
  }
  const lines = [fieldName ? `${fieldName}: ${node.kind}` : node.kind];
  if (attrs.length) lines.push(attrs.join(" "));
  return { lines, kind: "ast", title: `${node.kind} ${position(node)}`, children };
}

function astViews(data) {
  return {
    Outline: () => astOutline(data),
    Diagram: { modal: () => diagramView(astDiagramNode(data, null), { alignTerminals: false }) },
  };
}

// Semantic analysis output: `{ ast, symbols }` -> AST views, symbol table, raw JSON.
function analysis(container, data) {
  const table = el("table", "symbols");
  const head = table.createTHead().insertRow();
  for (const name of ["Kind", "Name", "Declared at"]) head.append(el("th", "", name));
  const body = table.createTBody();
  for (const symbol of data.symbols ?? []) {
    const tr = body.insertRow();
    const name = symbol.kind === "loopVariable" ? `\\${symbol.name}` : symbol.name;
    for (const value of [symbol.kind, name, position(symbol)]) tr.insertCell().textContent = value;
  }
  if (!body.rows.length) {
    const cell = body.insertRow().insertCell();
    cell.colSpan = 3;
    cell.textContent = "No declarations";
  }

  const scroll = el("div", "view-pane");
  scroll.append(table);
  container.replaceChildren(layout("cols-3",
    viewsColumn("AST", data.ast, astViews(data.ast)),
    column("Symbol table", scroll, "col-symbols"),
    rawColumn(data)));
}

// Lexer output: a flat token list `[{ kind, text, line, column }]` as a table, plus raw JSON.
function tokens(container, data) {
  const table = el("table", "symbols");
  const head = table.createTHead().insertRow();
  for (const name of ["Kind", "Text", "Line", "Column"]) head.append(el("th", "", name));
  const body = table.createTBody();
  for (const tok of data) {
    const tr = body.insertRow();
    for (const value of [tok.kind, JSON.stringify(tok.text), tok.line, tok.column]) tr.insertCell().textContent = value;
  }
  const scroll = el("div", "view-pane");
  scroll.append(table);
  container.replaceChildren(layout("cols-2", column("Tokens", scroll), rawColumn(data)));
}

export const VISUALIZERS = { text, tokens, parseTree, analysis };
