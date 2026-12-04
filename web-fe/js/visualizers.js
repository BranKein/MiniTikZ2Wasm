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

function withToolbar(container, root) {
  const toolbar = el("div", "tree-toolbar");
  for (const [name, open] of [["Expand all", true], ["Collapse all", false]]) {
    const button = el("button", "", name);
    button.type = "button";
    button.addEventListener("click", () => {
      for (const d of root.querySelectorAll("details")) d.open = open;
    });
    toolbar.append(button);
  }
  container.replaceChildren(toolbar, root);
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

function parseTree(container, data) {
  const root = el("div", "tree");
  root.append(parseNode(data, 0));
  withToolbar(container, root);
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

function astTree(container, data) {
  const root = el("div", "tree");
  root.append(astNode(data, null, 0));
  withToolbar(container, root);
  return root;
}

// Semantic analysis output: `{ ast, symbols }` -> AST tree plus a symbol table.
function analysis(container, data) {
  const treeBox = el("div");
  astTree(treeBox, data.ast);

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

  const symbolsBox = el("div", "analysis-symbols");
  symbolsBox.append(el("h3", "", "Symbol table"), table);
  const astBox = el("div", "analysis-ast");
  astBox.append(el("h3", "", "AST"), treeBox);
  container.replaceChildren(astBox, symbolsBox);
}

export const VISUALIZERS = { text, parseTree, analysis };
