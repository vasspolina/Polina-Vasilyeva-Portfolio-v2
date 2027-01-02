/* Alexander Wang bodywear packs: they fall into a heap on red when the section comes into view. The fall is baked
   (_mockup/aw/fall.mjs), the art is the same vector panels as the flats (aw_flats.py), drawn flat with no light. */
(() => {
  const root = document.querySelector(".fall"), cv = root && root.querySelector("canvas"); if (!cv) return;
  const gl = cv.getContext("webgl2", { antialias: true, alpha: false }); if (!gl) { root.classList.add("is-still"); return; }
  const base = root.dataset.src, ver = "?v=" + root.dataset.v, still = matchMedia("(prefers-reduced-motion: reduce)");
  let D, T, Q, count, vao, tex = {}, t0 = 0, raf = 0, seen = false, ready = false;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, `#version 300 es
in vec3 p; in vec2 u; uniform mat4 vp; uniform vec3 x; uniform vec4 q; out vec2 v;
void main(){ v=u; vec3 r=p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p); gl_Position=vp*vec4(r+x,1.); }`));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec2 v; uniform sampler2D s; out vec4 c; void main(){ c=vec4(texture(s,v,-.6).rgb,1.); }`));
  gl.linkProgram(pr); gl.useProgram(pr); const U = n => gl.getUniformLocation(pr, n), uv = U("vp"), ux = U("x"), uq = U("q");
  const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a); return a.map(v => v / l); };
  function camera(asp) {
    const eye = [0, 17, 46], at = [0, 9.6, 0], f = 1 / Math.tan(15.2 * Math.PI / 180), n = 5, r = 140;
    const z = unit(sub(eye, at)), x = unit(cross([0, 1, 0], z)), y = cross(z, x), a = (r + n) / (n - r), b = 2 * r * n / (n - r), e = [-dot(x, eye), -dot(y, eye), -dot(z, eye)];
    return new Float32Array([0, 1, 2].flatMap(i => [x[i] * f / asp, y[i] * f, z[i] * a, -z[i]]).concat([e[0] * f / asp, e[1] * f, e[2] * a + b, -e[2]]));
  }
  function size() {
    const k = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * k), h = Math.round(cv.clientHeight * k);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); gl.uniformMatrix4fv(uv, false, camera(w / h));
  }
  function draw(sec) {
    const last = T.length / (D.n * 7) - 1, f = Math.min(sec * D.fps, last), a = Math.floor(f), b = Math.min(a + 1, last), k = f - a;
    gl.clearColor(.8784, .1529, .1137, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    for (let i = 0; i < D.n; i++) {
      const A = (a * D.n + i) * 7, B = (b * D.n + i) * 7, v = []; let d = 0; for (let j = 3; j < 7; j++) d += T[A + j] * T[B + j];
      for (let j = 0; j < 7; j++) v.push(T[A + j] * (1 - k) + T[B + j] * k * (j > 2 && d < 0 ? -1 : 1));
      gl.uniform3f(ux, v[0] / 200, v[1] / 200, v[2] / 200); const l = Math.hypot(v[3], v[4], v[5], v[6]); gl.uniform4f(uq, v[3] / l, v[4] / l, v[5] / l, v[6] / l);
      for (const [n, o, c] of Q[D.kinds[i]]) { gl.bindTexture(gl.TEXTURE_2D, tex[n]); gl.drawArrays(gl.TRIANGLES, o, c); }
    }
    return f < last;
  }
  const end = () => T.length / (D.n * 7) / D.fps;
  const tick = t => { if (!t0) t0 = t; raf = draw((t - t0) / 1000) ? requestAnimationFrame(tick) : 0; };
  const go = () => { if (!ready || !seen || raf || t0) return; if (still.matches) { t0 = 1; draw(end()); } else raf = requestAnimationFrame(tick); };
  async function load() {
    const [a, b] = await Promise.all(["packs.json", "fall.json"].map(f => fetch(base + f + ver).then(r => r.json())));
    D = b; T = new Int16Array(Uint8Array.from(atob(b.data), c => c.charCodeAt(0)).buffer);
    const ani = gl.getExtension("EXT_texture_filter_anisotropic"), edge = innerWidth < 800 ? 512 : 1024;
    await Promise.all(Object.entries(a.panels).map(([n, [w, h, s]]) => new Promise(done => {
      const im = new Image(), k = edge / Math.max(w, h), W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k));
      im.onload = () => {
        const c = document.createElement("canvas"); c.width = W; c.height = H; c.getContext("2d").drawImage(im, 0, 0, W, H);
        tex[n] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex[n]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        if (ani) gl.texParameterf(gl.TEXTURE_2D, ani.TEXTURE_MAX_ANISOTROPY_EXT, 8); URL.revokeObjectURL(im.src); done();
      };
      im.onerror = done; im.src = URL.createObjectURL(new Blob([`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${W}" height="${H}">${s}</svg>`], { type: "image/svg+xml" }));
    })));
    const V = []; Q = {}; count = 0;   // a face is a panel and its corners: three for a triangle, four for a sheet
    for (const [k, faces] of Object.entries(a.packs)) Q[k] = faces.map(([n, P]) => { const o = count, t = [[0, 0], [1, 0], [1, 1], [0, 1]]; for (const i of P.length === 3 ? [0, 1, 2] : [0, 1, 2, 0, 2, 3]) { V.push(...P[i], ...t[i]); count++; } return [n, o, count - o]; });
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.STATIC_DRAW);
    for (const [n, c, o] of [["p", 3, 0], ["u", 2, 12]]) { const l = gl.getAttribLocation(pr, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, c, gl.FLOAT, false, 20, o); }
    gl.enable(gl.DEPTH_TEST); size(); gl.clearColor(.8784, .1529, .1137, 1); gl.clear(gl.COLOR_BUFFER_BIT); ready = true; go();
    new ResizeObserver(() => { size(); if (t0 && !raf) draw(end()); }).observe(cv);
  }
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); load(); } }, { rootMargin: "1200px" }).observe(root);
  new IntersectionObserver((e, o) => { if (e.some(x => x.intersectionRatio > .3)) { o.disconnect(); seen = true; go(); } }, { threshold: [0, .3, .5] }).observe(root);
  window.awFall = s => { cancelAnimationFrame(raf); raf = 0; t0 = 1; draw(s); };   // any moment of the fall, for checking
})();
