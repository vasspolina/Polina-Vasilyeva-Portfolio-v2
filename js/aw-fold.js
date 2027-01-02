/* Alexander Wang bodywear: five boxes stand in a row. One after another turns to the front, opens out into its flat sheet and
   folds shut again, and the row makes room for it. The art is the same vector panels as the flats (aw_flats.py, folds.json). */
(() => {
  const root = document.querySelector(".awp-fold"), cv = root && root.querySelector("canvas"); if (!cv) return;
  const gl = cv.getContext("webgl2", { antialias: true }); if (!gl) { root.hidden = true; return; }
  const src = root.dataset.src + "folds.json?v=" + root.dataset.v, still = matchMedia("(prefers-reduced-motion: reduce)");
  const MOVE = 1.9, EACH = 4.4, GAP = 1.5, YAW = .5, PITCH = .24;   // seconds, inches, radians
  let D, packs, buf, tex = {}, raf = 0, last = 0, now = 0, on = false, k = 1, mid = 0;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }, pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, `#version 300 es
in vec3 p; in vec2 u; uniform vec4 m; out vec2 v; void main(){ v=u; gl_Position=vec4(p.x*m.x,p.y*m.y+m.z,-p.z*.02,1.); }`));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec2 v; uniform sampler2D s; out vec4 c;
void main(){ if(gl_FrontFacing){ vec2 e=min(v,1.-v)/fwidth(v); c=min(e.x,e.y)<1.5?vec4(.004,.314,.706,1.):vec4(1.); } else c=vec4(texture(s,v,-.6).rgb,1.); }`));   // the inside is plain board
  gl.linkProgram(pr); gl.useProgram(pr); const um = gl.getUniformLocation(pr, "m");
  const ease = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x < .5 ? 4 * x * x * x : 1 - (2 - 2 * x) ** 3 / 2; };

  // one box, o from 0 (shut) to 1 (flat): its faces as four corners each, feet at y 0
  function box(p, o) {
    const [w, h] = D.panels[p[0]].map(v => v / 100), d = D.panels[p[1]][0] / 100, a = w / 2;
    const turn = 1 - ease(0, .5, o), f = (1 - ease(.35, 1, o)) * Math.PI / 2, g = (1 - ease(.2, .8, o)) * Math.PI / 2;
    const cy = Math.cos(YAW * turn), sy = Math.sin(YAW * turn), cp = Math.cos(PITCH * turn), sp = Math.sin(PITCH * turn), c = Math.cos(f), s = Math.sin(f), C = Math.cos(g), S = Math.sin(g);
    const P = (x, y, z) => { z += d / 2; const X = x * cy + z * sy, Z = z * cy - x * sy; return [X, y * cp - Z * sp, Z * cp + y * sp]; };
    const strip = (x0, z0, x1, z1) => [P(x0, h, z0), P(x1, h, z1), P(x1, 0, z1), P(x0, 0, z0)], r = [a + d * c, -d * s];
    const F = [strip(-a, 0, a, 0), strip(-a - d * c, -d * s, -a, 0), strip(a, 0, ...r),
      [P(-a, h + d * C, -d * S), P(a, h + d * C, -d * S), P(a, h, 0), P(-a, h, 0)], [P(-a, 0, 0), P(a, 0, 0), P(a, -d * C, -d * S), P(-a, -d * C, -d * S)]];
    if (p[5]) F.push(strip(...r, r[0] + w * Math.cos(2 * f), r[1] - w * Math.sin(2 * f)));
    return F;
  }
  function row(t) {
    const n = packs.length, all = n * EACH, B = packs.map((p, i) => { const l = ((t - i * EACH) % all + all) % all; return box(p, Math.min(l / MOVE, 1) * (l < EACH ? 1 : 0) + (l >= EACH ? Math.max(0, 1 - (l - EACH) / MOVE) : 0)); });
    const E = B.map(F => { const X = F.flat().map(q => q[0]); return [Math.min(...X), Math.max(...X)]; }), W = E.reduce((s, e) => s + e[1] - e[0] + GAP, -GAP);
    let x = -W / 2; B.forEach((F, i) => { for (const q of F.flat()) q[0] += x - E[i][0]; x += E[i][1] - E[i][0] + GAP; });
    return [B, W];
  }
  function draw() {
    const [B] = row(now), V = [], L = [], T = [[0, 0], [1, 0], [1, 1], [0, 1]];
    B.forEach((F, i) => F.forEach((q, j) => { L.push(packs[i][j]); for (const c of [0, 1, 2, 0, 2, 3]) V.push(...q[c], ...T[c]); }));
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.DYNAMIC_DRAW); gl.clearColor(1, 1, 1, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform4f(um, 2 * k / cv.width, 2 * k / cv.height, -2 * k * mid / cv.height, 0);
    L.forEach((n, i) => { gl.bindTexture(gl.TEXTURE_2D, tex[n]); gl.drawArrays(gl.TRIANGLES, i * 6, 6); });
  }
  function size() {
    const r = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * r), h = Math.round(cv.clientHeight * r); if (!w) return;
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); packs = D.packs.slice(0, root.clientWidth < 700 ? 2 : 5);
    let W = 0, a = 0, b = 0; for (let t = 0; t < packs.length * EACH; t += .1) { const [B, x] = row(t); W = Math.max(W, x); for (const q of B.flat(2)) { a = Math.min(a, q[1]); b = Math.max(b, q[1]); } }
    k = Math.min(w / W, h / (b - a)) * .985; mid = (a + b) / 2; draw();
  }
  const tick = t => { now += Math.min(.05, (t - (last || t)) / 1000); last = t; draw(); raf = on ? requestAnimationFrame(tick) : 0; };
  const go = () => { if (D && on && !raf && !still.matches) { last = 0; raf = requestAnimationFrame(tick); } };
  async function load() {
    const d = await fetch(src).then(r => r.json()), ani = gl.getExtension("EXT_texture_filter_anisotropic"), edge = innerWidth < 800 ? 512 : 1024;
    await Promise.all(Object.entries(d.panels).map(([n, [w, h, s]]) => new Promise(done => {
      const im = new Image(), z = edge / Math.max(w, h), W = Math.round(w * z), H = Math.round(h * z);
      im.onload = () => {
        const c = document.createElement("canvas"); c.width = W; c.height = H; c.getContext("2d").drawImage(im, 0, 0, W, H);
        gl.bindTexture(gl.TEXTURE_2D, tex[n] = gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D);
        for (const [a, b] of [["MIN_FILTER", "LINEAR_MIPMAP_LINEAR"], ["WRAP_S", "CLAMP_TO_EDGE"], ["WRAP_T", "CLAMP_TO_EDGE"]]) gl.texParameteri(gl.TEXTURE_2D, gl["TEXTURE_" + a], gl[b]);
        if (ani) gl.texParameterf(gl.TEXTURE_2D, ani.TEXTURE_MAX_ANISOTROPY_EXT, 8); URL.revokeObjectURL(im.src); done();
      };
      im.onerror = done; im.src = URL.createObjectURL(new Blob([`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${W}" height="${H}">${s}</svg>`], { type: "image/svg+xml" }));
    })));
    D = d; gl.bindBuffer(gl.ARRAY_BUFFER, buf = gl.createBuffer());
    for (const [n, c, o] of [["p", 3, 0], ["u", 2, 12]]) { const l = gl.getAttribLocation(pr, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, c, gl.FLOAT, false, 20, o); }
    gl.enable(gl.DEPTH_TEST); if (still.matches) now = MOVE; size(); new ResizeObserver(size).observe(cv); go();
  }
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); load(); } }, { rootMargin: "1000px" }).observe(root);
  new IntersectionObserver(e => { on = e[e.length - 1].isIntersecting; go(); }, { threshold: .15 }).observe(root);
  window.awFold = t => { on = false; cancelAnimationFrame(raf); raf = 0; now = t; draw(); };   // any moment, for checking
})();
