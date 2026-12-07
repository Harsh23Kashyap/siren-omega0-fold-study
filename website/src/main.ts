import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Case {
  image: string;
  psnr: Record<string, number>;
  r: number;
  display: Record<string, string>;
  curves: Record<string, [number, number][]>;
  files: string[];
}
interface Claim { id: string; label: string; text: string; display_values: string[] }
interface Data extends StudyData {
  claims: Claim[];
  setting: { side: number; seed: number; steps: number; lr: string };
  cohort: { mean_r: number; ci95: [number, number]; n_images: number; call: string; default_case: string };
  cases: Case[];
}

const PREFS_KEY = "siren-omega0-prefs";
const SVG = "http://www.w3.org/2000/svg";
const ARMS = ["relu_pe", "siren_folded", "siren", "siren_folded_x30"];
const LEGEND_ORDER = ["siren", "siren_folded_x30", "siren_folded", "relu_pe"];
const LABEL: Record<string, string> = {
  siren: "SIREN",
  siren_folded: "Folded SIREN",
  relu_pe: "ReLU P.E.",
  siren_folded_x30: "Folded SIREN, sine layers at 30 times the step",
};
const CHART = { w: 640, h: 300, left: 40, right: 12, top: 12, bottom: 28, maxDb: 70, maxStep: 500 };

const $ = <T extends Element>(sel: string) => document.querySelector<T>(sel)!;
const status = $<HTMLElement>("#status");
const errorBox = $<HTMLElement>("#error");
const app = $<HTMLElement>("#app");

let data: Data;
let current: Case;
let compare: Case | null = null;
let shownIndex = Infinity;
let playing = false;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function svgEl(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((box) => {
    const claim = byId.get(box.dataset.claim!);
    if (!claim) throw new Error(`claim ${box.dataset.claim} missing`);
    box.replaceChildren(el("p", {}, claim.text), el("p", { class: "meta" }, `Claim ${claim.id}, ${claim.label}`));
  });
}

// The kept-share rule: ReLU P.E. at 0, SIREN at 1, the folded SIREN's tick at r.
function ruleSvg(r: number): SVGElement {
  const x = (v: number) => 4 + ((v + 0.1) / 1.1) * 152;
  const svg = svgEl("svg", { viewBox: "0 0 160 20", preserveAspectRatio: "none", "aria-hidden": "true", focusable: "false" });
  svg.append(
    svgEl("line", { x1: x(0), y1: 10, x2: x(1), y2: 10, class: "rule-line" }),
    svgEl("line", { x1: x(0), y1: 4, x2: x(0), y2: 16, class: "rule-end" }),
    svgEl("line", { x1: x(1), y1: 4, x2: x(1), y2: 16, class: "rule-end" }),
    svgEl("line", { x1: x(0.5), y1: 5, x2: x(0.5), y2: 15, class: "rule-half" }),
    svgEl("line", { x1: x(r), y1: 1, x2: x(r), y2: 19, class: "rule-tick" }),
  );
  return svg;
}

function buildCases(): void {
  const list = $<HTMLElement>("#cases");
  list.replaceChildren(...data.cases.map((c) => {
    const button = el("button", { type: "button", class: "case", "data-case": c.image, "aria-pressed": "false" });
    const rule = el("span", { class: "case-rule" });
    rule.append(ruleSvg(c.r));
    button.append(el("span", { class: "case-name" }, c.image), rule, el("span", { class: "case-val" }, `r ${c.display.r}`));
    button.addEventListener("click", () => select(c.image));
    return button;
  }));
}

function sx(step: number): number { return CHART.left + (step / CHART.maxStep) * (CHART.w - CHART.left - CHART.right); }
function sy(db: number): number { return CHART.top + (1 - db / CHART.maxDb) * (CHART.h - CHART.top - CHART.bottom); }

function drawChart(): void {
  const svg = $<SVGSVGElement>("#chart");
  const parts: SVGElement[] = [];
  for (let db = 0; db <= CHART.maxDb; db += 10) {
    parts.push(svgEl("line", { x1: CHART.left, y1: sy(db), x2: CHART.w - CHART.right, y2: sy(db), class: db === 0 ? "axis-line" : "grid-line" }));
    const label = svgEl("text", { x: CHART.left - 6, y: sy(db) + 4, "text-anchor": "end", class: "tick-label" });
    label.textContent = String(db);
    parts.push(label);
  }
  for (let step = 0; step <= CHART.maxStep; step += 100) {
    const label = svgEl("text", { x: sx(step), y: CHART.h - 8, "text-anchor": step === 0 ? "start" : step === CHART.maxStep ? "end" : "middle", class: "tick-label" });
    label.textContent = String(step);
    parts.push(label);
  }
  const points = current.curves.siren.length;
  const upto = Math.min(shownIndex, points - 1);
  for (const arm of ARMS) {
    const curve = current.curves[arm];
    if (!curve) continue;
    const pts = curve.slice(0, upto + 1).map(([s, p]) => `${sx(s).toFixed(1)},${sy(p).toFixed(1)}`).join(" ");
    parts.push(svgEl("polyline", { points: pts, class: `arm arm-${arm}` }));
  }
  if (upto < points - 1) {
    const step = current.curves.siren[upto][0];
    parts.push(svgEl("line", { x1: sx(step), y1: CHART.top, x2: sx(step), y2: sy(0), class: "cursor" }));
  }
  svg.replaceChildren(...parts);
  const values = LEGEND_ORDER.filter((a) => current.display[a]).map((a) => `${LABEL[a]} ${current.display[a]} dB`).join(", ");
  svg.setAttribute("aria-label", `PSNR record for ${current.image} over 500 Adam steps. At step 500: ${values}.`);
  svg.removeAttribute("aria-labelledby");
}

function swatch(arm: string): SVGElement {
  const svg = svgEl("svg", { viewBox: "0 0 32 12", "aria-hidden": "true", focusable: "false" });
  svg.append(svgEl("line", { x1: 2, y1: 6, x2: 30, y2: 6, class: `arm arm-${arm}` }));
  return svg;
}

function drawCase(): void {
  $<HTMLElement>("#case-title").textContent = `${current.image}, ${data.setting.side} by ${data.setting.side} pixels, seed ${data.setting.seed}`;
  document.querySelectorAll<HTMLButtonElement>(".case").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.case === current.image)));
  $<HTMLElement>("#legend").replaceChildren(...LEGEND_ORDER.filter((a) => current.display[a]).map((arm) => {
    const li = el("li");
    li.append(swatch(arm), el("span", { class: "lab" }, LABEL[arm]), el("span", { class: "val" }, `${current.display[arm]} dB at step 500`));
    return li;
  }));
  const r = $<HTMLElement>("#case-r");
  r.replaceChildren("Kept share at step 500: r ", el("span", { class: "fig" }, current.display.r), current.image === "astronaut" ? ". The dotted line is the mechanism check." : "");
  drawChart();
  buildCompare();
}

function buildCompare(): void {
  const selectBox = $<HTMLSelectElement>("#compare");
  if (compare && compare.image === current.image) compare = null;
  selectBox.replaceChildren(el("option", { value: "" }, "None"), ...data.cases.filter((c) => c.image !== current.image).map((c) => el("option", { value: c.image }, c.image)));
  selectBox.value = compare ? compare.image : "";
  const box = $<HTMLElement>("#compare-box");
  if (!compare) { box.hidden = true; return; }
  const table = $<HTMLTableElement>("#compare-table");
  const head = el("thead");
  const hr = el("tr");
  hr.append(el("th", { scope: "col" }, "Step 500"), el("th", { scope: "col", class: "num" }, current.image), el("th", { scope: "col", class: "num" }, compare.image));
  head.append(hr);
  const body = el("tbody");
  for (const [key, name] of [["siren", "SIREN (dB)"], ["siren_folded", "Folded SIREN (dB)"], ["relu_pe", "ReLU P.E. (dB)"], ["r", "Kept share r"]]) {
    const tr = el("tr");
    tr.append(el("th", { scope: "row" }, name), el("td", { class: "num" }, current.display[key]), el("td", { class: "num" }, compare.display[key]));
    body.append(tr);
  }
  table.replaceChildren(el("caption", { class: "meta" }, `${current.image} beside ${compare.image}, values from claim C3`), head, body);
  box.hidden = false;
}

function save(): void { writePrefs(PREFS_KEY, { image: current.image, compare: compare ? compare.image : "" }); }

function select(image: string): void {
  const found = data.cases.find((c) => c.image === image);
  if (!found) return;
  playback.pause();
  current = found;
  shownIndex = Infinity;
  setPlayState("full");
  drawCase();
  save();
}

function lastStep(): number { return current.curves.siren[current.curves.siren.length - 1][0]; }
function stepAt(i: number): number { return current.curves.siren[Math.min(i, current.curves.siren.length - 1)][0]; }

function setPlayState(state: "playing" | "paused" | "done" | "full"): void {
  playing = state === "playing";
  const button = $<HTMLButtonElement>("#play");
  button.textContent = playing ? "Pause" : "Play the 500 steps";
  button.setAttribute("aria-pressed", String(playing));
  const line = $<HTMLElement>("#playstate");
  if (state === "playing") line.textContent = `Playing, step ${stepAt(shownIndex)} of ${lastStep()}`;
  else if (state === "paused") line.textContent = `Paused at step ${stepAt(shownIndex)} of ${lastStep()}`;
  else if (state === "done") line.textContent = `Done: all ${lastStep()} steps drawn`;
  else line.textContent = reducedMotion.matches ? "Full record shown; motion is reduced" : "Full record shown";
}

const playback = new Playback(11, 450, (i) => {
  shownIndex = i;
  drawChart();
  if (playing) setPlayState("playing");
}, (s) => setPlayState(s));

function applyMotionPreference(): void {
  $<HTMLButtonElement>("#play").hidden = reducedMotion.matches;
  if (reducedMotion.matches) { playback.pause(); shownIndex = Infinity; if (current) { drawChart(); setPlayState("full"); } }
}

function wireControls(): void {
  $<HTMLButtonElement>("#play").addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    if (shownIndex >= current.curves.siren.length - 1) playback.jump(0);
    playback.play();
  });
  $<HTMLSelectElement>("#compare").addEventListener("change", (e) => {
    const value = (e.target as HTMLSelectElement).value;
    compare = data.cases.find((c) => c.image === value) ?? null;
    buildCompare();
    save();
  });
  $<HTMLButtonElement>("#export").addEventListener("click", () => {
    const record = (c: Case) => ({ image: c.image, psnr: c.psnr, r: c.r, display: c.display, files: c.files });
    const ids = ["C1", "C3", ...(current.image === "astronaut" || compare?.image === "astronaut" ? ["C6"] : [])];
    const name = `siren-omega0-case-${current.image}${compare ? "-vs-" + compare.image : ""}.json`;
    downloadJson(name, {
      setting: data.setting,
      case: record(current),
      compare_with: compare ? record(compare) : null,
      cohort: { mean_r: data.cohort.mean_r, ci95: data.cohort.ci95, n_images: data.cohort.n_images, call: data.cohort.call },
      checker: "python3 website/tools/check_export.py <this file>",
    }, data, ids);
  });
  reducedMotion.addEventListener("change", applyMotionPreference);
}

function render(loaded: StudyData): void {
  data = loaded as Data;
  if (!Array.isArray(data.cases) || data.cases.length === 0 || !data.cohort || !data.setting) throw new Error("unexpected data shape");
  fillClaims();
  buildCases();
  const prefs = readPrefs(PREFS_KEY, { image: data.cohort.default_case, compare: "" });
  const image = typeof prefs.image === "string" ? prefs.image : "";
  const other = typeof prefs.compare === "string" ? prefs.compare : "";
  current = data.cases.find((c) => c.image === image) ?? data.cases.find((c) => c.image === data.cohort.default_case) ?? data.cases[0];
  compare = data.cases.find((c) => c.image === other && c.image !== current.image) ?? null;
  applyMotionPreference();
  setPlayState("full");
  drawCase();
}

let wired = false;
async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.classList.remove("done");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const loaded = await loadData();
    render(loaded);
    if (!wired) { wireControls(); wired = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("done");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
