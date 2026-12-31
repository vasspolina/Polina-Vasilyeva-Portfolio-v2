/* Fadaa guidelines: a colour puts the wordmark on its ground. */
(() => {
  const st = document.querySelector(".fd-stage"), bs = [...document.querySelectorAll(".fd-sw button")];
  bs.forEach(b => b.addEventListener("click", () => {
    st.style.setProperty("--g", b.dataset.g); st.style.setProperty("--i", b.dataset.i);
    bs.forEach(x => x.setAttribute("aria-pressed", x === b));
  }));
})();
