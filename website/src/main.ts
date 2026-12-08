import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Method = "naive" | "no_text" | "no_y" | "full";
interface World {
  seed: number; n: number; tau_sc: number; frac_hidden: number; frac_clipped: number; full_beats_both: boolean;
  sq_err: Record<Method, number>; estimates: Record<Method, number>;
}
type Data = StudyData & { worlds: World[] };

const METHODS: { key: Method; label: string; note: string }[] = [
  { key: "naive", label: "Naive", note: "drops rows with a hidden treatment" },
  { key: "no_text", label: "No text", note: "fills from confounder and outcome" },
  { key: "no_y", label: "No y", note: "fills from confounder and words" },
  { key: "full", label: "Full", note: "fills from confounder, outcome and words" },
];
const PREFS_KEY = "textcausal-bench";
const SAVED_SEED = 0;
const CELLS = 20;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const sci = (v: number) => {
  const [m, e] = v.toExponential(1).split("e");
  return `${m}e${Number(e)}`;
};
const pct = (v: number) => `${(v * 100).toFixed(1)}%`;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function cellStrip(w: World): string {
  const hidden = Math.round(w.frac_hidden * CELLS);
  const cells = Array.from({ length: CELLS }, (_, i) => `<span class="cell ${i < CELLS - hidden ? "seen" : "hidden"}"></span>`).join("");
  return `<div class="strip" role="img" aria-label="${hidden} of ${CELLS} treatment cells hollow, about ${pct(w.frac_hidden)} of rows hidden">${cells}</div>`;
}

function errorRows(w: World): string {
  const logs = METHODS.map((m) => Math.log10(w.sq_err[m.key]));
  const lo = Math.min(...logs) - 0.5, hi = Math.max(...logs);
  const best = METHODS.reduce((a, m) => (w.sq_err[m.key] < w.sq_err[a.key] ? m : a));
  return `<table class="errs" aria-label="Squared error of each method in world ${w.seed}">
    <thead><tr><th scope="col">Method</th><th scope="col">Squared error</th><th scope="col">Scale</th></tr></thead><tbody>${METHODS.map((m, i) => {
      const width = hi === lo ? 100 : Math.max(4, ((logs[i] - lo) / (hi - lo)) * 100);
      return `<tr${m.key === best.key ? ' class="best"' : ""}><th scope="row">${m.label}<span class="note">${m.note}</span></th><td class="num">${sci(w.sq_err[m.key])}</td><td class="bar-cell"><span class="bar${m.key === "full" ? " full" : ""}" style="width:${width.toFixed(1)}%"></span></td></tr>`;
    }).join("")}</tbody></table>`;
}

function verdict(w: World): string {
  return w.full_beats_both
    ? `Full beat both naive and no text in this world.`
    : `Full did not beat both naive and no text in this world.`;
}

function sheet(w: World): string {
  return `${cellStrip(w)}
    <dl class="pair-list facts">
      <dt>Hidden treatments</dt><dd class="num">${pct(w.frac_hidden)}</dd>
      <dt>Rows at the clip limit</dt><dd class="num">${pct(w.frac_clipped)}</dd>
      <dt>True effect</dt><dd class="num">${w.tau_sc.toFixed(4)}</dd>
    </dl>
    ${errorRows(w)}
    <p class="verdict ${w.full_beats_both ? "won" : "lost"}">${verdict(w)}</p>`;
}

function compareTable(a: World, b: World): string {
  return `<table class="cmp" aria-label="World ${a.seed} beside world ${b.seed}">
    <thead><tr><th scope="col">Measure</th><th scope="col">World ${a.seed}</th><th scope="col">World ${b.seed}</th></tr></thead>
    <tbody>
      <tr><th scope="row">Hidden treatments</th><td class="num">${pct(a.frac_hidden)}</td><td class="num">${pct(b.frac_hidden)}</td></tr>
      ${METHODS.map((m) => `<tr><th scope="row">${m.label}</th><td class="num">${sci(a.sq_err[m.key])}</td><td class="num">${sci(b.sq_err[m.key])}</td></tr>`).join("")}
      <tr><th scope="row">Full beat both</th><td>${a.full_beats_both ? "yes" : "no"}</td><td>${b.full_beats_both ? "yes" : "no"}</td></tr>
    </tbody></table>`;
}

const W = 640, H = 380, PAD = { l: 64, r: 16, t: 16, b: 48 };
function drawScatter(worlds: World[]): (seed: number) => void {
  const svg = $<HTMLElement>("#scatter") as unknown as SVGSVGElement;
  const ys = worlds.map((w) => Math.log10(w.sq_err.full));
  const y0 = Math.floor(Math.min(...ys)), y1 = Math.ceil(Math.max(...ys));
  const sx = (v: number) => PAD.l + v * (W - PAD.l - PAD.r);
  const sy = (v: number) => H - PAD.b - ((v - y0) / (y1 - y0)) * (H - PAD.t - PAD.b);
  let g = "";
  for (let t = 0; t <= 4; t++) {
    const x = sx(t / 4);
    g += `<line class="grid" x1="${x}" x2="${x}" y1="${PAD.t}" y2="${H - PAD.b}"/><text class="tick" x="${x}" y="${H - PAD.b + 20}" text-anchor="middle">${t * 25}%</text>`;
  }
  for (let v = y0; v <= y1; v++) {
    const y = sy(v);
    g += `<line class="grid" x1="${PAD.l}" x2="${W - PAD.r}" y1="${y}" y2="${y}"/><text class="tick" x="${PAD.l - 8}" y="${y + 4}" text-anchor="end">${v}</text>`;
  }
  g += `<text class="axis" x="${(PAD.l + W - PAD.r) / 2}" y="${H - 8}" text-anchor="middle">hidden share of rows</text>`;
  g += `<text class="axis" transform="translate(16 ${(PAD.t + H - PAD.b) / 2}) rotate(-90)" text-anchor="middle">log10 squared error, full</text>`;
  g += worlds.map((w) => `<circle class="dot ${w.full_beats_both ? "won" : "lost"}" cx="${sx(w.frac_hidden).toFixed(1)}" cy="${sy(Math.log10(w.sq_err.full)).toFixed(1)}" r="5"/>`).join("");
  g += `<circle id="ring" class="ring" r="10" cx="-20" cy="-20"/>`;
  svg.innerHTML = g;
  const ring = svg.querySelector("#ring")!;
  return (seed: number) => {
    const w = worlds.find((x) => x.seed === seed)!;
    ring.setAttribute("cx", sx(w.frac_hidden).toFixed(1));
    ring.setAttribute("cy", sy(Math.log10(w.sq_err.full)).toFixed(1));
  };
}

function fillClaims(data: StudyData): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = byId.get(el.dataset.claim!);
    if (!c) throw new Error(`claim ${el.dataset.claim} missing`);
    el.textContent = c.text;
  });
}

let playback: Playback | undefined;

function render(data: Data): void {
  fillClaims(data);
  const worlds = data.worlds;
  const bySeed = new Map(worlds.map((w) => [w.seed, w]));
  const saved = bySeed.get(SAVED_SEED)!;
  $("#saved-cap").textContent = `A saved world from our run: world ${saved.seed}, ${saved.n.toLocaleString("en-US")} rows`;
  $("#saved-sheet").innerHTML = sheet(saved);

  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: 1, filter: "all" });
  const valid = (s: unknown, d: number) => (typeof s === "number" && bySeed.has(s) ? s : d);
  let seed = valid(prefs.seed, SAVED_SEED);
  let other = valid(prefs.compare, 1);
  let filter = ["all", "won", "lost"].includes(String(prefs.filter)) ? String(prefs.filter) : "all";

  const filterSel = $<HTMLSelectElement>("#filter");
  const worldSel = $<HTMLSelectElement>("#world");
  const cmpSel = $<HTMLSelectElement>("#compare");
  const ring = drawScatter(worlds);
  const label = (w: World) => `World ${w.seed}: ${pct(w.frac_hidden)} hidden, full ${w.full_beats_both ? "won" : "did not win"}`;
  cmpSel.innerHTML = worlds.map((w) => `<option value="${w.seed}">${esc(label(w))}</option>`).join("");

  const save = () => writePrefs(PREFS_KEY, { seed, compare: other, filter });
  const show = () => {
    const w = bySeed.get(seed)!, o = bySeed.get(other)!;
    $("#sheet-seed").textContent = String(w.seed);
    $("#sheet").innerHTML = sheet(w);
    $("#compare-out").innerHTML = compareTable(w, o);
    worldSel.value = String(seed);
    cmpSel.value = String(other);
    ring(seed);
  };
  const fillWorlds = () => {
    const list = worlds.filter((w) => filter === "all" || (filter === "won") === w.full_beats_both);
    worldSel.innerHTML = list.map((w) => `<option value="${w.seed}">${esc(label(w))}</option>`).join("");
    if (!list.some((w) => w.seed === seed)) seed = list[0].seed;
  };
  filterSel.value = filter;
  fillWorlds();
  show();

  filterSel.onchange = () => { filter = filterSel.value; fillWorlds(); show(); save(); };
  worldSel.onchange = () => { seed = Number(worldSel.value); show(); save(); };
  cmpSel.onchange = () => { other = Number(cmpSel.value); show(); save(); };

  $("#export").onclick = () => {
    const a = bySeed.get(seed)!, b = bySeed.get(other)!;
    const pick = (w: World) => ({ seed: w.seed, n: w.n, tau_sc: w.tau_sc, frac_hidden: w.frac_hidden, sq_err: w.sq_err, full_beats_both: w.full_beats_both });
    downloadJson(`textcausal-worlds-${a.seed}-${b.seed}.json`, { kind: "world-pair", worlds: [pick(a), pick(b)] }, data, ["C1", "C9", "C10"]);
  };

  const order = [...worlds].sort((x, y) => x.frac_hidden - y.frac_hidden).map((w) => w.seed);
  const playBtn = $<HTMLButtonElement>("#play"), stateEl = $("#playstate");
  let state: "playing" | "paused" | "done" = "paused";
  playback?.pause();
  playback = new Playback(order.length, 150, (i) => {
    seed = order[i];
    if (filter !== "all") { filter = "all"; filterSel.value = "all"; fillWorlds(); }
    show();
  }, (s) => {
    state = s;
    stateEl.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Walk through by hidden share";
    playBtn.disabled = s === "done";
    if (s !== "playing") save();
  });
  playBtn.onclick = () => (state === "playing" ? playback!.pause() : playback!.play());
  $("#reset").onclick = () => { playback!.reset(); seed = SAVED_SEED; show(); save(); };
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    $("#reset").hidden = reducedMotion.matches;
    $("#playstate").hidden = reducedMotion.matches;
    $("#reduced-note").hidden = !reducedMotion.matches;
  };
  applyMotion();
  reducedMotion.onchange = applyMotion;
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  app.removeAttribute("data-ready");
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.worlds) || data.worlds.length === 0) throw new Error("no worlds in data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
