const input      = document.getElementById("puzzle-input");
const solveBtn   = document.getElementById("solve-btn");
const spinner    = document.getElementById("spinner");
const resultBox  = document.getElementById("result");
const explainer  = document.getElementById("explainer");
const resultBody = document.getElementById("result-body");
const stepsBody  = document.getElementById("steps-body");

// ── Example buttons ──────────────────────────────────────────────────────────
document.querySelectorAll(".examples button").forEach(btn => {
  btn.addEventListener("click", () => {
    input.value = btn.dataset.puzzle;
    input.focus();
  });
});

// ── Solve on Enter ───────────────────────────────────────────────────────────
input.addEventListener("keydown", e => {
  if (e.key === "Enter") solve();
});

solveBtn.addEventListener("click", solve);

// ── Main solve function ───────────────────────────────────────────────────────
async function solve() {
  const puzzle = input.value.trim();
  if (!puzzle) return;

  // Reset UI
  setVisible(resultBox, false);
  setVisible(explainer, false);
  setVisible(spinner, true);
  solveBtn.disabled = true;

  try {
    const res  = await fetch("/solve", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ puzzle }),
    });
    const data = await res.json();
    renderResult(data);
  } catch (err) {
    renderResult({ error: "Server error. Is Flask running?" });
  } finally {
    setVisible(spinner, false);
    solveBtn.disabled = false;
  }
}

// ── Render result ─────────────────────────────────────────────────────────────
function renderResult(data) {
  resultBody.innerHTML = "";
  stepsBody.innerHTML  = "";

  if (data.error) {
    resultBody.innerHTML = `<div class="error-msg">${data.error}</div>`;
    setVisible(resultBox, true);
    return;
  }

  // Mapping chips
  const grid = document.createElement("div");
  grid.className = "mapping-grid";
  Object.entries(data.mapping)
    .sort(([a], [b]) => a.localeCompare(b))
    .forEach(([letter, digit]) => {
      const chip = document.createElement("div");
      chip.className   = "mapping-chip";
      chip.textContent = `${letter} = ${digit}`;
      grid.appendChild(chip);
    });
  resultBody.appendChild(grid);

  // Verification equation
  const eq = document.createElement("div");
  eq.className   = "verification";
  eq.textContent = data.nums.slice(0, -1).join(" + ") + "  =  " + data.nums[data.nums.length - 1];
  resultBody.appendChild(eq);

  setVisible(resultBox, true);

  // Explanation steps
  data.steps.forEach((step, i) => {
    const div = document.createElement("div");
    div.className = "step";

    const title = document.createElement("div");
    title.className   = "step-title";
    title.textContent = `${i + 1}. ${step.title}`;
    div.appendChild(title);

    const lines = document.createElement("div");
    lines.className = "step-lines";
    step.lines.forEach(line => {
      const l = document.createElement("div");
      l.className   = "step-line";
      l.textContent = line;
      lines.appendChild(l);
    });
    div.appendChild(lines);
    stepsBody.appendChild(div);
  });

  setVisible(explainer, true);
}

// ── Utility ───────────────────────────────────────────────────────────────────
function setVisible(el, visible) {
  el.classList.toggle("visible", visible);
}
