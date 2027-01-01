/* Spiritual Labour: every line says the size it is set at, and can be retyped. */
(() => {
  const open = document.querySelector(".sl-open"); if (!open) return;
  /* a label stands before its line (or the two lines of the title); the size is read off the line itself */
  const sizes = () => open.querySelectorAll(".sl-lab").forEach(l => {
    const line = l.nextElementSibling.querySelector(".sl-line");
    l.querySelector(".sl-px").textContent = Math.round(parseFloat(getComputedStyle(line).fontSize)) + "px";
  });
  sizes(); addEventListener("resize", sizes);
  /* typed or pasted, a line stays plain text, and wraps once it is longer than the page */
  document.querySelectorAll(".sl-line span").forEach(s => {
    s.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); s.blur(); } });
    s.addEventListener("input", () => s.classList.add("is-typed"));
    s.addEventListener("paste", e => { e.preventDefault(); document.execCommand("insertText", false, e.clipboardData.getData("text/plain").replace(/\s+/g, " ")); });
  });
})();
