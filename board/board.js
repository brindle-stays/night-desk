// Gets the numbers of one run or two, and writes them on the page.
import { draw } from "./chart.js";

const asked = new URLSearchParams(location.search);
const names = (asked.get("compare") ?? asked.get("show") ?? "v2").split(",").slice(0, 2);
const element = (id) => document.getElementById(id);
const title = (name) => name.replace(/^v(\d+)/, "version $1").replace("-", ", ");
const word = (good) => (good ? "good" : "not yet");
const mark = (good) =>
  `<span class="${good ? "good" : "not-yet"}">${word(good)}</span>`;

function card([name, value, limit, good, source]) {
  return `<div class="card">${name}
    <div class="value"><b>${value}</b>${mark(good)}</div>
    <span class="quiet">limit ${limit} · ${source}</span></div>`;
}

function row(number, runs) {
  const [name, , limit, , source] = runs[0].numbers[number];
  const cells = runs.map((run) => {
    const [, value, , good] = run.numbers[number];
    return `<td><b>${value}</b>${mark(good)}</td>`;
  });
  return `<tr><td>${name}</td>${cells.join("")}
    <td class="quiet">${limit}</td><td class="quiet">${source}</td></tr>`;
}

function table(runs) {
  const heads = ["", ...runs.map((run) => title(run.name)), "limit", "from"];
  const rows = runs[0].numbers.map((_, number) => row(number, runs));
  return `<table><tr>${heads.map((head) => `<th>${head}</th>`).join("")}</tr>
    ${rows.join("")}</table>`;
}

async function load(name) {
  const answer = await fetch(`runs/${name}`);
  if (!answer.ok) throw new Error(`There is no run of ${name} yet.`);
  return answer.json();
}

try {
  const runs = await Promise.all(names.map(load));
  element("title").textContent = runs.length === 1
    ? `The storm night, ${title(names[0])}` : "The storm night, side by side";
  element("about").textContent =
    `${runs[0].messages.toLocaleString("en-US")} messages · replay: Claude is a stand-in`;
  const numbers = element("numbers");
  numbers.className = runs.length === 1 ? "cards" : "";
  numbers.innerHTML = runs.length === 1
    ? runs[0].numbers.map(card).join("") : table(runs);
  const redraw = () => draw(element("chart"), element("minute"), runs);
  redraw();
  addEventListener("resize", redraw);
} catch (error) {
  element("about").textContent = error.message;
}
