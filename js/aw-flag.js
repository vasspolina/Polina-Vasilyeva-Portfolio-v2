/* Alexander Wang flagship guidelines: tap a photo for its color, retype and reweight the type line, copy a color. Videos run only in view.
   The storefront photo runs its lights while hovered or pressed: tubes, letters, windows and the pavement under them. */
(() => {
  const book = document.querySelector(".fl-book");
  if (!book) return;
  const $ = s => book.querySelector(s), $$ = s => [...book.querySelectorAll(s)];

  $$(".fl-ph").forEach(b => b.addEventListener("click", () => b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true")));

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

  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const io = new IntersectionObserver(es => es.forEach(e => { e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause(); }), { rootMargin: "100px" });
    $$("video").forEach(v => io.observe(v));
    $$(".is-live").forEach(live);
  }

  /* The photo stays the photo: the shader only dims and relights the tubes and letters, and re-colors light that is already blue. */
  function live(b) {
    const FRAG = `precision highp float;
      uniform sampler2D photo, map; uniform float t, on; varying vec2 p;
      // the store gradient as pure hues: blue, violet, magenta, pink, and back
      vec3 hue(float x) {
        x = fract(x) * 5.;
        vec3 a = vec3(0., .36, 1.), b = vec3(.32, .12, 1.), c = vec3(.74, .06, 1.), d = vec3(1., .08, .66), e = vec3(.62, .1, 1.);
        return x < 1. ? mix(a, b, x) : x < 2. ? mix(b, c, x - 1.) : x < 3. ? mix(c, d, x - 2.) : x < 4. ? mix(d, e, x - 3.) : mix(e, a, x - 4.);
      }
      // light rolling past: full, down to low, and full again, starting from full
      float roll(float w, float low) { return w < 0. ? 1. : mix(low, 1., .5 + .5 * cos(w * 6.2832)); }
      void main() {
        vec3 c = texture2D(photo, p).rgb, m = texture2D(map, p).rgb;
        vec2 q = p * vec2(1080., 1350.);
        // the wall, seen at an angle: v runs down it, u along it at true scale
        float top = mix(270., 608., p.x), foot = mix(888., 957., p.x);
        float v = (q.y - top) / (foot - top), u = p.x * 349. / mix(618., 349., p.x);
        float wall = smoothstep(-.008, .004, v) * (1. - smoothstep(.992, 1.004, v));
        float tubes = roll(t * .3 - v * .9 - u * .25, .16);
        float letter = floor(m.g * 255. / 20. + .5);
        float sign = roll(t * .3 - letter * .055, .5);
        vec3 lit = c * mix(1., mix(tubes, sign, m.r), wall);
        // a dim tube still catches the letters beside it
        lit += c * wall * (1. - m.r) * (1. - tubes) * .12 * sign;
        // the windows, and the same light lying on the pavement
        float sill = mix(1172., 1118., p.x), head = mix(893., 962., p.x);
        float d = q.y < sill ? (q.y - head) / (sill - head) : 1. - (q.y - sill) / 190. * .6;
        float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b));
        float blue = smoothstep(.04, .16, c.b - c.r) * smoothstep(-.02, .02, c.b - c.g) * step(1., v + .02);
        float w = max(0., t * .13 - (1. - d) * .3 - u * .12);
        lit = mix(lit, lo + (hi - lo) * hue(w), blue * smoothstep(0., .12, w));
        gl_FragColor = vec4(mix(c, lit, on), 1.);
      }`;
    let gl, cv, ready = false, over = false, seen = true, on = 0, t = 0, last = 0, raf = 0;
    const want = () => ready && (over || b.getAttribute("aria-pressed") === "true");

    function draw(now) {
      raf = 0;
      const dt = Math.min(.05, (now - last) / 1000); last = now;
      const go = want();
      on = Math.max(0, Math.min(1, on + (go ? dt / .5 : -dt / .45)));
      t += dt;
      if (!on && !go) { t = 0; b.classList.remove("is-run"); return; }
      gl.uniform1f(gl.getUniformLocation(gl.prog, "t"), t);
      gl.uniform1f(gl.getUniformLocation(gl.prog, "on"), on * on * (3 - 2 * on));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      b.classList.add("is-run");
      if (seen) raf = requestAnimationFrame(draw);
    }
    const run = () => { if (!raf && seen && (want() || on)) { last = performance.now(); raf = requestAnimationFrame(draw); } };

    const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
    async function setup() {
      cv = document.createElement("canvas"); cv.width = 1080; cv.height = 1350; cv.setAttribute("aria-hidden", "true");
      gl = cv.getContext("webgl", { alpha: false, antialias: false });
      if (!gl) return;
      const imgs = await Promise.all([load(b.dataset.src), load(b.dataset.map)]);
      const pr = gl.prog = gl.createProgram();
      [[gl.VERTEX_SHADER, "attribute vec2 a; varying vec2 p; void main() { p = vec2(a.x + 1., 1. - a.y) / 2.; gl_Position = vec4(a, 0., 1.); }"], [gl.FRAGMENT_SHADER, FRAG]].forEach(([k, src]) => {
        const s = gl.createShader(k); gl.shaderSource(s, src); gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
        gl.attachShader(pr, s);
      });
      gl.linkProgram(pr); gl.useProgram(pr);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const a = gl.getAttribLocation(pr, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
      ["photo", "map"].forEach((n, i) => {
        gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, imgs[i]);
        const f = i ? gl.NEAREST : gl.LINEAR;
        [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(x => gl.texParameteri(gl.TEXTURE_2D, ...x));
        gl.uniform1i(gl.getUniformLocation(pr, n), i);
      });
      cv.addEventListener("webglcontextlost", () => { ready = false; on = 0; b.classList.remove("is-run"); });
      b.append(cv); ready = true; run();
    }

    // loaded as the photo comes near, so the first hover answers at once
    let asked = false;
    new IntersectionObserver(es => {
      seen = es[es.length - 1].isIntersecting;
      if (seen && !asked) { asked = true; setup().catch(() => {}); }   // without it the photo still lights up in color
      run();
    }, { rootMargin: "300px" }).observe(b);
    b.addEventListener("pointerenter", e => { if (e.pointerType !== "touch") { over = true; run(); } });
    b.addEventListener("pointerleave", () => { over = false; run(); });
    b.addEventListener("click", run);
  }
})();
