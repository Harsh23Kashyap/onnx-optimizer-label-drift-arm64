import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  image: string;
  orig_t1: number[]; orig_t1_scores: number[];
  opt_tN: number[]; opt_tN_scores: number[];
  opt_t1: number[]; opt_t1_scores: number[];
  orig_tN_rerun: number[]; orig_tN_rerun_scores: number[];
}
interface ModelData { comparisons: Record<string, Record<string, number>>; verdict: string; cases: Case[] }
type Data = StudyData & { models: Record<string, ModelData> };

const MODELS: Record<string, string> = { "resnet50-caffe2-v1-9": "ResNet50-caffe2", "shufflenet-9": "ShuffleNetV1" };
const SESSIONS: Record<string, { label: string; key: "opt_tN" | "orig_tN_rerun" | "opt_t1" }> = {
  opt_default: { label: "Optimized graph, default threads", key: "opt_tN" },
  rerun_default: { label: "Original graph rerun, default threads (control)", key: "orig_tN_rerun" },
  opt_single: { label: "Optimized graph, one thread", key: "opt_t1" },
};
const PREFS_KEY = "ditox-ledger-prefs";
const CLAIM_IDS = ["C1", "C3", "C5", "C7"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const exampleHost = document.querySelector<HTMLElement>("#example-ledger")!;

const el = <K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
};
const sci = (x: number) => x.toExponential(2);

// The signature visual: two rank columns joined by one hairline per class.
function ledgerSvg(left: number[], right: number[], highlight = -1): SVGSVGElement {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  const rowH = 26, top = 30, h = top + rowH * 10;
  svg.setAttribute("viewBox", `0 0 260 ${h}`);
  svg.setAttribute("class", "ledger");
  svg.setAttribute("role", "img");
  const same = left.every((c, i) => right[i] === c);
  svg.setAttribute("aria-label", `Ranks 1 to 10. ${same ? "Every class keeps its rank; no line crosses." : "Some classes change rank; their lines cross."}`);
  const t = (x: number, y: number, s: string, cls: string, anchor = "start") => {
    const n = document.createElementNS(ns, "text");
    n.setAttribute("x", String(x)); n.setAttribute("y", String(y)); n.setAttribute("class", cls); n.setAttribute("text-anchor", anchor);
    n.textContent = s; svg.appendChild(n);
  };
  t(70, 16, "original", "ledger-head", "end");
  t(190, 16, "compared", "ledger-head");
  left.forEach((cls, i) => {
    const y = top + rowH * i + 14;
    const j = right.indexOf(cls);
    if (j >= 0) {
      const line = document.createElementNS(ns, "line");
      line.setAttribute("x1", "80"); line.setAttribute("y1", String(y - 4));
      line.setAttribute("x2", "180"); line.setAttribute("y2", String(top + rowH * j + 10));
      line.setAttribute("class", i === highlight ? "join on" : "join");
      svg.appendChild(line);
    }
    t(22, y, String(i + 1), "ledger-rank", "end");
    t(70, y, String(cls), i === highlight ? "ledger-cls on" : "ledger-cls", "end");
  });
  right.forEach((cls, i) => t(190, top + rowH * i + 14, String(cls), i === highlight ? "ledger-cls on" : "ledger-cls"));
  return svg;
}

function render(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { model: "resnet50-caffe2-v1-9", session: "opt_default" });
  let model = MODELS[prefs.model] ? prefs.model : "resnet50-caffe2-v1-9";
  let session = SESSIONS[prefs.session] ? prefs.session : "opt_default";
  let index = 0;
  let highlight = -1;

  const first = data.models["resnet50-caffe2-v1-9"].cases[0];
  exampleHost.replaceChildren(ledgerSvg(first.orig_t1, first.opt_tN));
  const exNote = el("p", { class: "example-note" }, `${first.image}, ResNet50-caffe2, optimized at default threads: same order at every rank.`);
  exampleHost.appendChild(exNote);

  const controls = el("div", { class: "controls" });
  const modelGroup = el("div", { class: "toggle", role: "group", "aria-label": "Model" });
  const modelButtons = Object.entries(MODELS).map(([id, name]) => {
    const b = el("button", { type: "button", "data-model": id }, name);
    b.addEventListener("click", () => { model = id; index = 0; save(); update(); });
    modelGroup.appendChild(b);
    return b;
  });
  const imgLabel = el("label", { for: "case-image" }, "Image");
  const imgSelect = el("select", { id: "case-image" });
  imgSelect.addEventListener("change", () => { index = Number(imgSelect.value); update(); });
  const sesLabel = el("label", { for: "case-session" }, "Compare the single-thread original with");
  const sesSelect = el("select", { id: "case-session" });
  for (const [id, s] of Object.entries(SESSIONS)) sesSelect.appendChild(el("option", { value: id }, s.label));
  sesSelect.addEventListener("change", () => { session = sesSelect.value; save(); update(); });
  const imgField = el("div", { class: "field" }); imgField.append(imgLabel, imgSelect);
  const sesField = el("div", { class: "field" }); sesField.append(sesLabel, sesSelect);
  controls.append(modelGroup, imgField, sesField);

  const verdict = el("p", { id: "case-verdict", class: "case-verdict", "aria-live": "polite" });
  const bench = el("div", { class: "bench" });
  const ledgerHost = el("div", { class: "ledger-host" });
  const tableWrap = el("div", { class: "scroll-region", tabindex: "0", role: "region", "aria-label": "Scores for each rank" });
  bench.append(ledgerHost, tableWrap);

  const actions = el("div", { class: "actions" });
  const play = el("button", { type: "button", id: "play" }, "Walk the ten ranks");
  const pause = el("button", { type: "button", id: "pause" }, "Pause");
  const playState = el("span", { id: "playstate", class: "muted" }, "stopped");
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Download this comparison");
  actions.append(play, pause, playState, exportBtn);
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playState.hidden = true; }

  app.replaceChildren(controls, verdict, bench, actions);

  const playback = new Playback(10, 700, (i) => { highlight = i; drawCase(); }, (s) => { playState.textContent = s; if (s === "done") { highlight = -1; drawCase(); } });
  play.addEventListener("click", () => { playback.reset(); playback.play(); });
  pause.addEventListener("click", () => playback.pause());

  function save(): void { writePrefs(PREFS_KEY, { model, session }); }
  function current() {
    const c = data.models[model].cases[index];
    const key = SESSIONS[session].key;
    const right = c[key];
    const rightScores = c[`${key}_scores` as const];
    return { c, right, rightScores, same10: c.orig_t1.every((x, i) => right[i] === x),
      same5: c.orig_t1.slice(0, 5).every((x, i) => right[i] === x), same1: c.orig_t1[0] === right[0] };
  }
  function drawCase(): void {
    const { c, right, rightScores, same10, same5, same1 } = current();
    ledgerHost.replaceChildren(ledgerSvg(c.orig_t1, right, highlight));
    verdict.textContent = `${MODELS[model]}, ${c.image}: top-10 order ${same10 ? "identical" : "differs"}; top-5 ${same5 ? "identical" : "differs"}; top-1 ${same1 ? "identical" : "differs"}.`;
    const table = el("table");
    table.appendChild(el("caption", {}, `Scores, single-thread original against ${SESSIONS[session].label.toLowerCase()}`));
    const head = el("tr");
    for (const h of ["Rank", "Class (original)", "Score (original)", "Class (compared)", "Score (compared)", "Absolute difference"]) head.appendChild(el("th", { scope: "col" }, h));
    table.appendChild(el("thead")).appendChild(head);
    const body = table.appendChild(el("tbody"));
    c.orig_t1.forEach((cls, i) => {
      const tr = el("tr", i === highlight ? { class: "on" } : {});
      const j = right.indexOf(cls);
      const diff = j >= 0 ? Math.abs(rightScores[j] - c.orig_t1_scores[i]) : NaN;
      for (const v of [String(i + 1), String(cls), sci(c.orig_t1_scores[i]), String(right[i]), sci(rightScores[i]), Number.isNaN(diff) ? "class absent" : sci(diff)]) tr.appendChild(el("td", {}, v));
      body.appendChild(tr);
    });
    tableWrap.replaceChildren(table);
  }
  function update(): void {
    modelButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.model === model)));
    imgSelect.replaceChildren(...data.models[model].cases.map((c, i) => el("option", { value: String(i) }, c.image.split("/")[1])));
    imgSelect.value = String(index);
    sesSelect.value = session;
    drawCase();
  }
  exportBtn.addEventListener("click", () => {
    const { c, right, rightScores, same10, same5, same1 } = current();
    downloadJson(`ditox-case-${model}-${session}-${c.image.split("/")[1].replace(/\W+/g, "-")}.json`, {
      model, session, image: c.image,
      original_single_thread: { top10: c.orig_t1, scores: c.orig_t1_scores },
      compared: { field: SESSIONS[session].key, top10: right, scores: rightScores },
      identical: { top1: same1, top5: same5, top10: same10 },
    }, data, CLAIM_IDS);
  });
  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!data.models || !data.models["resnet50-caffe2-v1-9"]?.cases?.length) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
