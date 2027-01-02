/* chess.irl: the large piece as a mesh gradient. The colors are the beige poster's and drift; the site opens on them spread over the board, they gather into the piece, stand and go out again.
   MESH(canvas, path) returns { place(x, y, k) } or null where WebGL 2 is missing: x, y is the middle of the piece in pixels, k pixels per unit of its drawing.
   ?spread=0..1 holds one moment, for checking. */
window.MESH = (cv, path, still) => {
  const gl = cv.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false }); if (!gl) return null;
  const LOOP = 16, MOVE = 4, STAND = 6, N = 320, BOX = 1000;      // seconds: one whole round, gathering (and going out again), standing; size of the distance map, which covers -BOX..BOX
  /* distance to the outline, so that the shape can grow evenly and melt */
  const field = () => {
    const c = document.createElement("canvas"); c.width = c.height = N; const x = c.getContext("2d", { willReadFrequently: true }); x.setTransform(N / 2 / BOX, 0, 0, N / 2 / BOX, N / 2, N / 2); x.fill(new Path2D(path));
    const a = x.getImageData(0, 0, N, N).data, edt = inside => {
      const g = new Float64Array(N * N).map((_, i) => (a[i * 4 + 3] > 127) === inside ? 0 : 1e9), f = new Float64Array(N), v = new Int32Array(N), z = new Float64Array(N + 1);
      const line = (o, s) => { for (let i = 0; i < N; i++) f[i] = g[o + i * s]; let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20;
        for (let q = 1; q < N; q++) { let p; do { p = (f[q] + q * q - f[v[k]] - v[k] * v[k]) / (2 * q - 2 * v[k]); } while (p <= z[k] && --k > -1); k++; v[k] = q; z[k] = p; z[k + 1] = 1e20; }
        k = 0; for (let q = 0; q < N; q++) { while (z[k + 1] < q) k++; g[o + q * s] = (q - v[k]) ** 2 + f[v[k]]; } };
      for (let i = 0; i < N; i++) line(i, N); for (let i = 0; i < N; i++) line(i * N, 1); return g;
    };
    const out = edt(true), inn = edt(false), u = 2 * BOX / N; const soften = (g, r) => { for (let pass = 0; pass < 3; pass++) for (const [o, s] of [[N, 1], [1, N]]) for (let i = 0; i < N; i++) { const l = Float64Array.from({ length: N }, (_, q) => g[i * o + q * s]), at = q => l[Math.min(N - 1, Math.max(0, q))]; let sum = 0; for (let q = -r; q <= r; q++) sum += at(q); for (let q = 0; q < N; q++) { g[i * o + q * s] = sum / (2 * r + 1); sum += at(q + r + 1) - at(q - r); } } return g; };
    const D = soften(Float64Array.from(out, (v, i) => (Math.sqrt(v) - Math.sqrt(inn[i])) * u), 2), A = soften(Float64Array.from({ length: N * N }, (_, i) => a[i * 4 + 3] / 255), 3); return Float32Array.from({ length: N * N * 2 }, (_, i) => i % 2 ? A[i >> 1] : D[i >> 1]);      // red: distance, green: the piece itself, blurred
  };
  const VS = `#version 300 es
in vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }`, FS = `#version 300 es
precision highp float; uniform sampler2D map; uniform vec2 size, mid; uniform float k, t, s; out vec4 o;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + 1.), f.x), f.y) * 2. - 1.; }
float dist(vec2 u) { vec2 c = clamp(u, -985., 985.); return texture(map, c / 2000. + .5).r + length(u - c); }
void main() {
  vec2 px = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y) * 2., u = (px - mid) / k, q = u / 620.;
  /* slow currents: none while the piece stands, strong when it is out */
  vec2 w = vec2(n(q * .9 + vec2(t * .05, 3.)), n(q * .9 + vec2(7., -t * .045))); w += .5 * vec2(n(q * 1.9 + w + 11.), n(q * 1.9 - w + 23. + t * .03));
  float d = dist(u + w * 330. * s), reach = s * (560. + 420. * n(q * .8 + vec2(-t * .03, t * .04) + 5.));
  float soft = mix(40., 620., s), a = 1. - smoothstep(-soft * .75, soft, d - reach); a *= mix(1., .8, s); float st = smoothstep(0., .22, s);
  a = mix(texture(map, clamp(u + w * 330. * s, -985., 985.) / 2000. + .5).g, a, st);
  /* the mesh: colored points that pull at each other, wider apart as it spreads */
  vec2 m = q / mix(1., 1.9, s) + w * mix(.1, .34, s); float g = mix(7., 4.6, s), T = t * .16; vec3 c = vec3(0); float S = 0., z;
  #define P(x, y, r, e, b, f) z = f * exp(-g * dot(m - vec2(x, y), m - vec2(x, y))); c += z * vec3(r, e, b); S += z;
  P(.10 * sin(T), .17 + .08 * cos(T * 1.3), 1., 1., 1., 1. + .2 * s)
  P(-.20 + .10 * cos(T * .9), .02 + .12 * sin(T), .71, .71, .64, 1.1 + .3 * s)
  P(.22 + .09 * sin(T * 1.1), .30 + .10 * cos(T * .8), .93, .92, .87, 1.1)
  P(.06 + .16 * sin(T * .7), -.34 + .08 * cos(T), .56, .56, .47, 1.1)
  P(-.34 + .08 * sin(T), .52 + .06 * cos(T), .47, .47, .38, 1.)
  P(.42 + .06 * cos(T), -.10 + .12 * sin(T * .8), .81, .81, .74, .9 * s)
  P(-.44, -.42 + .10 * sin(T), .98, .97, .95, .9 * s)
  c /= S + 1e-5;
  /* standing, it is the beige poster's piece: white inside, darker to the edge, and the light breathes */
  vec2 v = (u - vec2(0, 105)) / (1. + .07 * sin(t * .55)) + w * 46.; float l = length(v * vec2(1.08, 1.)); vec3 b = mix(vec3(1.), vec3(.93, .93, .90), smoothstep(40., 190., l)); b = mix(b, vec3(.71, .71, .64), smoothstep(150., 400., l)); b = mix(b, vec3(.62, .62, .54), smoothstep(380., 620., l));
  c = mix(b, c, smoothstep(.02, .6, s));
  a *= mix(1., smoothstep(0., 130., px.y), s);                                          // the menu stays readable
  c += (h(gl_FragCoord.xy * .013) - .5) / 128.; float z0 = (1. - smoothstep(-20., 120., d)) * .75 * (1. - st) * (1. - a); o = vec4(c * a + z0, a + z0);      // the poster's white haze behind the standing piece
}`;
  const sh = (t, src) => { const x = gl.createShader(t); gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(x)); return x; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null; gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const at = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG16F, N, N, 0, gl.RG, gl.FLOAT, field());
  for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const U = k => gl.getUniformLocation(pr, k), uS = U("size"), uM = U("mid"), uK = U("k"), uT = U("t"), uP = U("s"), hold = new URLSearchParams(location.search).get("spread");
  let X = 0, Y = 0, K = 1, t = 0, last = 0, raf = 0, on = false;
  const draw = () => {
    const p = t % LOOP, e = Math.min(1, Math.max(0, p < MOVE + STAND ? 1 - p / MOVE : (p - MOVE - STAND) / MOVE)), s = hold !== null ? +hold : still ? 0 : e * e * (3 - 2 * e);       // it starts fully out, gathers, stands, goes out
    gl.uniform2f(uS, cv.width, cv.height); gl.uniform2f(uM, X, Y); gl.uniform1f(uK, K); gl.uniform1f(uT, t); gl.uniform1f(uP, s); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  const tick = now => { t += Math.min(1.5, (now - last) / 1000);      // real time, also where few frames are drawn
    last = now; draw(); raf = requestAnimationFrame(tick); };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; cancelAnimationFrame(raf); if (on && !still) { last = performance.now(); raf = requestAnimationFrame(tick); } }).observe(cv);
  return { place(x, y, k) { const w = Math.ceil(cv.clientWidth / 2), h = Math.ceil(cv.clientHeight / 2); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; gl.viewport(0, 0, w, h); } X = x; Y = y; K = k; draw(); } };      // everything is soft, so one pixel for two by two is enough, and quick
};
