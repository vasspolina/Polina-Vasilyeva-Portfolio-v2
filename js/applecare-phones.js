/* AppleCare One: scales each prototype to its phone; the options under it pick a flow. Nothing plays by itself:
   a finger on the screen shows the next tap. */
(() => {
  document.querySelectorAll(".acp-item").forEach(item => {
    const box = item.querySelector(".acp-phone"), f = box.querySelector("iframe"), opts = item.querySelectorAll("[data-opt]");
    const fit = () => { f.style.transform = `scale(${box.clientWidth / f.width})`; };
    new ResizeObserver(fit).observe(box); fit();
    const tell = () => f.contentWindow.postMessage({ opt: item.querySelector('[aria-pressed="true"]').dataset.opt }, location.origin);
    opts.forEach(b => b.addEventListener("click", () => {
      opts.forEach(x => x.setAttribute("aria-pressed", x === b)); tell();
    }));
    const ready = () => { const t = f.contentWindow && f.contentWindow.__tour; if (t && t.guide) { t.guide(true); tell(); } };
    f.addEventListener("load", ready); ready();
  });
})();
