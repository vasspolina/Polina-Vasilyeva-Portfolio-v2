/* The three story cards write themselves again: the pink goes out of the foam, the window fogs over, the paint is whole,
   and the title comes back in writing order. Each card has a plate without its title and a map of when each part returns
   (dropNN-plate.webp, dropNN-order.png, from _mockup/aw/story_cards.py); a small shader mixes the two by that map.
   The fogged window keeps a ghost of its writing, as glass does. Runs only on screen; a click pauses.
   Without JS or WebGL, or with reduced motion, the cards stay as they are. */
(() => {
  const CARDS = { drop12: 1, drop13: .72, drop14: 1 };   // how far each title goes before it is written again
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const LOOP = 11, REST = 3, OUT = 1.4, GAP = .5, WRITE = 3.7, SOFT = .035;
  const clamp = v => Math.min(1, Math.max(0, v)), ease = v => { v = clamp(v); return v * v * (3 - 2 * v); };
  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
  const VS = "attribute vec2 p; varying vec2 v; void main() { v = vec2(p.x * .5 + .5, .5 - p.y * .5); gl_Position = vec4(p, 0., 1.); }";
  const FS = `precision mediump float; varying vec2 v; uniform sampler2D a, b, o; uniform float r, f, d;
    void main() { vec4 A = texture2D(a, v), B = texture2D(b, v); float k = f * smoothstep(0., ${SOFT}, r - texture2D(o, v).r); gl_FragColor = mix(mix(A, B, d), A, k); }`;

  const on = new Set(); let raf = 0;
  function draw(now) {
    raf = on.size ? requestAnimationFrame(draw) : 0;
    on.forEach(x => {
      if (!x.held) x.time += Math.min(.05, (now - (x.last || now)) / 1000); x.last = now;
      const s = ((x.time - x.wait) % LOOP + LOOP) % LOOP - REST, live = s > 0 && s < OUT + GAP + WRITE + .3, show = live ? "1" : "0";
      if (x.cv.style.opacity !== show) x.cv.style.opacity = show;
      if (!live) return;
      const gl = x.gl, w = s - OUT - GAP;
      gl.uniform1f(x.u.f, w < 0 ? 1 - ease(s / OUT) : 1); gl.uniform1f(x.u.r, w < 0 ? 2 : w / WRITE * (1 + SOFT)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    });
  }
  const io = new IntersectionObserver(es => es.forEach(e => {
    const x = e.target.card; if (e.isIntersecting) { x.last = 0; on.add(x); if (!raf) raf = requestAnimationFrame(draw); } else on.delete(x);
  }), { rootMargin: "60px" });

  async function start(img, n, i) {
    const dir = img.getAttribute("src").replace(/[^/]+$/, ""), pics = await Promise.all([img.currentSrc || img.src, `${dir}${n}-plate.webp`, `${dir}${n}-order.png`].map(load));
    const cv = document.createElement("canvas"), gl = cv.getContext("webgl", { premultipliedAlpha: false, antialias: false }); if (!gl) return;
    cv.width = Math.min(pics[0].naturalWidth, 1200); cv.height = Math.round(cv.width * pics[0].naturalHeight / pics[0].naturalWidth); cv.setAttribute("aria-hidden", "true");
    const sh = (t, src) => { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); return s; }, pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr); gl.viewport(0, 0, cv.width, cv.height);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    pics.forEach((im, k) => {
      gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(e => gl.texParameteri(gl.TEXTURE_2D, e, gl.CLAMP_TO_EDGE)); [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(e => gl.texParameteri(gl.TEXTURE_2D, e, gl.LINEAR));
      gl.uniform1i(gl.getUniformLocation(pr, "abo"[k]), k);
    });
    gl.uniform1f(gl.getUniformLocation(pr, "d"), CARDS[n]);
    const cell = img.parentElement; cell.classList.add("is-written"); cell.append(cv);
    const x = cell.card = { cv, gl, u: { r: gl.getUniformLocation(pr, "r"), f: gl.getUniformLocation(pr, "f") }, wait: i * .9, time: 0 };
    cell.addEventListener("click", () => { x.held = !x.held; }); io.observe(cell);
  }
  const near = new IntersectionObserver((es, o) => es.forEach(e => { if (!e.isIntersecting) return; o.unobserve(e.target); start(e.target, e.target.dataset.card, +e.target.dataset.i).catch(() => {}); }), { rootMargin: "500px" });
  Object.keys(CARDS).forEach((n, i) => { const img = document.querySelector(`.stack[aria-label="Story cards"] img[src*="/${n}-"]`); if (img) { img.dataset.card = n; img.dataset.i = i; near.observe(img); } });
})();
