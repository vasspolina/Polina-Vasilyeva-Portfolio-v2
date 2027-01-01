/* The Fadaa map: a live vector map of the world (OpenStreetMap data, OpenFreeMap tiles, MapLibre) drawn in the colours of
   the original screen. It opens on New York, where the posted space is; Copenhagen keeps the streets and scale of the original. Previous and Next leaf through the spaces.
   Plain scripts throughout, so it also runs when the page is opened straight from its folder. */
(async () => {
const ml = window.maplibregl;
// every stop comes with the site (fadaa_tiles.py, one script a tile), the rest of the world from OpenFreeMap
const NEAR = new Set(window.FADAA_TILES), HERE = document.currentScript?.src || document.baseURI, wait = {}, kept = {};
window.fadaaTile = (k, b) => { wait[k]?.(b); delete wait[k]; };
const near = k => kept[k] ||= new Promise((ok, no) => {
  const e = document.createElement("script"); wait[k] = ok; e.src = new URL(`tiles/${k}.js`, HERE).href; e.onload = () => e.remove(); e.onerror = () => { delete kept[k]; e.remove(); no(new Error("tile " + k)); }; document.head.append(e);
}).then(b => new Response(new Blob([Uint8Array.from(atob(b), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
let world; const planet = () => world ||= fetch("https://tiles.openfreemap.org/planet").then(r => r.json()).then(j => j.tiles[0]).catch(e => { world = null; throw e; });
if (ml) {
  ml.setWorkerUrl(URL.createObjectURL(new Blob([window.FADAA_WORKER], { type: "text/javascript" })));
  ml.addProtocol("fadaa", async ({ url }, stop) => {
    const [z, x, y] = url.slice(8).split("/"), k = `${z}-${x}-${y}`;
    if (NEAR.has(k)) return { data: (await near(k)).slice(0) };   // the worker takes the buffer away, so it gets a copy
    const r = await fetch((await planet()).replace("{z}", z).replace("{x}", x).replace("{y}", y), { signal: stop.signal });
    if (!r.ok) throw new Error("tile " + k); return { data: await r.arrayBuffer() };
  });
}
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = $(".explore"), stage = $(".stage"), panel = $("#panel"), list = $("#list"), none = $("#none");
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, small = matchMedia("(max-width: 900px)");
const HOME = { center: [12.570351, 55.682397], zoom: 15.4476 }, OPEN = { center: [-73.96, 40.7265], zoom: 12.2 };   // Copenhagen as drawn, and the four New York spaces together

const C = { land: "#ebe3cd", tan: "#dfd2ae", park: "#a5b076", water: "#b9d3c2", road: "#f5f1e6", main: "#fdfcf8", high: "#f8c967", highEdge: "#e9bc62", motor: "#e98d58", motorEdge: "#db8555", local: "#806b63", ink: "#523735", waterInk: "#92998d", poi: "#93817c", border: "#c9b2a6" };
const R = ["Agipo"], M = ["Agipo Bold"];
const w = (...s) => ["interpolate", ["exponential", 1.6], ["zoom"], ...s];
const lin = (...s) => ["interpolate", ["linear"], ["zoom"], ...s];
const cls = (...c) => ["match", ["get", "class"], c, true, false];
const name = ["coalesce", ["get", "name:latin"], ["get", "name_en"], ["get", "name"]], en = ["coalesce", ["get", "name_en"], ["get", "name:latin"], ["get", "name"]];
// the wide white streets of the original: OpenStreetMap files them with the ordinary ones, so they are picked by name;
// the boulevard itself (landmarks.json, "wide") runs on the line it has in the original
const WIDE = ["all", ["match", ["get", "class"], ["service", "path"], false, true], ["match", ["get", "name"], ["Nørre Søgade", "Søtorvet", "Øster Søgade", "Vester Søgade", "H.C. Andersens Boulevard", "Jarmers Plads"], true, false]];
const DARK = ["any", WIDE, ["match", ["get", "name"], ["Nørre Voldgade", "Øster Voldgade"], true, false]];
const mark = k => ["==", ["get", "k"], k];
const line = (id, filter, color, width, more = {}) => ({ id, type: "line", source: "v", "source-layer": more.sl || "transportation", minzoom: more.min || 0, filter, layout: { "line-cap": more.dash ? "butt" : "round", "line-join": "round" }, paint: { "line-color": color, "line-width": width, ...(more.dash ? { "line-dasharray": more.dash } : {}), ...(more.o ? { "line-opacity": more.o } : {}) } });
const fill = (id, sl, filter, color, more = {}) => ({ id, type: "fill", source: "v", "source-layer": sl, ...(filter ? { filter } : {}), ...more, paint: { "fill-color": color } });
const text = (id, sl, filter, field, size, color, more = {}) => ({ id, type: "symbol", source: "v", "source-layer": sl, filter, minzoom: more.min || 0, maxzoom: more.max || 24, layout: { "text-field": field, "text-font": more.font || R, "text-size": size, "text-max-width": 7, ...more.layout }, paint: { "text-color": color, "text-halo-color": more.halo || C.road, "text-halo-width": more.hw ?? 1.6 } });
const street = { "symbol-placement": "line", "text-rotation-alignment": "map", "text-pitch-alignment": "viewport", "symbol-spacing": 260, "text-max-angle": 32, "text-padding": 2 };

const style = {
  version: 8,
  sources: { v: { type: "vector", tiles: ["fadaa://{z}/{x}/{y}"], maxzoom: 14, attribution: '<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">© OpenMapTiles</a> <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a>' }, marks: { type: "geojson", data: window.FADAA_MARKS } },
  layers: [
    { id: "land", type: "background", paint: { "background-color": lin(4, C.tan, 8, C.land) } },
    fill("wood", "landcover", cls("wood"), C.tan, { maxzoom: 11 }),
    fill("grounds", "landuse", cls("cemetery", "hospital", "stadium", "zoo"), C.tan, { minzoom: 11 }),
    fill("park", "landcover", ["all", cls("grass", "wood"), ["match", ["get", "subclass"], ["park", "recreation_ground", "forest", "wood", "village_green"], true, false]], C.park, { minzoom: 9 }),
    { id: "bare", type: "fill", source: "marks", minzoom: 13, filter: mark("bare"), paint: { "fill-color": C.land } },
    fill("water", "water", ["!=", ["get", "brunnel"], "tunnel"], C.water),
    line("river", ["all", cls("river", "canal"), ["!=", ["get", "brunnel"], "tunnel"]], C.water, w(8, .6, 14, 3, 18, 14), { sl: "waterway" }),
    { id: "marks", type: "fill", source: "marks", minzoom: 14, filter: mark("tan"), paint: { "fill-color": C.tan } },
    line("rail", ["all", cls("rail"), ["!=", ["get", "brunnel"], "tunnel"]], C.tan, w(11, .6, 15, 2, 18, 5), { min: 11 }),
    line("path", ["all", cls("path"), ["match", ["get", "subclass"], ["platform", "pedestrian", "corridor"], false, true], ["!=", ["get", "brunnel"], "tunnel"]], C.road, w(14, .8, 15.45, 1.5, 18, 3.2), { min: 14, dash: [3, 1.7] }),
    line("service", cls("service", "track"), C.road, w(14, .6, 15.45, 1.6, 18, 9), { min: 14 }),
    line("walk", ["all", ["==", ["geometry-type"], "LineString"], ["==", ["get", "subclass"], "pedestrian"]], C.road, w(13, .8, 15.45, 4.2, 18, 20), { min: 13 }),
    line("minor", cls("minor", "busway"), C.road, w(11.5, .4, 13, 1.4, 15.45, 4.8, 18, 24), { min: 11 }),
    line("tertiary", cls("tertiary"), C.road, w(10, .4, 13, 2, 15.45, 6, 18, 30), { min: 10 }),
    line("secondary", cls("secondary"), C.main, w(8, .4, 13, 4, 15.45, 16, 18, 56), { min: 8 }),
    line("wide", WIDE, C.main, w(11, 1, 13, 4, 15.45, 18, 18, 64), { sl: "transportation_name", min: 11 }),
    { id: "boulevard", type: "line", source: "marks", minzoom: 12, filter: mark("wide"), layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": C.main, "line-width": w(12, 2, 13, 5, 15.45, 20, 18, 70) } },
    line("high-edge", ["all", cls("primary", "trunk"), ["!=", ["get", "ramp"], 1]], C.highEdge, w(7, .6, 13, 5.6, 15.45, 17.6, 18, 62), { min: 7 }),
    line("high", ["all", cls("primary", "trunk"), ["!=", ["get", "ramp"], 1]], C.high, w(7, .4, 13, 4, 15.45, 15.6, 18, 58), { min: 7 }),
    line("motor-edge", cls("motorway"), C.motorEdge, w(5, .5, 10, 3, 13, 6.4, 18, 40), { min: 5 }),
    line("motor", cls("motorway"), C.motor, w(5, .3, 10, 2, 13, 4.8, 18, 36), { min: 5 }),
    line("border", ["all", ["==", ["get", "admin_level"], 2], ["!=", ["get", "maritime"], 1]], C.border, lin(1, .5, 6, 1.4), { sl: "boundary" }),
    line("border-s", ["all", ["==", ["get", "admin_level"], 4], ["!=", ["get", "maritime"], 1]], C.border, .7, { sl: "boundary", min: 3.5, dash: [3, 2] }),
    text("t-water", "water_name", ["==", ["geometry-type"], "Point"], en, lin(1, 11, 14, 15), C.waterInk, { hw: 0, layout: { "text-letter-spacing": .12 } }),
    text("t-minor", "transportation_name", ["all", ["any", cls("minor", "tertiary", "service"), ["==", ["get", "subclass"], "pedestrian"]], ["!", DARK]], name, lin(13, 11, 15.45, 18, 18, 22), C.local, { min: 13.5, layout: street }),
    text("t-wide", "transportation_name", ["any", DARK, cls("secondary", "primary", "trunk")], name, lin(12, 11, 15.45, 18.5, 18, 24), C.ink, { min: 12, halo: C.main, layout: street }),
    { id: "poi", type: "symbol", source: "v", "source-layer": "poi", minzoom: 16.8, filter: ["all", ["match", ["get", "class"], ["museum", "place_of_worship", "library"], true, false], ["has", "name"], ["<=", ["get", "rank"], 24]],
      layout: { "icon-image": ["match", ["get", "class"], "museum", "museum", "library", "library", "church"], "icon-size": lin(14.6, .7, 15.45, 1, 18, 1.2), "icon-padding": 26, "symbol-sort-key": ["get", "rank"],
        "text-field": name, "text-font": R, "text-size": 14, "text-anchor": "top", "text-offset": [0, 1.2], "text-optional": true, "text-max-width": 8 }, paint: { "text-color": C.poi, "text-halo-color": C.road, "text-halo-width": 1.6 } },
    { id: "signs", type: "symbol", source: "marks", minzoom: 14.4, maxzoom: 16.8, filter: mark("sign"), layout: { "icon-image": ["get", "i"], "icon-size": lin(14.4, .7, 15.45, 1, 18, 1.2), "icon-allow-overlap": true } },
    text("t-area", "place", cls("suburb", "quarter", "neighbourhood"), name, lin(11, 11, 15, 16), C.ink, { min: 11, max: 15, hw: 2, layout: { "text-padding": 12 } }),
    text("t-town", "place", cls("town", "village"), en, lin(8, 11, 13, 17), C.ink, { min: 8.5, max: 14 }),
    text("t-city", "place", cls("city"), en, lin(4, 11, 8, 17, 12, 26), C.ink, { min: 3.6, max: 13.5, font: M, layout: { "symbol-sort-key": ["get", "rank"] } }),
    text("t-country", "place", cls("country"), en, lin(1, 9.5, 5, 17), C.ink, { max: 6.5, layout: { "symbol-sort-key": ["get", "rank"], "text-padding": 6 } })
  ]
};

// the brown signs of the original, redrawn as vectors
const SIGN = {
  museum: '<path d="M22 11.2 32.4 18v1.6h-2V30h2v1.8H11.6V30h2V19.600h-2V18Z"/><path fill="#9d785e" d="M15.600 19.600h12.800V30H15.600Z"/><path d="M17.400 28.600v-7.800h2.200l2.400 3.700 2.400-3.700h2.200v7.800h-2.100v-4.400L22 27.200l-2.500-3v4.400Z"/>',
  church: '<path d="M12 31V21.200l2.300-2 2.300 2V31ZM27.400 31V21.200l2.300-2 2.300 2V31ZM18.200 31v-9.600c0-3.600 1.400-6.800 3.800-8.400 2.400 1.600 3.800 4.800 3.800 8.400V31h-1.500v-4.600h-4.600V31Z"/>',
  library: '<path d="M13.200 14.300c3 0 5.700.6 8 2.100v13.800c-1.600-1.700-3.700-2.400-8-2.400ZM30.800 14.300c-3 0-5.700.6-8 2.100v13.800c1.600-1.700 3.700-2.400 8-2.400Z"/>'
};
const sign = (map, k) => new Promise(ok => {
  const i = new Image(132, 132);
  i.onload = () => { const c = document.createElement("canvas"); c.width = c.height = 132; const x = c.getContext("2d"); x.drawImage(i, 0, 0, 132, 132); if (!map.hasImage(k)) map.addImage(k, x.getImageData(0, 0, 132, 132), { pixelRatio: 4.4 }); ok(); };
  i.onerror = ok;
  i.src = "data:image/svg+xml," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="132" height="132" viewBox="0 0 44 44"><circle cx="22" cy="23.200" r="17" fill="#6b5548" opacity=".45"/><circle cx="22" cy="22" r="16.800" fill="#fff"/><circle cx="22" cy="22" r="15" fill="#9d785e"/><g fill="#fff">${SVG(k)}</g></svg>`);
});
const SVG = k => SIGN[k];

/* spaces: the four of the original screen, and the cities of the home page */
const NYC = "New York City, United States";
const SPOTS = [
  { id: "a", at: [12.568439, 55.684358], shot: 1, lead: 1 }, { id: "b", at: [12.574481, 55.681794], shot: 4 },
  { id: "c", at: [12.568108, 55.680907], shot: 2, s: 1 }, { id: "d", at: [12.573694, 55.685183], shot: 3, s: 1 },
  { id: "new-york", at: [-73.9985, 40.7168], place: "New York", img: "new-york", lead: 1, city: 1 }, { id: "ny2", at: [-74.0045, 40.7485], shot: 0, ny: 1, s: 1 },
  { id: "ny3", at: [-73.926, 40.7625], shot: 2, ny: 1, s: 1 }, { id: "ny4", at: [-73.9155, 40.6925], shot: 1, ny: 1, s: 1 },
  { id: "berlin", at: [13.4014, 52.5265], place: "Berlin", img: "berlin", lead: 1, city: 1 },
  { id: "mexico", at: [-99.1587, 19.4193], place: "Mexico", img: "mexico", lead: 1, city: 1 },
  { id: "qatar", at: [51.5402, 25.2885], place: "Qatar", img: "qatar", lead: 1, city: 1 }
];
const ZOOM = { "new-york": 12.4, berlin: 14.6, mexico: 14.6, qatar: 14.2 };
const q = new URLSearchParams(location.search);
const full = panel.innerHTML;
let map, now = "ny2";

function show(s, open = true) {
  now = s.id; $$(".pin").forEach(p => p.classList.toggle("is-on", p.dataset.id === s.id));
  panel.innerHTML = full; $(".close", panel).onclick = () => { root.classList.add("is-closed"); map && map.resize(); };
  if (s.place) {   // the home page gives these places a name and a picture, and nothing else
    $("h1", panel).textContent = s.place; $$(".p-date, .p-where, .p-text, .p-n", panel).forEach(e => e.remove());
    const i = $(".shot img", panel); i.src = `img/${s.img}.webp`; i.alt = ""; i.style.cssText = "aspect-ratio:245/411;width:245px"; $(".btn", panel).remove();
  } else {
    fadaaShot(panel, s.shot); const link = () => { $(".btn", panel).href = "post.html?n=" + (+panel.dataset.i + 1); }; link();
    $(".shot", panel).onclick = () => { fadaaShot(panel, +panel.dataset.i + 1); link(); };
  }
  if (open && root.classList.contains("is-closed")) { root.classList.remove("is-closed"); map && map.resize(); }
}
const fly = (center, zoom) => map && (calm ? map.jumpTo({ center, zoom }) : map.flyTo({ center, zoom, speed: 1.6, curve: 1.5, maxDuration: 5000 }));
const by = v => { $$(".by button").forEach(b => b.setAttribute("aria-pressed", b.dataset.by === v)); list.hidden = v !== "list"; $(".zoom").hidden = v === "list"; $(".by").hidden = false; $(".turn").hidden = v === "list"; none.hidden = true; };
// leaf through the spaces: the map glides to each one, the panel turns with it
const go = s => { show(s); by("map"); fly(s.at, s.city || s.ny ? ZOOM[s.city ? s.id : "new-york"] : home()); };
const step = d => go(SPOTS[(SPOTS.findIndex(s => s.id === now) + d + SPOTS.length) % SPOTS.length]);
$$(".turn button").forEach(b => b.onclick = () => step(+b.dataset.d));
addEventListener("keydown", e => { if (/^Arrow(Left|Right)$/.test(e.key) && !e.metaKey && !e.altKey && !e.ctrlKey && !e.target.closest("input, .maplibregl-canvas")) { e.preventDefault(); step(e.key === "ArrowRight" ? 1 : -1); } });
$$(".by button").forEach(b => b.onclick = () => by(b.dataset.by));

const title = $("h1", panel).textContent, date = $(".p-date", panel).textContent;
SPOTS.filter(s => s.id === "ny2" || s.city).forEach(s => {
  const b = document.createElement("button"); b.type = "button";
  b.innerHTML = `<img src="img/${s.img || "space-1"}.webp" alt=""><span><b>${s.place || title}</b>${s.place ? "" : `${NYC}<br>${date}`}</span>`;
  b.onclick = () => go(s);
  list.append(b);
});

function search(t) {
  t = t.trim().toLowerCase(); if (!t) return;
  const hit = t.length > 1 && [["copenhagen københavn", "b"], ["new york city united states nyc", "new-york"], ["berlin germany", "berlin"], ["mexico city", "mexico"], ["qatar doha", "qatar"]].find(k => k[0].split(" ").some((_, i, a) => a.slice(i).join(" ").startsWith(t)));
  by("map"); none.hidden = !!hit; $(".by").hidden = $(".zoom").hidden = $(".turn").hidden = !hit; root.classList.toggle("is-closed", !hit); map && map.resize();
  if (hit) { const s = SPOTS.find(x => x.id === hit[1]); show(s); s.city ? fly(s.at, ZOOM[s.id]) : fly(HOME.center, home()); }
}
$(".find").addEventListener("submit", e => { e.preventDefault(); search($(".find input").value); });

const home = () => small.matches ? 14.5 : HOME.zoom;
const start = SPOTS.find(s => s.id === q.get("city"));
const first = start || SPOTS.find(s => s.id === now); show(first);

try {
  if (!ml) throw new Error("no map library");
  await Promise.allSettled([document.fonts.load('24px "Agipo"', "Aø"), document.fonts.load('24px "Agipo Bold"', "Aø")]);
  map = new ml.Map({ container: "map", style, center: start || small.matches ? first.at : OPEN.center, zoom: start ? ZOOM[start.id] : small.matches ? ZOOM["new-york"] : OPEN.zoom, minZoom: 1.2, maxZoom: 19, dragRotate: false, pitchWithRotate: false, touchPitch: false, attributionControl: false, pixelRatio: Math.max(2, devicePixelRatio), fadeDuration: 150 });
  map.addControl(new ml.AttributionControl({ compact: false }), "bottom-right");
  map.touchZoomRotate.disableRotation(); map.keyboard.disableRotation();
  Object.keys(SIGN).forEach(k => sign(map, k));
  map.on("styleimagemissing", e => SIGN[e.id] && sign(map, e.id));

  const pins = SPOTS.map(s => {
    const b = document.createElement("button"); b.type = "button"; b.className = "pin" + (s.s ? " is-s" : "") + (s.id === now ? " is-on" : ""); b.dataset.id = s.id; b.setAttribute("aria-label", s.place || title);
    b.innerHTML = root.dataset.mark + "<span>Fadaa</span>";
    b.addEventListener("click", e => { e.stopPropagation(); show(s); const z = map.getZoom(); if (z < 11) go(s); });
    return [s, b, new ml.Marker({ element: b }).setLngLat(s.at).addTo(map)];
  });
  const size = () => {
    const z = map.getZoom(), k = Math.max(.2, Math.min(1, 2 ** ((z - HOME.zoom) * .42))) * (small.matches ? .52 : 1);
    stage.style.setProperty("--k", k.toFixed(3)); pins.forEach(([s, b]) => { b.style.display = z < 10.5 && !s.lead ? "none" : ""; });
  };
  map.on("zoom", size); size();
  $$("[data-z]").forEach(b => b.onclick = () => map[b.dataset.z > 0 ? "zoomIn" : "zoomOut"]());
  new ResizeObserver(() => map.resize()).observe(stage);

  // Inside the portfolio the page keeps scrolling past the map; a click on the map hands it the wheel and the finger, leaving gives them back.
  const arm = on => { stage.classList.toggle("is-armed", on); map.scrollZoom[on ? "enable" : "disable"](); if (matchMedia("(pointer: coarse)").matches) map.dragPan[on ? "enable" : "disable"](); };
  if (window.top !== window) { arm(false); stage.addEventListener("pointerup", () => arm(true)); document.documentElement.addEventListener("pointerleave", e => e.pointerType === "mouse" && arm(false)); } else arm(true);
  window.fadaaMap = map;
} catch (e) { console.warn(e); by("list"); }
if (q.get("q")) search(q.get("q"));
})();
