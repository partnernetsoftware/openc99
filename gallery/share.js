(() => {
  "use strict";
  const meta = {};
  for (const key of ["title", "description", "url"]) {
    meta[key] = document.querySelector(`meta[property="og:${key}"]`);
  }
  const gallery = {
    title: document.title,
    text: meta.description.content,
    url: meta.url.content,
  };
  const origin = new URL(gallery.url).origin;
  const phone = matchMedia("(pointer: coarse)");
  const copied = document.documentElement.lang.startsWith("zh") ? "链接已复制" : "Link copied";

  function shareData(card) {
    const link = card.querySelector(".card-link");
    return {
      title: link.textContent.trim() + " · openc99",
      text: card.querySelector(".desc").textContent.trim().replace(/\s+/g, " "),
      url: new URL(link.getAttribute("href"), origin).href,
    };
  }

  function updateHead() {
    const card = document.getElementById(location.hash.slice(1));
    const data = card?.matches("article.card") ? shareData(card) : gallery;
    document.title = meta.title.content = data.title;
    meta.description.content = data.text;
    meta.url.content = data.url;
  }

  for (const link of document.querySelectorAll(".card-share")) {
    const status = document.createElement("span");
    status.className = "share-status";
    status.setAttribute("role", "status");
    link.after(status);
    let timer;
    link.addEventListener("click", async (event) => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const nativeShare = phone.matches && typeof navigator.share === "function";
      if (!nativeShare && !navigator.clipboard?.writeText) return;
      const data = shareData(link.closest("article"));
      event.preventDefault();
      try {
        if (nativeShare) {
          await navigator.share(data);
          return;
        }
        await navigator.clipboard.writeText(data.url);
        clearTimeout(timer);
        status.textContent = copied;
        timer = setTimeout(() => { status.textContent = ""; }, 2000);
      } catch (error) {
        if (error.name !== "AbortError") location.assign(link.href);
      }
    });
  }

  updateHead();
  addEventListener("hashchange", updateHead);
})();
