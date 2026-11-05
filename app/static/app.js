"use strict";

const $ = (id) => document.getElementById(id);

const state = {
  canStart: true,  // server says a run slot is free (MAX_PARALLEL_RUNS)
  stages: [],
  maxArticles: 5,
  configOk: false,
  runId: null,
  run: null,
  source: null,
  selectedArticle: null,
  refreshing: false,
  destinations: [],
  publishKey: null,
  publishTimer: null,
  dismissedAccounts: new Set(),  // "runId:username" the operator chose to carry on without
  problemFor: null,
};

// ---------- helpers ----------

async function api(path, options) {
  const response = await fetch(path, options);
  let data = null;
  try { data = await response.json(); } catch (_) { /* no body */ }
  if (!response.ok) {
    const error = new Error(describeError(data, response.status));
    error.status = response.status;
    throw error;
  }
  return data;
}

function describeError(data, status) {
  if (data && typeof data.detail === "string") return data.detail;
  if (data && Array.isArray(data.detail) && data.detail.length) {
    return data.detail
      .map((item) => String(item.msg || "Invalid input").replace(/^Value error, /, ""))
      .join(" ");
  }
  return `Request failed (${status}).`;
}

function formatTime(iso) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime())
    ? ""
    : date.toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
}

function clock(iso) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleTimeString([], { hour12: false });
}

function make(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function stageLabel(key) {
  const found = state.stages.find((s) => s.key === key);
  return found ? found.label : "";
}

const STATUS_TEXT = {
  running: "In progress",
  done: "Done",
  failed: "Failed",
  cancelled: "Cancelled",
  interrupted: "Interrupted",
};

// ---------- setup ----------

async function loadStatus() {
  const status = await api("/api/status");
  state.stages = status.stages;
  state.maxArticles = status.config.max_articles;
  state.configOk = status.config.ok;
  state.canStart = status.can_start !== false;

  state.accounts = status.config.accounts || [];
  state.demosPerAccount = status.config.chats_per_account || 1;
  state.maxParallelArticles = status.config.max_parallel_articles || 0;
  renderAccounts(status.config.account_warnings || []);

  $("target").textContent = status.config.app_host ? `Target: ${status.config.app_host}` : "";
  $("count").max = String(state.maxArticles);
  $("count-hint").textContent = `Up to ${state.maxArticles} per run.`;
  renderFlavours(status.flavours || []);

  const banner = $("config-banner");
  if (status.config.ok) {
    banner.hidden = true;
  } else {
    banner.hidden = false;
    banner.textContent =
      `Setup incomplete: ${status.config.problems.join("; ")}. ` +
      "Fix it in the .env file and restart the container.";
  }
  return status;
}

function renderFlavours(flavours) {
  const select = $("flavour");
  const keep = select.value;
  select.replaceChildren();
  for (const flavour of flavours) {
    const option = make("option");
    option.value = flavour.key;
    option.textContent = flavour.label;
    select.append(option);
  }
  if (flavours.some((f) => f.key === keep)) select.value = keep;
  state.flavours = flavours;
  if (!select.dataset.bound) {
    select.dataset.bound = "1";
    select.addEventListener("change", showFlavourHint);
  }
  showFlavourHint();
}

function showFlavourHint() {
  const chosen = (state.flavours || []).find((f) => f.key === $("flavour").value);
  $("flavour-hint").textContent = chosen ? `Every article in this run is written for ${chosen.reader}.` : "";
}

// ---------- history ----------

async function loadHistory() {
  const runs = await api("/api/runs");
  const list = $("history");
  list.replaceChildren();
  $("history-empty").hidden = runs.length > 0;

  for (const run of runs) {
    const item = make("li");
    const button = make("button", "history-item");
    button.type = "button";
    button.setAttribute("aria-current", String(run.id === state.runId));

    button.append(make("span", "when", formatTime(run.created_at)));
    const count = run.articles.length;
    const what = make(
      "span",
      `what status-${run.status}`,
      `${STATUS_TEXT[run.status] || run.status} · ${count} of ${run.requested} article${run.requested === 1 ? "" : "s"}`
    );
    button.append(what);
    button.addEventListener("click", () => attach(run.id));
    item.append(button);
    list.append(item);
  }
  return runs;
}

// ---------- run view ----------

function appendLog(event) {
  const log = $("log");
  const nearBottom = log.scrollHeight - log.scrollTop - log.clientHeight < 40;
  const line = make("div", `line ${event.level || "info"}`);
  line.append(make("span", "ts", clock(event.ts)), document.createTextNode(event.msg));
  log.append(line);
  if (nearBottom) log.scrollTop = log.scrollHeight;
}

function renderStages(run) {
  const list = $("stages");
  list.replaceChildren();
  const articles = (run.progress && run.progress.articles) || null;
  if (!articles || !Object.keys(articles).length) {
    // sign-in (or an older run without per-article progress)
    const item = make("li", "", "Sign in to Irys");
    item.dataset.state = run.progress && run.progress.stage === "signin" && run.status === "running" ? "active"
      : run.status === "running" ? "pending" : run.status === "done" ? "done" : "pending";
    list.append(item);
    return;
  }
  const signin = make("li", "", "Signed in to Irys");
  signin.dataset.state = "done";
  list.append(signin);
  // articles run in parallel: one line each, with its own current stage
  Object.keys(articles).sort((x, y) => x - y).forEach((key) => {
    const a = articles[key];
    const text = a.status === "running" ? `Article ${key}: ${stageLabel(a.stage) || "starting"}`
      : a.status === "done" ? `Article ${key}: ready`
      : a.status === "failed" ? `Article ${key}: failed`
      : a.status === "cancelled" ? `Article ${key}: cancelled`
      : `Article ${key}: queued`;
    const item = make("li", "", text);
    item.dataset.state = a.status === "done" ? "done" : a.status === "running" ? "active" : a.status === "failed" ? "failed" : "pending";
    if (a.error) item.title = a.error;
    list.append(item);
  });
}

function statusLine(run) {
  const total = run.requested;
  const n = run.articles.length;
  const failed = (run.failures || []).length;
  switch (run.status) {
    case "running": {
      if (run.progress.stage === "signin") return "Signing in to Irys";
      const items = Object.values((run.progress && run.progress.articles) || {});
      const count = (s) => items.filter((a) => a.status === s).length;
      const parts = [`${count("running")} in progress`, `${count("done")} ready`];
      if (count("failed")) parts.push(`${count("failed")} failed`);
      if (count("queued")) parts.push(`${count("queued")} queued`);
      return `${total} article${total === 1 ? "" : "s"} · ${parts.join(" · ")}`;
    }
    case "done":
      return `Run complete. ${n} article${n === 1 ? "" : "s"} ready${failed ? `, ${failed} failed` : ""}.`;
    case "cancelled":
      return `Run cancelled. ${n} of ${total} article${total === 1 ? "" : "s"} finished before it stopped.`;
    case "interrupted":
      return run.error || "This run was interrupted.";
    default:
      return `Run failed${run.error ? `: ${run.error}` : "."}`;
  }
}

function renderRun(run) {
  state.run = run;
  $("run-empty").hidden = true;
  $("run-body").hidden = false;
  $("run-status").textContent = run.paused && run.status === "running"
    ? "Paused. Articles stop at the next stage; anything already in Irys finishes first."
    : statusLine(run);
  renderStages(run);
  $("cancel").hidden = run.status !== "running";
  // Pause: articles stop at the next stage boundary; anything already in Irys finishes first.
  $("pause").hidden = run.status !== "running";
  $("pause").textContent = run.paused ? "Resume run" : "Pause run";
  const unfinished = run.requested - run.articles.length;
  $("retry").hidden = run.status === "running" || unfinished <= 0;
  $("retry").textContent = `Retry ${unfinished} failed article${unfinished === 1 ? "" : "s"}`;
  $("publish-remaining").hidden = run.status === "running" || run.articles.length === 0;
  renderStats(run);
  renderAccountProblem(run);
  $("submit").disabled = !state.canStart || !state.configOk;
  $("submit").textContent = state.canStart ? "Generate" : "Run in progress";
  $("check-login").disabled = !state.canStart;
  renderArticles(run);
}

// One line of numbers once the run is over: wall clock time, how many articles came out, and the average
// MODEL cost per article. The model bill is the only metered part; Irys, WordPress and the browser are not
// in it, and the prices are Anthropic's list prices held in llm.py.
function minutesBetween(from, to) {
  if (!from || !to) return null;
  const ms = Date.parse(to) - Date.parse(from);
  return ms > 0 ? Math.round(ms / 60000) : null;
}

function renderStats(run) {
  const box = $("run-stats");
  box.hidden = run.status === "running" || run.articles.length === 0;
  if (box.hidden) return;

  const parts = [];
  const mins = minutesBetween(run.created_at, run.finished_at);
  if (mins !== null) {
    const spent = mins < 60 ? `${mins} min` : `${Math.floor(mins / 60)} h ${mins % 60} min`;
    parts.push(`Took <b>${spent}</b>`);
    // throughput, not how long one article takes: articles run in parallel across the accounts
    if (run.articles.length) parts.push(`one every <b>${(mins / run.articles.length).toFixed(1)} min</b>`);
  }
  parts.push(`<b>${run.articles.length} of ${run.requested}</b> article${run.requested === 1 ? "" : "s"}`);

  const costs = run.articles.map((a) => a.cost_usd).filter((c) => typeof c === "number");
  if (costs.length) {
    const total = costs.reduce((sum, c) => sum + c, 0);
    const missing = run.articles.length - costs.length;
    parts.push(`<b>$${(total / costs.length).toFixed(2)}</b> average model cost per article`
      + ` ($${total.toFixed(2)} total${missing ? `, ${costs.length} of ${run.articles.length} counted` : ""})`);
  }
  box.innerHTML = parts.join(" &middot; ");
  box.title = "Model cost at list prices. Irys, WordPress and the browser are not metered.";
}

// An account that could not sign in: the run is already carrying on with the others. This asks whether to
// correct the password and let that account join, or to leave it out.
function openProblem(run) {
  if (!run || run.status !== "running") return null;
  return (run.account_problems || []).find((p) => !p.resolved && !state.dismissedAccounts.has(`${run.id}:${p.username}`)) || null;
}

function renderAccountProblem(run) {
  const problem = openProblem(run);
  const modal = $("account-modal");
  if (!problem) {
    modal.hidden = true;
    state.problemFor = null;
    return;
  }
  if (state.problemFor === `${run.id}:${problem.username}`) return;  // already open, do not wipe what is typed
  state.problemFor = `${run.id}:${problem.username}`;
  const working = run.accounts_signed_in || 0;
  // the error already names the account when the run used more than one, so do not say it twice
  $("account-modal-why").textContent = (problem.error || "").includes(problem.username)
    ? problem.error
    : `${problem.username} could not sign in: ${problem.error}`;
  $("account-modal-rest").textContent = working === 1
    ? "The run is carrying on with the 1 account that did sign in."
    : `The run is carrying on with the ${working} accounts that did sign in.`;
  $("fix-username").value = problem.username;
  $("fix-password").value = "";
  $("fix-error").hidden = true;
  modal.hidden = false;
  $("fix-password").focus();
}

function closeProblem(run, username) {
  state.dismissedAccounts.add(`${run.id}:${username}`);
  state.problemFor = null;
  $("account-modal").hidden = true;
}

$("fix-show").addEventListener("change", (event) => {
  $("fix-password").type = event.target.checked ? "text" : "password";
});

$("fix-retry").addEventListener("click", async () => {
  const run = state.run;
  const problem = openProblem(run);
  if (!run || !problem) return;
  const error = $("fix-error");
  const username = $("fix-username").value.trim();
  const password = $("fix-password").value;
  if (!username || !password) {
    error.textContent = "Enter the account and its password.";
    error.hidden = false;
    return;
  }
  const button = $("fix-retry");
  button.disabled = true;
  button.textContent = "Signing in…";
  try {
    const result = await api(`/api/runs/${run.id}/accounts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password, replaces: problem.username }),
    });
    if (result.ok) {
      $("fix-password").value = "";
      state.problemFor = null;
      $("account-modal").hidden = true;
      renderRun(result.run);
    } else {
      error.textContent = result.message;
      error.hidden = false;
    }
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  } finally {
    button.disabled = false;
    button.textContent = "Sign in and join the run";
  }
});

$("fix-skip").addEventListener("click", async () => {
  const run = state.run;
  const problem = openProblem(run);
  if (!run || !problem) return;
  closeProblem(run, problem.username);
  try {
    renderRun(await api(`/api/runs/${run.id}/accounts/skip`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: problem.username }),
    }));
  } catch (_) { /* the run carries on either way */ }
});

function renderArticles(run) {
  const list = $("articles");
  list.replaceChildren();
  $("results-empty").hidden = run.articles.length > 0 || (run.failures || []).length > 0;

  if (run.articles.length && state.selectedArticle === null) {
    state.selectedArticle = run.articles[0].index;
  }

  for (const article of run.articles) {
    const item = make("li");
    item.setAttribute("aria-current", String(article.index === state.selectedArticle));
    item.append(make("span", "article-title", article.title));

    const actions = make("div", "article-actions");
    const preview = make("button", "button", "Preview");
    preview.type = "button";
    preview.addEventListener("click", () => {
      state.selectedArticle = article.index;
      renderArticles(run);
      $("desk").scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
    const download = make("a", "button", "Download .docx");
    download.href = `/api/runs/${run.id}/articles/${article.index}/docx`;
    actions.append(preview, download);
    item.append(actions);
    list.append(item);
  }
  for (const failure of run.failures || []) {
    const item = make("li", "failed-article");
    item.append(make("span", "article-title", `Article ${failure.index} failed`), make("span", "failure-reason", failure.error));
    list.append(item);
  }
  renderDesk(run);
}

function renderDesk(run) {
  const article = run.articles.find((a) => a.index === state.selectedArticle);
  $("desk").hidden = !article;
  const holder = $("pages");
  if (!article) {
    holder.replaceChildren();
    holder.dataset.key = "";
    return;
  }
  const base = `/api/runs/${run.id}/articles/${article.index}`;
  const pages = article.pages || [];

  $("desk-title").textContent = article.title;
  $("desk-download").href = `${base}/docx`;
  $("desk-pdf").hidden = !article.pdf;
  $("desk-pdf").href = `${base}/pdf`;
  $("desk-notice").hidden = pages.length > 0;
  loadPublish(run.id, article.index);

  // Rebuild only when the selection changes, so the reader's scroll position survives refreshes.
  const key = `${run.id}:${article.index}:${pages.length}`;
  if (holder.dataset.key === key) return;
  holder.dataset.key = key;
  holder.replaceChildren();
  pages.forEach((_, i) => {
    const img = document.createElement("img");
    img.src = `${base}/pages/${i + 1}`;
    img.alt = `Page ${i + 1} of ${pages.length}: ${article.title}`;
    img.loading = "lazy";
    holder.append(img);
  });
}

// ---------- publish ----------

const PUBLISH_STATUS = { queued: "Queued", running: "Publishing…", published: "Published", failed: "Failed", skipped: "Skipped" };

async function loadDestinations() {
  try { state.destinations = await api("/api/publish/destinations"); } catch (_) { state.destinations = []; }
}

async function loadPublish(runId, index, force = false) {
  const key = `${runId}:${index}`;
  if (!force && state.publishKey === key) return;
  state.publishKey = key;
  clearTimeout(state.publishTimer);
  let record = { destinations: {}, active: false };
  try { record = await api(`/api/runs/${runId}/articles/${index}/publish`); } catch (_) { /* show defaults */ }
  if (state.publishKey !== key) return;
  renderPublish(record);
  if (record.active) state.publishTimer = setTimeout(() => loadPublish(runId, index, true), 2500);
}

// Where a first publish goes. Once the post exists its site is settled, because the remote id only means
// anything there, so the row then shows the site instead of offering a choice.
function sitePicker(sites, busy) {
  const select = make("select", "site-picker");
  select.id = "publish-site";
  select.disabled = Boolean(busy);
  for (const site of sites) {
    const option = document.createElement("option");
    option.value = site;
    option.textContent = site;
    select.append(option);
  }
  return select;
}

function renderPublish(record) {
  const list = $("destinations");
  const previouslyChecked = new Set([...list.querySelectorAll("input:checked")].map((i) => i.value));
  list.replaceChildren();
  const wp = record.destinations.wordpress || {};
  for (const dest of state.destinations) {
    const item = make("li");
    const done = record.destinations[dest.key] || {};
    const label = make("label");
    if (!dest.assisted && dest.key !== "lexblog") {
      const box = document.createElement("input");
      box.type = "checkbox";
      box.value = dest.key;
      box.disabled = !dest.available || record.active;
      box.checked = dest.available && previouslyChecked.has(dest.key);
      box.addEventListener("change", syncPublishControls);
      label.append(box);
    }
    label.append(document.createTextNode(dest.label));
    item.append(label, make("span", "method", dest.method));
    if (dest.key === "wordpress" && (dest.sites || []).length > 1) {
      item.append(done.site ? make("span", "method", done.site) : sitePicker(dest.sites, record.active));
    }
    if (done.status) {
      const chip = make("span", "pub-status", PUBLISH_STATUS[done.status] || done.status);
      chip.dataset.s = done.status;
      item.append(chip);
    }
    if (done.url && done.status === "published") {
      const link = make("a", "link", "Open");
      link.href = done.url;
      link.target = "_blank";
      link.rel = "noopener";
      item.append(link);
    }
    if (done.error) item.append(make("span", "pub-error", done.error));
    if (dest.assisted) {
      item.append(renderMediumStep(dest, wp, done));
    } else if (dest.reason) {
      item.append(make("span", "reason", dest.reason));
    }
    list.append(item);
  }
  $("publish-go").dataset.active = String(Boolean(record.active));
  $("publish-note").textContent = record.active ? "Publishing… this can take a few minutes." : "";
  syncPublishControls();
}

// Medium has no API for new integrations and blocks automated browsers, so it is a guided manual step.
function renderMediumStep(dest, wp, done) {
  const box = make("div", "assisted");
  if (wp.status !== "published" || !wp.url) {
    box.append(make("span", "reason", "Available once the article is published on WordPress.com."));
    return box;
  }
  const steps = make("ol", "assisted-steps");
  const open = make("button", "secondary small", "Open Medium import");
  open.type = "button";
  open.addEventListener("click", async () => {
    let copied = false;
    try { await navigator.clipboard.writeText(wp.url); copied = true; } catch (_) { /* shown below */ }
    window.open(dest.import_url, "_blank", "noopener");
    hint.textContent = copied ? "WordPress link copied. Paste it into Medium's import box." : `Copy this link: ${wp.url}`;
  });
  const hint = make("span", "reason", "");
  const step1 = make("li");
  step1.append(open, hint);
  steps.append(step1, make("li", null, "On Medium: paste the link, click Import, check the draft, then Publish."));
  const step3 = make("li");
  const input = document.createElement("input");
  input.type = "url";
  input.placeholder = "Published Medium story link";
  input.value = done.url || "";
  const save = make("button", "secondary small", done.url ? "Update link" : "Save link");
  save.type = "button";
  save.addEventListener("click", async () => {
    const error = $("publish-error");
    error.hidden = true;
    try {
      const rec = await api(`/api/runs/${state.run.id}/articles/${state.selectedArticle}/publish/medium`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url: input.value }),
      });
      renderPublish(rec);
    } catch (err) { error.textContent = err.message; error.hidden = false; }
  });
  step3.append(input, save);
  steps.append(step3);
  box.append(steps);
  return box;
}

function selectedDestinations() {
  return [...$("destinations").querySelectorAll("input:checked")].map((i) => i.value);
}

function syncPublishControls() {
  const chosen = selectedDestinations();
  const busy = $("publish-go").dataset.active === "true";  // a run going on elsewhere no longer blocks publishing
  $("publish-go").textContent = "Publish to WordPress.com";
  $("publish-go").disabled = busy || chosen.length === 0;
}

$("publish-go").addEventListener("click", async () => {
  if (!state.run || state.selectedArticle === null) return;
  const chosen = selectedDestinations();
  const names = state.destinations.filter((d) => chosen.includes(d.key)).map((d) => d.label).join(", ");
  if (!window.confirm(`Publish this article to ${names}?`)) return;
  const error = $("publish-error");
  error.hidden = true;
  try {
    const record = await api(`/api/runs/${state.run.id}/articles/${state.selectedArticle}/publish`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ destinations: chosen, site: $("publish-site") ? $("publish-site").value : "" }),
    });
    renderPublish(record);
    loadPublish(state.run.id, state.selectedArticle, true);
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  }
});

async function refreshRun() {
  if (!state.runId || state.refreshing) return;
  state.refreshing = true;
  try {
    const run = await api(`/api/runs/${state.runId}`);
    renderRun(run);
    if (run.finished_at) loadHistory();
  } catch (_) { /* transient; the next event retries */ }
  finally { state.refreshing = false; }
}

// ---------- live stream ----------

function closeStream() {
  if (state.source) {
    state.source.close();
    state.source = null;
  }
}

function openStream(runId, after = 0) {
  closeStream();
  let cursor = after;
  const source = new EventSource(`/api/runs/${runId}/events?after=${cursor}`);
  state.source = source;

  source.onmessage = (message) => {
    cursor = Number(message.lastEventId) || cursor + 1;
    const event = JSON.parse(message.data);
    if (event.kind === "log") appendLog(event);
    else if (event.kind === "state") refreshRun();
  };

  source.addEventListener("end", () => {
    closeStream();
    loadStatus().then(() => refreshRun());  // a slot may have freed up
    loadHistory();
  });

  source.onerror = () => {
    // EventSource would retry with the original `after`, replaying old lines.
    // Reconnect ourselves from the last event we actually processed.
    if (state.source !== source) return;
    source.close();
    setTimeout(() => {
      if (state.runId === runId && !(state.run && state.run.finished_at)) openStream(runId, cursor);
    }, 1500);
  };
}

async function attach(runId) {
  state.runId = runId;
  state.selectedArticle = null;
  $("log").replaceChildren();
  $("pages").dataset.key = "";
  const run = await api(`/api/runs/${runId}`);
  renderRun(run);
  openStream(runId, 0);
  loadHistory();
}

// ---------- form ----------

function showFormError(message) {
  const box = $("form-error");
  box.hidden = !message;
  box.textContent = message || "";
}

$("use-typed").addEventListener("change", () => {
  syncTypedAccount();
  updateAccountsHint();
});

$("show-passwords").addEventListener("change", (event) => {
  $("password").type = event.target.checked ? "text" : "password";
});

// Accounts configured in .env are offered as checkboxes (all ticked); the typed fields show only when none are configured.
function renderAccounts(warnings) {
  const configured = state.accounts.length > 0;
  $("accounts-field").hidden = !configured;
  $("typed-optional").hidden = !configured;
  $("typed-toggle-field").hidden = !configured;
  if (configured) $("typed-hint").textContent = "Extra account on top of the ticked ones, typed each time and never saved. Test accounts only.";
  syncTypedAccount();
  if (!configured) return;
  const box = $("accounts");
  box.innerHTML = "";
  state.accounts.forEach((name, i) => {
    const label = document.createElement("label");
    label.className = "checkbox";
    const input = document.createElement("input");
    input.type = "checkbox";
    input.name = "account";
    input.value = name;
    input.checked = true;
    input.addEventListener("change", updateAccountsHint);
    label.append(input, ` ${i + 1}. ${name}`);
    box.append(label);
  });
  state.accountWarnings = warnings;
  updateAccountsHint();
}

// The typed account is a tick, not a trap. With accounts in .env the fields only exist while the box is
// ticked, and nothing left (or autofilled) in them counts towards the run while it is not. With no .env
// accounts the typed one is the only way to sign in, so it stays on and the box is not offered.
function typedEnabled() {
  return state.accounts.length === 0 || $("use-typed").checked;
}

function syncTypedAccount() {
  const on = typedEnabled();
  $("typed-account").hidden = !on;
  if (!on) {
    $("username").value = "";
    $("password").value = "";
  }
}

function typedAccount() {
  if (!typedEnabled()) return { username: "", password: "" };
  return { username: $("username").value.trim(), password: $("password").value };
}

function updateAccountsCount() {
  const total = state.accounts.length;
  const n = selectedAccounts().length;
  const extra = typedAccount().username ? 1 : 0;
  $("accounts-count").textContent = total ? `${total} in .env, ${n + extra} in use${extra ? " (1 typed)" : ""}` : "";
}

function selectedAccounts() {
  return Array.from(document.querySelectorAll('#accounts input[name="account"]:checked')).map((el) => el.value);
}

function updateAccountsHint() {
  updateAccountsCount();
  const n = selectedAccounts().length + (typedAccount().username ? 1 : 0);
  const atOnce = state.maxParallelArticles || n * state.demosPerAccount + 2;
  const parts = [];
  if (n === 0) parts.push("Tick at least one account.");
  else parts.push(`Up to ${state.demosPerAccount} Irys chat${state.demosPerAccount === 1 ? "" : "s"} per account, ${atOnce} article${atOnce === 1 ? "" : "s"} worked on at once. Articles are dealt round-robin over the ticked accounts.`);
  if (state.accountWarnings && state.accountWarnings.length) parts.push(state.accountWarnings.join(" "));
  $("accounts-hint").textContent = parts.join(" ");
}

function readForm() {
  const values = {
    count: Number($("count").value),
    topics: $("topics").value.split("\n").map((line) => line.trim()).filter(Boolean),
    flavour: $("flavour").value || "default",
  };
  const typed = typedAccount();
  if (state.accounts.length) values.accounts = selectedAccounts();
  if (typedEnabled()) {
    values.username = typed.username;
    values.password = typed.password;
  }
  values.publish = $("auto-publish").checked;
  if (configuredSites().length > 1) values.sites = selectedSites();
  return values;
}

function accountFields(values) {
  const out = {};
  if (values.accounts) out.accounts = values.accounts;
  if (values.username !== undefined) { out.username = values.username; out.password = values.password; }
  return out;
}

function validateAccounts(values) {
  const typed = values.username !== undefined;
  const ticked = (values.accounts || []).length;
  if (!typed && !ticked) return "Tick at least one Irys account or type one.";
  if (typed) {
    if (!values.username) return "Enter the Irys username.";
    if (!values.password) return "Enter the Irys password.";
    if ((values.accounts || []).includes(values.username)) return "That account is already ticked in the list.";
  }
  return "";
}

function validate(values) {
  const problem = validateAccounts(values);
  if (problem) return problem;
  if (values.publish && values.sites && values.sites.length === 0) return "Tick at least one WordPress site, or turn publishing off.";
  if (!Number.isInteger(values.count) || values.count < 1) return "Number of articles must be at least 1.";
  if (values.count > state.maxArticles) return `Number of articles is capped at ${state.maxArticles} per run.`;
  return "";
}

$("run-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  showFormError("");
  const values = readForm();
  const problem = validate(values);
  if (problem) return showFormError(problem);

  $("submit").disabled = true;
  try {
    const run = await api("/api/runs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values),
    });
    $("password").value = "";
    await loadStatus();
    await attach(run.id);
  } catch (error) {
    showFormError(error.message);
    $("submit").disabled = !state.configOk || !state.canStart;
  }
});

async function testLogin() {
  showFormError("");
  const values = readForm();
  const problem = validateAccounts(values);
  if (problem) return showFormError(problem);
  const targets = (values.accounts || []).map((name) => ({ label: name, body: { accounts: [name] } }));
  if (values.username !== undefined) targets.push({ label: values.username, body: { username: values.username, password: values.password } });

  const button = $("check-login");
  button.disabled = true;
  $("submit").disabled = true;
  const box = $("check");
  box.hidden = true;
  const lines = [];
  let allOk = true;
  let screenshot = null;
  try {
    for (const [i, target] of targets.entries()) {
      button.textContent = targets.length > 1 ? `Testing ${i + 1} of ${targets.length}…` : "Testing…";
      const result = await api("/api/login-check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(target.body),
      });
      allOk = allOk && result.ok;
      lines.push(targets.length > 1 ? `${target.label}: ${result.message}` : result.message);
      if (result.screenshot && (!screenshot || !result.ok)) screenshot = result.screenshot;
    }
    box.hidden = false;
    box.dataset.ok = String(allOk);
    $("check-message").textContent = lines.join("\n");
    $("check-link").hidden = !screenshot;
    if (screenshot) {
      $("check-shot").src = screenshot;
      $("check-link").href = screenshot;
    }
  } catch (error) {
    showFormError(error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Test login";
    $("submit").disabled = !state.configOk || !state.canStart;
  }
}

$("check-login").addEventListener("click", testLogin);
$("username").addEventListener("input", () => { if (state.accounts.length) updateAccountsHint(); });

// Every configured WordPress site is offered, all ticked. Articles are dealt out in turn, so a run spreads
// evenly instead of landing wherever chance puts it.
function configuredSites() {
  const wp = (state.destinations || []).find((d) => d.key === "wordpress");
  return (wp && wp.sites) || [];
}

function selectedSites() {
  return Array.from(document.querySelectorAll('#sites input[name="site"]:checked')).map((el) => el.value);
}

function renderSites() {
  const sites = configuredSites();
  $("sites-field").hidden = sites.length < 2;
  if (sites.length < 2) return;
  const box = $("sites");
  if (box.childElementCount !== sites.length) {
    box.replaceChildren();
    for (const site of sites) {
      const label = make("label", "checkbox");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.name = "site";
      input.value = site;
      input.checked = true;
      input.addEventListener("change", updateSitesHint);
      label.append(input, document.createTextNode(" " + site));
      box.append(label);
    }
  }
  updateSitesHint();
}

function updateSitesHint() {
  const chosen = selectedSites();
  $("sites-hint").textContent = chosen.length === 0
    ? "Tick at least one site, or the run publishes nowhere."
    : chosen.length === 1
      ? `Every article goes to ${chosen[0]}.`
      : `Articles alternate between the ${chosen.length} ticked sites, one each in turn.`;
}

function renderAutoPublish() {
  const wp = (state.destinations || []).find((d) => d.key === "wordpress");
  const ok = Boolean(wp && wp.available);
  const box = $("auto-publish");
  box.disabled = !ok;
  if (!ok) box.checked = false;
  $("auto-publish-hint").textContent = ok
    ? "Closing step of the run. Articles post one after another, as soon as each one is ready."
    : `WordPress.com is not set up${wp && wp.reason ? ": " + wp.reason : ""}. Articles stay unpublished.`;
  renderSites();
}

// Failed articles resume after their last completed stage, so research and writing already paid for are reused.
// The Irys credentials are needed again because they are never stored.
$("retry").addEventListener("click", async () => {
  const error = $("retry-error");
  error.hidden = true;
  const values = readForm();
  const problem = validateAccounts(values);
  if (problem) {
    error.textContent = values.accounts ? problem : "Enter the Irys username and password in the form, then press Retry. They are not stored between runs.";
    error.hidden = false;
    return;
  }
  try {
    await api(`/api/runs/${state.runId}/retry`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(accountFields(values)),
    });
    await attach(state.runId);
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  }
});

$("publish-remaining").addEventListener("click", async () => {
  if (!state.runId) return;
  const note = $("retry-error");
  note.hidden = true;
  try {
    const result = await api(`/api/runs/${state.runId}/publish-remaining`, { method: "POST" });
    note.textContent = result.queued
      ? `Queued ${result.queued} article${result.queued === 1 ? "" : "s"} for WordPress.com. Watch the log.`
      : "Every finished article is already published or queued.";
    note.hidden = false;
  } catch (error) {
    note.textContent = error.message;
    note.hidden = false;
  }
});

$("pause").addEventListener("click", async () => {
  if (!state.runId) return;
  const paused = $("pause").textContent === "Resume run";
  try { await api(`/api/runs/${state.runId}/${paused ? "resume" : "pause"}`, { method: "POST" }); }
  catch (error) { showFormError(error.message); }
});

$("cancel").addEventListener("click", async () => {
  if (!state.runId) return;
  try { await api(`/api/runs/${state.runId}/cancel`, { method: "POST" }); }
  catch (error) { showFormError(error.message); }
});

// ---------- start ----------

(async function init() {
  try {
    const status = await loadStatus();
    await loadDestinations();
    renderAutoPublish();
    const runs = await loadHistory();
    if (!state.configOk) $("submit").disabled = true;

    const target = status.active_run || (runs[0] && runs[0].id);
    if (target) await attach(target);
  } catch (error) {
    const banner = $("config-banner");
    banner.hidden = false;
    banner.textContent = `Could not reach the service: ${error.message}`;
  }
})();
