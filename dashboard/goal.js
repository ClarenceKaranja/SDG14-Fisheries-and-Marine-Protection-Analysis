/* SDG 14 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, svg, lineChart, bars, choices, countryList, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const pct = (v) => `${v.toFixed(1)}%`;
  /* Values are in thousand tonnes. */
  const weight = (v) => (v >= 1000 ? `${(v / 1000).toFixed(1)} million tonnes` : v >= 1 ? `${Math.round(v).toLocaleString("en-GB")} thousand tonnes` : `${Math.round(v * 1000)} tonnes`);
  const at = (s, year) => { const p = (s || []).find((q) => q[0] === year); return p ? p[1] : null; };
  const names = Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name]));

  $("finding").replaceChildren("Farms now produce more than the wild catch: ",
    el("b", {}, `${H.farmed_share} of every 100 kilograms of fish and seaweed produced in ${H.last} were farmed`), `, up from ${H.farmed_share_2000} in 2000.`);

  /* Guess first: 100 fish */
  (function () {
    const root = svg("svg", { viewBox: "0 0 400 130", "aria-hidden": "true" }), fish = [];
    for (let i = 0; i < 100; i++) {
      const f = svg("path", { d: "M1 7C4 2 10 2 13.500 6L17 3V11L13.500 8C10 12 4 12 1 7Z", transform: `translate(${(i % 20) * 20 + 1} ${Math.floor(i / 20) * 26 + 6})` });
      fish.push(f); root.append(f);
    }
    $("plot").append(root);
    const slider = $("guess"), truth = H.farmed_share;
    const paint = (n, cls) => fish.forEach((c, i) => c.setAttribute("class", i < n ? cls : ""));
    const reset = () => { $("guess-out").textContent = `${slider.value} of 100`; paint(+slider.value, "on"); $("answer").textContent = ""; };
    slider.addEventListener("input", reset);
    $("check").addEventListener("click", () => {
      paint(truth, "truth");
      $("answer").replaceChildren(Math.abs(slider.value - truth) <= 4 ? "Very close. " : `You said ${slider.value}. `,
        el("b", {}, `It is ${truth} of every 100 kilograms.`), ` Farming passed the wild catch in ${H.ahead_since}. China alone grows ${H.china_share}% of the farmed total.`);
    });
    reset();
  })();

  /* Wild against farmed, any place */
  const picker = $("country"), group = el("optgroup", { label: "World and regions" });
  for (const [id, r] of Object.entries(D.regions)) group.append(el("option", { value: id }, r.name));
  picker.append(group);
  countryList(picker, D.countries, names, (id, c) => at(c.s.wild, H.last) !== null && at(c.s.farmed, H.last) !== null && at(c.s.wild, H.last) + at(c.s.farmed, H.last) > 0);
  let lines;
  function draw() {
    const p = D.regions[picker.value] || D.countries[picker.value], w = at(p.s.wild, H.last), f = at(p.s.farmed, H.last);
    const before = at(p.s.wild, 2000);
    $("says").textContent = `${p.name} caught ${weight(w)} and farmed ${weight(f)} in ${H.last}, so ${Math.round((100 * f) / (w + f))}% was farmed.`
      + (before ? ` The wild catch was ${weight(before)} in 2000.` : "");
    const view = { series: [{ name: "Wild catch", colour: "var(--c3)", values: p.s.wild }, { name: "Farmed", colour: "var(--c2)", values: p.s.farmed }],
      format: weight, tick: (t) => (t === 0 ? "0" : t >= 1000 ? `${t / 1000}m` : t >= 1 ? `${t}k` : `${+(t * 1000).toFixed(1)}`), from: 1960, to: H.last, height: 320,
      max: Math.max(0.1, ...p.s.wild.map((v) => v[1]), ...p.s.farmed.map((v) => v[1])), label: `${p.name}: wild catch and farmed production since 1960.` };
    if (lines) lines.update(view); else lines = lineChart($("lines"), view);
  }
  picker.value = "KEN"; picker.addEventListener("change", draw); draw();

  /* Biggest producers */
  (function () {
    function show(way) {
      const year = way === "wild2000" ? 2000 : H.last, key = way === "farmed" ? "farmed" : "wild";
      const rows = Object.values(D.countries).map((c) => ({ name: c.name, v: at(c.s[key], year) })).filter((r) => r.v !== null).sort((a, b) => b.v - a.v);
      bars($("ranking"), { rows: rows.slice(0, 10).map((r) => ({ name: r.name, values: [{ value: r.v, text: weight(r.v), colour: key === "farmed" ? "var(--c2)" : "var(--c3)" }] })) });
    }
    $("rank-tools").append(choices("Show", "way", [["wild", `Wild catch, ${H.last}`], ["wild2000", "Wild catch, 2000"], ["farmed", `Farmed, ${H.last}`]], "wild", show));
    show("wild");
  })();

  /* Protected sea, by region */
  (function () {
    const select = $("region");
    for (const code of ["SSF", "MEA", "SAS", "EAS", "ECS", "LCN", "NAC"]) select.append(el("option", { value: code }, names[code]));
    function show() {
      const rows = Object.entries(D.countries).filter(([, c]) => c.region === select.value && at(c.s.marine, H.marine_year) !== null)
        .map(([id, c]) => ({ id, name: c.name, v: at(c.s.marine, H.marine_year) })).sort((a, b) => b.v - a.v);
      const good = rows.filter((r) => r.v >= 30).length;
      $("sea-says").textContent = `${names[select.value]}: ${good ? good : "none"} of ${rows.length} countries and territories with a figure ${good === 1 ? "has" : "have"} protected at least 30% of their waters.`;
      bars($("sea"), { max: 100, rows: rows.map((r) => ({ name: r.name, strong: r.id === "KEN", values: [{ value: r.v, text: pct(r.v), colour: r.v >= 30 ? "var(--c3)" : "var(--c1)" }] })) });
    }
    select.addEventListener("change", show); show();
  })();

  $("dates").textContent = dates(D.sources);
})();
