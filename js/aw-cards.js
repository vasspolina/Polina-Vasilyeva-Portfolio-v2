/* The story cards write themselves again. Nobody is seen: a finger draws Velour Couture in the foam and Night Swim on the
   fogged window, letter by letter in the order a hand would, and on the glass the drops run once a letter is written;
   Basement Prep is scratched back into its paint. Each card has a plate without its title and a map of the moment each
   point is touched (dropNN-plate.webp, dropNN-order.png, from _mockup/aw/finger.py and story_cards.py); a small shader
   mixes the two by that map. Runs only on screen; a click pauses.
   Without JS or WebGL, or with reduced motion, the cards stay as they are. */
(() => {
  const CARDS = {   // write: seconds from the first touch to the last; soft: how long a point takes to clear; fresh: the wet light just behind the fingertip, on glass
    drop12: { write: 10.3, soft: .05, fresh: 0 }, drop13: { write: 12.8, soft: .06, fresh: .16 }, drop14: { write: 3.7, soft: .13, fresh: 0 } };
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const REST = 3.5, OUT = 1.4, GAP = .6, FIRST = 1;   // the first time, the title rests only FIRST seconds
  const clamp = v => Math.min(1, Math.max(0, v)), ease = v => { v = clamp(v); return v * v * (3 - 2 * v); };
  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
  const VS = "attribute vec2 p; varying vec2 v; void main() { v = vec2(p.x * .5 + .5, .5 - p.y * .5); gl_Position = vec4(p, 0., 1.); }";
  // r is now, in seconds. The map is read at its four nearest points and mixed after the comparison, so edges stay clean where strokes cross.
  const FS = `precision highp float; varying vec2 v; uniform sampler2D a, b, o; uniform float r, f, w, s, g; uniform vec2 z;
    vec2 at(vec2 p) { vec4 m = texture2D(o, (p + .5) / z); float t = m.r * 65280. + m.g * 255.; if (t < 32.) return vec2(1., 0.);
      float age = r - (t - 64.) / 65471. * w, k = smoothstep(0., s, age); return vec2(k, k * exp(-max(age, 0.) * 9.)); }
    void main() { vec2 p = v * z - .5, i = floor(p), q = p - i;
      vec2 k = mix(mix(at(i), at(i + vec2(1., 0.)), q.x), mix(at(i + vec2(0., 1.)), at(i + vec2(1., 1.)), q.x), q.y);
      vec4 c = mix(texture2D(b, v), texture2D(a, v), f * k.x); gl_FragColor = vec4(c.rgb * (1. + g * k.y), 1.); }`;

  const on = new Set(); let raf = 0;
  function draw(now) {
    raf = on.size ? requestAnimationFrame(draw) : 0;
    on.forEach(x => {
      if (!x.held) x.time += Math.min(.05, (now - (x.last || now)) / 1000); x.last = now;
      const c = x.card, loop = REST + OUT + GAP + c.write + .5, s = (x.time < 0 ? 0 : x.time % loop) - REST, live = s > 0 && s < loop - REST, show = live ? "1" : "0";
      if (x.cv.style.opacity !== show) x.cv.style.opacity = show;
      if (!live) return;
      const gl = x.gl, w = s - OUT - GAP;
      gl.uniform1f(x.u.f, w < 0 ? 1 - ease(s / OUT) : 1); gl.uniform1f(x.u.r, w < 0 ? 99 : w); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    });
  }
  const io = new IntersectionObserver(es => es.forEach(e => {
    const x = e.target.card; if (e.isIntersecting) { x.last = 0; on.add(x); if (!raf) raf = requestAnimationFrame(draw); } else on.delete(x);
  }), { rootMargin: "60px" });

  async function start(img, n, i) {
    const dir = img.getAttribute("src").replace(/[^/]+$/, ""), pics = await Promise.all([img.currentSrc || img.src, `${dir}${n}-plate.webp?v=3`, `${dir}${n}-order.png?v=3`].map(load));
    const cv = document.createElement("canvas"), gl = cv.getContext("webgl", { premultipliedAlpha: false, antialias: false }); if (!gl) return;
    cv.width = Math.min(pics[0].naturalWidth, 1200); cv.height = Math.round(cv.width * pics[0].naturalHeight / pics[0].naturalWidth); cv.setAttribute("aria-hidden", "true");
    const sh = (t, src) => { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); return s; }, pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr); gl.viewport(0, 0, cv.width, cv.height);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    pics.forEach((im, k) => {
      gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(e => gl.texParameteri(gl.TEXTURE_2D, e, gl.CLAMP_TO_EDGE)); [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(e => gl.texParameteri(gl.TEXTURE_2D, e, k === 2 ? gl.NEAREST : gl.LINEAR));
      gl.uniform1i(gl.getUniformLocation(pr, "abo"[k]), k);
    });
    const card = CARDS[n], at1 = (k, v) => gl.uniform1f(gl.getUniformLocation(pr, k), v);
    at1("w", card.write); at1("s", card.soft); at1("g", card.fresh); gl.uniform2f(gl.getUniformLocation(pr, "z"), pics[2].naturalWidth, pics[2].naturalHeight);
    const cell = img.parentElement; cell.classList.add("is-written"); cell.append(cv);
    const x = cell.card = { card, cv, gl, u: { r: gl.getUniformLocation(pr, "r"), f: gl.getUniformLocation(pr, "f") }, time: REST - FIRST - i * .9 };
    cell.addEventListener("click", () => { x.held = !x.held; }); io.observe(cell);
  }
  const near = new IntersectionObserver((es, o) => es.forEach(e => { if (!e.isIntersecting) return; o.unobserve(e.target); start(e.target, e.target.dataset.card, +e.target.dataset.i).catch(() => {}); }), { rootMargin: "500px" });
  Object.keys(CARDS).forEach((n, i) => { const img = document.querySelector(`.stack[aria-label="Story cards"] img[src*="/${n}-"]`); if (img) { img.dataset.card = n; img.dataset.i = i; near.observe(img); } });
})();
