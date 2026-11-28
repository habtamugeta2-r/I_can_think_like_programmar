import "./style.css";

const PAGE_SIZE = 20;
const STORAGE_KEY = "problem-gym.completed.v1";
const numberFormat = new Intl.NumberFormat("en-US");
const padProblemId = (id) => String(id).padStart(5, "0");
const padBandId = (id) => String(id).padStart(2, "0");

const elements = {
  bandSelect: document.querySelector("#band-select"),
  categorySelect: document.querySelector("#category-select"),
  clearFilters: document.querySelector("#clear-filters"),
  heroProgressBar: document.querySelector("#hero-progress-bar"),
  heroProgressNumber: document.querySelector("#hero-progress-number"),
  heroProgressNote: document.querySelector("#hero-progress-note"),
  pagination: document.querySelector("#pagination"),
  problemList: document.querySelector("#problem-list"),
  randomButton: document.querySelector("#random-button"),
  resultSummary: document.querySelector("#result-summary"),
  searchInput: document.querySelector("#search-input"),
  statusSelect: document.querySelector("#status-select"),
  bandInsight: document.querySelector("#band-insight"),
};

let storageWarning = false;

const state = {
  problems: [],
  bands: [],
  bandById: new Map(),
  searchIndex: [],
  completed: readCompleted(),
  query: "",
  band: "",
  category: "",
  status: "all",
  page: 1,
  randomId: null,
};

function readCompleted() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    if (!Array.isArray(saved)) return new Set();
    return new Set(saved.filter((id) => Number.isInteger(id) && id >= 1 && id <= 20_000));
  } catch {
    storageWarning = true;
    return new Set();
  }
}

function persistCompleted() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify([...state.completed].sort((a, b) => a - b)));
    elements.heroProgressNote.textContent = state.completed.size
      ? "Saved on this device · not synced to other devices."
      : "Your progress stays on this device.";
  } catch {
    storageWarning = true;
  }
}

function normalize(value) {
  return String(value)
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[character]);
}

function setUpFromUrl() {
  const params = new URLSearchParams(window.location.search);
  state.query = params.get("q") || "";
  state.band = params.get("band") || "";
  state.category = params.get("category") || "";
  state.status = ["all", "todo", "done"].includes(params.get("status")) ? params.get("status") : "all";
  const page = Number.parseInt(params.get("page") || "1", 10);
  state.page = Number.isFinite(page) && page > 0 ? page : 1;
}

function syncUrl() {
  const url = new URL(window.location.href);
  for (const key of ["q", "band", "category", "status", "page"]) url.searchParams.delete(key);
  if (state.query.trim()) url.searchParams.set("q", state.query.trim());
  if (state.band) url.searchParams.set("band", state.band);
  if (state.category) url.searchParams.set("category", state.category);
  if (state.status !== "all") url.searchParams.set("status", state.status);
  if (state.page > 1) url.searchParams.set("page", String(state.page));
  window.history.replaceState({}, "", `${url.pathname}${url.search}${url.hash}`);
}

function buildSearchIndex() {
  state.searchIndex = state.problems.map((problem) => {
    const band = state.bandById.get(problem.band);
    return normalize([
      problem.id,
      padProblemId(problem.id),
      problem.title,
      problem.system,
      problem.category,
      problem.description,
      band?.name || "",
    ].join(" "));
  });
}

function fillFilters() {
  elements.bandSelect.innerHTML = '<option value="">All 20 levels</option>' + state.bands.map((band) => {
    return `<option value="${band.id}">Band ${padBandId(band.id)} — ${escapeHTML(band.name)}</option>`;
  }).join("");

  const categories = [...new Set(state.problems.map((problem) => problem.category))].sort((a, b) => a.localeCompare(b));
  elements.categorySelect.innerHTML = '<option value="">All disciplines</option>' + categories.map((category) => {
    return `<option value="${escapeHTML(category)}">${escapeHTML(category)}</option>`;
  }).join("");

  if (!state.bandById.has(Number(state.band))) state.band = "";
  if (!categories.includes(state.category)) state.category = "";
  elements.searchInput.value = state.query;
  elements.bandSelect.value = state.band;
  elements.categorySelect.value = state.category;
  elements.statusSelect.value = state.status;
}

function filteredProblems() {
  const terms = normalize(state.query.trim()).split(/\s+/).filter(Boolean);
  const selectedBand = Number(state.band);
  const matches = [];

  for (let index = 0; index < state.problems.length; index += 1) {
    const problem = state.problems[index];
    if (selectedBand && problem.band !== selectedBand) continue;
    if (state.category && problem.category !== state.category) continue;
    const isCompleted = state.completed.has(problem.id);
    if (state.status === "done" && !isCompleted) continue;
    if (state.status === "todo" && isCompleted) continue;
    if (terms.length && !terms.every((term) => state.searchIndex[index].includes(term))) continue;
    matches.push(problem);
  }

  return matches;
}

function updateProgress() {
  const completedCount = state.completed.size;
  const percentage = (completedCount / state.problems.length) * 100;
  elements.heroProgressNumber.innerHTML = `${numberFormat.format(completedCount)}<span> / ${numberFormat.format(state.problems.length)}</span>`;
  elements.heroProgressBar.style.width = `${percentage}%`;
  elements.heroProgressBar.parentElement.setAttribute("aria-valuemax", String(state.problems.length));
  elements.heroProgressBar.parentElement.setAttribute("aria-valuenow", String(completedCount));
  elements.heroProgressNote.textContent = storageWarning
    ? "Browser storage is unavailable; progress may not persist."
    : completedCount
      ? "Saved on this device · not synced to other devices."
      : "Your progress stays on this device.";
}

function updateBandInsight() {
  const band = state.bandById.get(Number(state.band));
  if (!band) {
    elements.bandInsight.hidden = true;
    elements.bandInsight.innerHTML = "";
    return;
  }

  let completedInBand = 0;
  for (const problem of state.problems) {
    if (problem.band === band.id && state.completed.has(problem.id)) completedInBand += 1;
  }

  elements.bandInsight.hidden = false;
  elements.bandInsight.innerHTML = `
    <div class="band-insight-main">
      <span class="band-insight-number">${padBandId(band.id)}</span>
      <div>
        <h3>${escapeHTML(band.name)}</h3>
        <p>${escapeHTML(band.description)}</p>
      </div>
    </div>
    <span class="band-insight-progress">${numberFormat.format(completedInBand)} / 1,000 complete</span>
  `;
}

function renderProblem(problem) {
  const completed = state.completed.has(problem.id);
  const band = state.bandById.get(problem.band);
  const picked = state.randomId === problem.id;

  return `
    <article class="problem-card${completed ? " is-completed" : ""}${picked ? " is-picked" : ""}" id="problem-${padProblemId(problem.id)}" tabindex="-1">
      <div class="problem-card-top">
        <div class="problem-identity">
          <div class="problem-meta-line">
            <span class="problem-id">#${padProblemId(problem.id)}</span>
            <span class="problem-level">Band ${padBandId(problem.band)} · ${escapeHTML(band?.name || "")}</span>
            ${picked ? '<span class="problem-level picked-badge">Surprise pick</span>' : ""}
          </div>
          <h3>${escapeHTML(problem.title)}</h3>
          <p class="problem-system">Built for <strong>${escapeHTML(problem.system)}</strong></p>
        </div>
        <button
          class="complete-button"
          type="button"
          data-complete-id="${problem.id}"
          aria-pressed="${completed}"
          aria-label="${completed ? "Undo completion for" : "Mark complete"} ${escapeHTML(padProblemId(problem.id))}: ${escapeHTML(problem.title)}"
        >
          <span class="complete-check" aria-hidden="true">${completed ? "✓" : "+"}</span>
          ${completed ? "Completed" : "Mark complete"}
        </button>
      </div>
      <p class="problem-description">${escapeHTML(problem.description)}</p>
      <div class="problem-card-footer">
        <span class="category-pill">${escapeHTML(problem.category)}</span>
        <span class="source-page">Source PDF · p. ${problem.page}</span>
      </div>
    </article>
  `;
}

function renderPagination(totalItems, totalPages) {
  if (totalPages <= 1) {
    elements.pagination.innerHTML = "";
    return;
  }

  const buttons = [];
  const start = Math.max(1, Math.min(state.page - 2, totalPages - 4));
  const end = Math.min(totalPages, start + 4);
  buttons.push(`<button class="page-button" type="button" data-page="${state.page - 1}" aria-label="Previous page" ${state.page === 1 ? "disabled" : ""}>←</button>`);

  if (start > 1) {
    buttons.push('<button class="page-button" type="button" data-page="1" aria-label="Page 1">1</button>');
    if (start > 2) buttons.push('<span class="page-ellipsis" aria-hidden="true">…</span>');
  }

  for (let page = start; page <= end; page += 1) {
    buttons.push(`<button class="page-button" type="button" data-page="${page}" aria-label="Page ${page}" ${page === state.page ? 'aria-current="page"' : ""}>${page}</button>`);
  }

  if (end < totalPages) {
    if (end < totalPages - 1) buttons.push('<span class="page-ellipsis" aria-hidden="true">…</span>');
    buttons.push(`<button class="page-button" type="button" data-page="${totalPages}" aria-label="Page ${totalPages}">${numberFormat.format(totalPages)}</button>`);
  }

  buttons.push(`<button class="page-button" type="button" data-page="${state.page + 1}" aria-label="Next page" ${state.page === totalPages ? "disabled" : ""}>→</button>`);
  elements.pagination.innerHTML = buttons.join("");
}

function renderCatalog() {
  updateProgress();
  updateBandInsight();

  const matches = filteredProblems();
  const totalItems = matches.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / PAGE_SIZE));
  state.page = Math.min(Math.max(1, state.page), totalPages);
  const startIndex = (state.page - 1) * PAGE_SIZE;
  const pageProblems = matches.slice(startIndex, startIndex + PAGE_SIZE);

  if (totalItems === 0) {
    elements.resultSummary.textContent = "No challenges match those filters.";
    elements.problemList.innerHTML = `
      <div class="empty-state">
        <div>
          <h3>Nothing in this set yet.</h3>
          <p>Try a shorter search, choose a different level, or clear the filters.</p>
          <button class="button button-dark" type="button" data-clear-empty>Reset the library</button>
        </div>
      </div>
    `;
  } else {
    const first = startIndex + 1;
    const last = Math.min(startIndex + PAGE_SIZE, totalItems);
    const context = state.query.trim() || state.band || state.category || state.status !== "all" ? " matching challenges" : " challenges";
    elements.resultSummary.textContent = `Showing ${numberFormat.format(first)}–${numberFormat.format(last)} of ${numberFormat.format(totalItems)}${context}`;
    elements.problemList.innerHTML = pageProblems.map(renderProblem).join("");
  }

  elements.problemList.setAttribute("aria-busy", "false");
  elements.randomButton.disabled = totalItems === 0;
  elements.randomButton.setAttribute("aria-disabled", String(totalItems === 0));
  renderPagination(totalItems, totalPages);
  syncUrl();
}

function renderError(error) {
  console.error("Problem catalog could not be loaded:", error);
  elements.resultSummary.textContent = "The challenge library could not be loaded.";
  elements.problemList.setAttribute("aria-busy", "false");
  elements.problemList.innerHTML = `
    <div class="error-state">
      <div>
        <h3>We couldn’t load the problem library.</h3>
        <p>Check your connection and refresh this page. If you’re running the project locally, start it with <code>npm run dev</code>.</p>
      </div>
    </div>
  `;
  elements.randomButton.disabled = true;
}

function clearAllFilters() {
  state.query = "";
  state.band = "";
  state.category = "";
  state.status = "all";
  state.page = 1;
  state.randomId = null;
  elements.searchInput.value = "";
  elements.bandSelect.value = "";
  elements.categorySelect.value = "";
  elements.statusSelect.value = "all";
  renderCatalog();
}

function attachEvents() {
  let searchTimer;
  elements.searchInput.addEventListener("input", () => {
    state.query = elements.searchInput.value;
    state.page = 1;
    state.randomId = null;
    syncUrl();
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(renderCatalog, 75);
  });

  elements.bandSelect.addEventListener("change", () => {
    state.band = elements.bandSelect.value;
    state.page = 1;
    state.randomId = null;
    renderCatalog();
  });

  elements.categorySelect.addEventListener("change", () => {
    state.category = elements.categorySelect.value;
    state.page = 1;
    state.randomId = null;
    renderCatalog();
  });

  elements.statusSelect.addEventListener("change", () => {
    state.status = elements.statusSelect.value;
    state.page = 1;
    state.randomId = null;
    renderCatalog();
  });

  elements.clearFilters.addEventListener("click", clearAllFilters);

  elements.problemList.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target : null;
    const completeButton = target?.closest("[data-complete-id]");
    if (completeButton) {
      const id = Number(completeButton.dataset.completeId);
      if (state.completed.has(id)) state.completed.delete(id);
      else state.completed.add(id);
      state.randomId = null;
      persistCompleted();
      renderCatalog();
      return;
    }

    if (target?.closest("[data-clear-empty]")) clearAllFilters();
  });

  elements.randomButton.addEventListener("click", () => {
    const matches = filteredProblems();
    if (!matches.length) return;
    const problem = matches[Math.floor(Math.random() * matches.length)];
    state.randomId = problem.id;
    state.page = Math.floor(matches.indexOf(problem) / PAGE_SIZE) + 1;
    renderCatalog();
    window.requestAnimationFrame(() => {
      const card = document.getElementById(`problem-${padProblemId(problem.id)}`);
      card?.scrollIntoView({ behavior: "smooth", block: "center" });
      card?.focus({ preventScroll: true });
    });
  });

  elements.pagination.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target.closest("[data-page]") : null;
    if (!target || target.hasAttribute("disabled")) return;
    state.page = Number(target.dataset.page);
    state.randomId = null;
    renderCatalog();
    document.querySelector("#catalog-title").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  document.addEventListener("keydown", (event) => {
    const active = document.activeElement;
    const isTyping = active instanceof HTMLElement && (
      active.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(active.tagName)
    );
    if (event.key === "/" && !isTyping && !event.metaKey && !event.ctrlKey && !event.altKey) {
      event.preventDefault();
      elements.searchInput.focus();
    }
  });
}

async function start() {
  setUpFromUrl();
  attachEvents();

  try {
    const [problemsResponse, bandsResponse] = await Promise.all([
      fetch("/data/problems.json"),
      fetch("/data/bands.json"),
    ]);
    if (!problemsResponse.ok || !bandsResponse.ok) throw new Error("The catalog files were not found.");

    const [problems, bands] = await Promise.all([problemsResponse.json(), bandsResponse.json()]);
    if (!Array.isArray(problems) || problems.length !== 20_000 || !Array.isArray(bands) || bands.length !== 20) {
      throw new Error("The catalog data did not pass its basic integrity check.");
    }

    state.problems = problems;
    state.bands = bands;
    state.bandById = new Map(bands.map((band) => [band.id, band]));
    fillFilters();
    buildSearchIndex();
    renderCatalog();
  } catch (error) {
    renderError(error);
  }
}

start();
