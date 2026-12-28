/* Native navigation always proceeds; these elements are only transient feedback. */
(() => {
  "use strict";
  const reduced = matchMedia("(prefers-reduced-motion:reduce)");
  let timer;
  const reset = () => {
    clearTimeout(timer);
    document.querySelectorAll(".linkfx-bar,.linkfx-pulse").forEach(n => n.remove());
  };
  addEventListener("pageshow", reset);
  addEventListener("pagehide", reset);
  document.addEventListener("visibilitychange", reset);
  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey ||
        event.metaKey || event.shiftKey || event.altKey) return;
    const a = event.target.closest("a[href]");
    if (!a || a.hasAttribute("download")) return;
    const target = (a.getAttribute("target") || "").trim().toLowerCase();
    if (target && target !== "_self") return;
    const raw = a.getAttribute("href").trim();
    const url = new URL(raw, location.href);
    if (url.protocol !== "http:" && url.protocol !== "https:") return;
    if (url.origin === location.origin && url.pathname === location.pathname &&
        url.search === location.search && (url.hash || raw.startsWith("#"))) return;
    reset();
    const bar = document.createElement("i");
    bar.className = "linkfx-bar";
    bar.setAttribute("aria-hidden", "true");
    bar.addEventListener("animationend", () => bar.remove(), {once:true});
    document.body.append(bar);
    timer = setTimeout(reset, 1800);
    if (reduced.matches) return;
    const rect = a.getBoundingClientRect();
    const pulse = document.createElement("i");
    pulse.className = "linkfx-pulse";
    pulse.setAttribute("aria-hidden", "true");
    pulse.style.left = (event.clientX || rect.left + rect.width / 2) + "px";
    pulse.style.top = (event.clientY || rect.top + rect.height / 2) + "px";
    pulse.addEventListener("animationend", () => pulse.remove(), {once:true});
    document.body.append(pulse);
  }, {passive:true});
})();
