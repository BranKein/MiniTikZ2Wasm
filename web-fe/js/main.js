import { ERROR_CASES, VALID_CASES } from "./cases.js";
import { EXAMPLES } from "./examples.js";
import { createHighlighter } from "./highlight.js";
import { runPipeline } from "./pipeline.js";
import { STEPS } from "./steps.js";
import { VISUALIZERS } from "./visualizers.js";

const source = document.querySelector("#source");
const runButton = document.querySelector("#run");
const canvas = document.querySelector("#canvas");
const errorLog = document.querySelector("#error-log");
const highlighter = createHighlighter(source, document.querySelector("#backdrop"));
const boxes = [];

// Dropdowns: hand-written examples first, then cases generated from docs/test-cases.
// Picking one fills the input box.
function fillSelect(select, label, cases) {
  select.append(new Option(`${label} (${cases.length})`, ""));
  cases.forEach((c, i) => select.append(new Option(c.name, String(i))));
  select.addEventListener("change", () => {
    if (select.value === "") return;
    source.value = cases[Number(select.value)].code;
    highlighter.clear();
  });
}
fillSelect(document.querySelector("#examples"), "Examples", EXAMPLES);
fillSelect(document.querySelector("#valid-cases"), "Valid cases", VALID_CASES);
fillSelect(document.querySelector("#error-cases"), "Error cases", ERROR_CASES);

for (const step of STEPS) {
  const box = document.createElement("section");
  box.className = "step";
  box.innerHTML = `<h2></h2><div class="step-body"></div>`;
  box.querySelector("h2").textContent = step.name;
  document.querySelector("#steps").append(box);
  boxes.push({ box, body: box.querySelector(".step-body") });
}

// The right panel doubles as the graph and the error log.
function showCanvas() {
  errorLog.hidden = true;
  canvas.hidden = false;
}

function showErrors(text) {
  canvas.hidden = true;
  errorLog.hidden = false;
  errorLog.textContent = text;
}

function formatDiagnostics(diagnostics) {
  return diagnostics.map(({ code, line, column, message }) => {
    const location = line == null || column == null ? "" : `${line}:${column}: `;
    const label = code ? `error[${code}]` : "error";
    return `${location}${label}: ${message}`;
  }).join("\n");
}

function resetSteps() {
  for (const { box, body } of boxes) {
    box.dataset.state = "idle";
    body.replaceChildren();
  }
}

runButton.addEventListener("click", async () => {
  runButton.disabled = true;
  resetSteps();
  showCanvas();
  highlighter.clear();
  try {
    await runPipeline(STEPS, source.value, canvas, {
      onStart: (i) => { boxes[i].box.dataset.state = "running"; },
      onOutput: (i, output) => {
        boxes[i].box.dataset.state = "done";
        VISUALIZERS[STEPS[i].visualizer](boxes[i].body, output);
      },
      onFail: (i, { status, body }) => {
        boxes[i].box.dataset.state = "failed";
        if (body.errors?.length) {
          showErrors(formatDiagnostics(body.errors));
          highlighter.set(body.errors);
        } else {
          const message = status === 501 ? "not implemented yet" : (body.error ?? `HTTP ${status}`);
          VISUALIZERS.text(boxes[i].body, message);
        }
      },
    });
  } catch (error) {
    showErrors(error.message);
  } finally {
    runButton.disabled = false;
  }
});
