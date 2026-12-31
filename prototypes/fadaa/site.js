/* Shared: menu, search field, picture stepping, the host form. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const burger = $(".burger"), nav = $("#nav");
  burger.onclick = () => burger.setAttribute("aria-expanded", nav.classList.toggle("is-open"));
  nav.addEventListener("click", () => { nav.classList.remove("is-open"); burger.setAttribute("aria-expanded", false); });

  const find = $(".find"), field = $("input", find), fb = $(".find-b", find);
  fb.onclick = () => { fb.hidden = true; field.hidden = false; field.focus(); };
  field.onblur = () => { if (!field.value) { field.hidden = true; fb.hidden = false; } };
  field.onkeydown = e => { if (e.key === "Escape") { field.value = ""; field.blur(); } };

  // the five pictures of the space
  const SHOTS = [["space-1", "Empty room with wood flooring and tall windows"], ["space-2", "Empty gallery with brick walls and timber beams"], ["space-3", "Long gallery with a window over the water"], ["space-4", "Dark open venue with stage lights"], ["space-5", "White hall with columns and wood flooring"]];
  window.fadaaShot = (host, i, pre = "") => { i = (i + SHOTS.length) % SHOTS.length; const m = $(".shot img", host); m.src = `img/${SHOTS[i][0]}.webp`; m.alt = SHOTS[i][1]; $(".p-n", host).textContent = `${pre}${i + 1} of ${SHOTS.length}`; host.dataset.i = i; };
  const post = $(".post");
  if (post) {
    const go = d => fadaaShot(post, +(post.dataset.i || 0) + d, "Image ");
    fadaaShot(post, Math.max(0, (+new URLSearchParams(location.search).get("n") || 1) - 1), "Image ");
    $$("[data-d]", post).forEach(b => b.onclick = () => go(+b.dataset.d)); $(".shot", post).onclick = () => go(1);
    addEventListener("keydown", e => { if (e.key === "ArrowRight") go(1); if (e.key === "ArrowLeft") go(-1); });
  }

  const cal = $(".cal"); if (cal) cal.onclick = e => { const b = e.target.closest("button"); if (b) b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true"); };
  const drop = $(".drop"); if (drop) $("input", drop).onchange = e => {
    $$("img", drop).forEach(i => { URL.revokeObjectURL(i.src); i.remove(); });
    [...e.target.files].filter(f => f.type.startsWith("image/")).forEach(f => { const i = new Image(); i.src = URL.createObjectURL(f); i.alt = ""; drop.append(i); });
    $("span", drop).hidden = !!$("img", drop);
  };
})();
