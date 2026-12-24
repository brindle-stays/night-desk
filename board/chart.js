// One chart: how many guests are waiting, minute by minute, from 22:00 to midnight.
const LEFT = 80, RIGHT = 200, TOP = 20, BOTTOM = 46;

const clock = (minute) =>
  `${22 + Math.floor(minute / 60)}:${String(minute % 60).padStart(2, "0")}`;

// A round number a little above the highest value, in four equal steps.
function scale(highest) {
  const steps = [1, 2, 5, 10, 20, 25, 50, 100, 200, 500];
  const step = steps.find((one) => one * 4 >= highest) ?? Math.ceil(highest / 4);
  return [0, 1, 2, 3, 4].map((number) => number * step);
}

export function draw(svg, note, runs) {
  const width = svg.clientWidth;
  const height = Math.max(260, innerHeight - svg.getBoundingClientRect().top - 20);
  const lines = scale(Math.max(...runs.flatMap((run) => run.waiting)));
  const last = runs[0].waiting.length - 1;
  const x = (minute) => LEFT + (minute / last) * (width - LEFT - RIGHT);
  const y = (guests) =>
    height - BOTTOM - (guests / lines.at(-1)) * (height - TOP - BOTTOM);

  const grid = lines.filter((_, number) => number % 2 === 0).map((guests) =>
    `<line class="grid" x1="${LEFT}" x2="${x(last)}" y1="${y(guests)}" y2="${y(guests)}"/>
     <text x="${LEFT - 14}" y="${y(guests) + 11}" text-anchor="end">${guests}</text>`);
  const times = [0, 30, 60, 90].map((minute) =>
    `<text x="${x(minute)}" y="${height - 6}">${clock(minute)}</text>`);

  // The newer version is the colored line and lies on top.
  const order = runs.map((run, number) => [run, runs.length - 1 - number]);
  const paths = order.map(([run, style]) => {
    const points = run.waiting.map((guests, minute) => `${x(minute)},${y(guests)}`);
    return `<polyline class="run run-${style}" points="${points.join(" ")}"/>`;
  });
  const ends = runs.map((run) => y(run.waiting.at(-1)) + 11);
  if (runs.length === 2 && Math.abs(ends[0] - ends[1]) < 36) {
    const upper = runs[0].waiting.at(-1) >= runs[1].waiting.at(-1) ? 0 : 1;
    ends[upper] = ends[1 - upper] - 36;
  }
  const names = runs.map((run, number) =>
    `<text class="name" x="${x(last) + 14}" y="${ends[number]}">${run.name}</text>`);

  svg.setAttribute("height", height);
  svg.innerHTML = [...grid, ...times, ...paths, ...names,
    `<line id="cross" y1="${TOP}" y2="${height - BOTTOM}"/>`].join("");
  follow(svg, note, runs, x, last);
}

// Point at a minute to read it.
function follow(svg, note, runs, x, last) {
  const cross = svg.querySelector("#cross");
  svg.onpointermove = (event) => {
    const place = event.clientX - svg.getBoundingClientRect().left;
    const share = (place - x(0)) / (x(last) - x(0));
    const minute = Math.round(Math.min(1, Math.max(0, share)) * last);
    cross.setAttribute("x1", x(minute));
    cross.setAttribute("x2", x(minute));
    cross.style.visibility = "visible";
    note.textContent = `· ${clock(minute)} · ` +
      runs.map((run) => `${run.name}: ${run.waiting[minute]}`).join(" · ");
  };
  svg.onpointerleave = () => {
    cross.style.visibility = "hidden";
    note.textContent = "";
  };
}
