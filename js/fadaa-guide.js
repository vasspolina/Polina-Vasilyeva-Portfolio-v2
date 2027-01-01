/* Fadaa guidelines: a colour puts the wordmark on its ground. */
(() => {
  const st = document.querySelector(".fd-stage"), bs = [...document.querySelectorAll(".fd-sw button")];
  bs.forEach(b => b.addEventListener("click", () => {
    st.style.setProperty("--g", b.dataset.g); st.style.setProperty("--i", b.dataset.i);
    st.dataset.tone = b.dataset.g; st.dataset.ink = b.dataset.i; dispatchEvent(new Event("tone")); // the page takes the colour too
    bs.forEach(x => x.setAttribute("aria-pressed", x === b));
  }));
})();
