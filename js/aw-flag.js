/* Alexander Wang flagship guidelines: retype and reweight the type line, copy a color, and run the light in the store photos.
   The light is one slow loop, 48 seconds: the color climbs from the floor, settles, and falls back to the photo's own.
   With data-flow the whole gradient, blue to violet to pink and back, climbs the screens, once in 24 seconds.
   The third number in data-flow is how many turns it makes in the loop, two to each: 4 is once in 12 seconds.
   A fourth, 1, sends a band of light up the lit tubes every 8 seconds. */
(() => {
  const book = document.querySelector(".fl-book");
  if (!book) return;
  const $ = s => book.querySelector(s), $$ = s => [...book.querySelectorAll(s)];

  const line = $(".fl-try"), weights = $$(".fl-w button");
  if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
  line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
  weights.forEach(b => b.addEventListener("click", () => { line.style.fontWeight = b.dataset.w; weights.forEach(x => x.setAttribute("aria-pressed", x === b)); }));

  const say = $(".fl-say"), first = say.textContent; let t;
  $$(".fl-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  /* The photo stays the photo: only light of the screens' own hue turns, at its own brightness and depth; tubes breathe a little. */
  const LOOP = 48, FRAME = 1000 / 30, FRAG = `precision highp float;
    uniform sampler2D photo, map; uniform float t; uniform vec3 light; uniform vec4 flow; varying vec2 p;
    vec3 hsv(vec3 c) {
      float hi = max(c.r, max(c.g, c.b)), d = hi - min(c.r, min(c.g, c.b)) + 1e-5;
      float h = hi == c.r ? mod((c.g - c.b) / d, 6.) : hi == c.g ? (c.b - c.r) / d + 2. : (c.r - c.g) / d + 4.;
      return vec3(h * 60., d / (hi + 1e-5), hi);
    }
    vec3 rgb(vec3 c) { vec3 k = clamp(abs(mod(c.x / 60. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.); return c.z * mix(vec3(1.), k, c.y); }
    void main() {
      vec3 c = texture2D(photo, p).rgb, m = texture2D(map, p).rgb, h = hsv(c);
      float off = abs(mod(h.x - light.x + 540., 360.) - 180.);
      float is = m.r * (1. - smoothstep(light.y, light.y + 14., off)) * smoothstep(.05, .2, h.y) * smoothstep(.015, .07, h.y * h.z);
      float go = .5 - .5 * cos(6.28318 * (t - .15 * (1. - p.y)));   // the floor leads, the ceiling follows
      if (flow.x > 0.) go = .5 - .5 * cos(6.28318 * (max(flow.z, 2.) * t + (p.y - flow.y) * flow.x));
      vec3 turned = flow.x > 0. ? rgb(vec3(222. + 108. * go, mix(h.y, 1., .22), h.z)) : rgb(vec3(h.x + light.z * go, h.y, h.z)), eye = vec3(.3, .59, .11);
      float a = dot(c, eye), b = dot(turned, eye);
      turned = mix(turned, vec3(h.z), .75 * max(0., a - b) / max(.02, h.z - b));   // as bright to the eye as before: blue goes to lilac, not to ink
      turned *= mix(1., min(1., a / max(b, .01)), .4);
      vec3 lit = mix(c, turned, is);
      if (flow.w > 0.) {
        float band = .5 + .5 * cos(6.28318 * (6. * t + p.y * 3.2)); band *= band;   // tubes light one after another, floor to roof; the logo stays lit
        lit *= mix(1., .24 + 1.0 * band, m.g);
      } else lit *= 1. - m.g * .42 * (.5 - .5 * cos(6.28318 * (2. * t - p.y * 1.6)));
      float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
      gl_FragColor = vec4(lit + (n - .5) / 255., 1.);
    }`;
  let gl, cv, prog, u = {}, raf = 0, last = 0;
  const on = new Set();   // photos in view, each with its textures

  function init() {
    cv = document.createElement("canvas");
    gl = cv.getContext("webgl", { alpha: false, antialias: false });
    if (!gl) return false;
    prog = gl.createProgram();
    [[gl.VERTEX_SHADER, "attribute vec2 a; varying vec2 p; void main() { p = vec2(a.x + 1., 1. - a.y) / 2.; gl_Position = vec4(a, 0., 1.); }"], [gl.FRAGMENT_SHADER, FRAG]].forEach(([k, src]) => {
      const s = gl.createShader(k); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(prog, s);
    });
    gl.linkProgram(prog); gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(prog, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    ["photo", "map", "t", "light", "flow"].forEach(n => { u[n] = gl.getUniformLocation(prog, n); });
    gl.uniform1i(u.photo, 0); gl.uniform1i(u.map, 1);
    cv.addEventListener("webglcontextlost", () => { gl = null; const was = [...on]; on.clear(); was.forEach(x => { x.el.classList.remove("is-run"); x.el.on = null; }); setTimeout(() => was.forEach(x => { if (x.el.near) start(x.el); }), 600); });   // after sleep: begin again
    return true;
  }
  const texture = img => {
    const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(q => gl.texParameteri(gl.TEXTURE_2D, ...q));
    return x;
  };
  function draw(now) {
    raf = on.size && gl ? requestAnimationFrame(draw) : 0;
    if (!raf || now - last < FRAME - 4) return;
    last = now;
    gl.uniform1f(u.t, now / 1000 % LOOP / LOOP);
    on.forEach(x => {
      if (cv.width !== x.w || cv.height !== x.h) { cv.width = x.w; cv.height = x.h; }
      gl.viewport(0, 0, x.w, x.h); gl.uniform3f(u.light, ...x.light); gl.uniform4f(u.flow, ...x.flow);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, x.photo); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, x.map);
      gl.drawArrays(gl.TRIANGLES, 0, 3); x.cx.drawImage(cv, 0, 0);
      x.el.classList.add("is-run");
    });
  }
  /* A page opened as a file may not read its own pictures into WebGL, so there they come as data, in a script (aw_lights.py). */
  const local = location.protocol === "file:", ready = i => i.decode().catch(() => i.complete && i.naturalWidth ? 0 : new Promise((ok, no) => { i.onload = ok; i.onerror = no; }));
  const data = url => new Promise((ok, no) => {
    const n = url.match(/light-([^/]+)\.webp/)[1], s = document.createElement("script");
    s.src = url.replace(/light-[^/]+$/, "light-data/" + n + ".js"); s.onload = () => ok(window.awLight[n]); s.onerror = no; document.head.append(s);
  });
  async function start(el) {
    if (el.busy || el.off) return; el.busy = true;
    try {
      if (!gl && !init()) { el.off = true; return; }
      const img = el.querySelector("img"), map = new Image(); let pic = img; img.loading = "eager";
      if (local) { const d = await data(el.dataset.map); pic = new Image(); pic.src = d[0]; map.src = d[1]; } else map.src = el.dataset.map;
      await Promise.all([ready(pic), ready(map)]);
      if (!el.near || !gl) return;
      const w = Math.min(2000, Math.round(img.clientWidth * Math.min(devicePixelRatio, 2)));
      let c = el.querySelector("canvas"); if (!c) { c = document.createElement("canvas"); c.setAttribute("aria-hidden", "true"); el.append(c); }
      // drawn at the photo's own shape; CSS crops it the way it crops the photo
      c.width = w; c.height = Math.round(w * img.naturalHeight / img.naturalWidth);
      gl.activeTexture(gl.TEXTURE0);
      on.add(el.on = { el, w: c.width, h: c.height, cx: c.getContext("2d", { alpha: false }), light: el.dataset.light.split(",").map(Number), flow: [...(el.dataset.flow || "0,0").split(",").map(Number), 0, 0].slice(0, 4), photo: texture(pic), map: texture(map) });
      if (!raf) raf = requestAnimationFrame(draw);
    } catch (e) { el.tries = (el.tries || 0) + 1; if (el.tries > 3) el.off = true; else setTimeout(() => { if (el.near && !el.on) start(el); }, 1500); } finally { el.busy = false; }   // without it the photo simply stands still
  }
  const io = new IntersectionObserver(es => es.forEach(e => {
    const el = e.target; el.near = e.isIntersecting;
    if (el.near && !el.on) start(el);
    else if (!el.near && el.on) { if (gl) { gl.deleteTexture(el.on.photo); gl.deleteTexture(el.on.map); } on.delete(el.on); el.on = null; el.classList.remove("is-run"); }
  }), { rootMargin: "200px" });
  $$(".fl-ph").forEach(el => io.observe(el));
})();
