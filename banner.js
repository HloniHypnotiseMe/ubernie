"use strict";

(() => {
  function safeDestination(value) {
    if (typeof value !== "string") return null;

    try {
      if (value.startsWith("/") && !value.startsWith("//") &&
          !value.includes("\\")) {
        return value;
      }

      const url = new URL(value);
      if (url.protocol !== "https:" || url.username || url.password) return null;
      return url.href;
    } catch {
      return null;
    }
  }

  function renderAd(container, ad) {
    const destination = safeDestination(ad.link_url);
    const imageSource = safeDestination(ad.image_url);

    if (!destination || !imageSource ||
        typeof ad.title !== "string" ||
        typeof ad.cta !== "string") {
      return;
    }

    const link = document.createElement("a");
    link.href = destination;
    link.className = `ubernie-ad ubernie-ad-${container.dataset.adSlot}`;
    link.rel = "sponsored noopener noreferrer";

    const label = document.createElement("span");
    label.className = "ad-label";
    label.textContent = ad.is_house
      ? "ADVERTISEMENT • YOUR AD HERE"
      : "ADVERTISEMENT";

    const image = document.createElement("img");
    image.src = imageSource;
    image.alt = ad.title;
    image.loading = "lazy";
    image.referrerPolicy = "no-referrer";

    const cta = document.createElement("span");
    cta.className = "ad-cta";
    cta.textContent = ad.cta;

    link.append(label, image, cta);
    container.replaceChildren(link);

    if (!ad.is_house && Number.isSafeInteger(Number(ad.id)) &&
        Number(ad.id) > 0) {
      const id = encodeURIComponent(String(ad.id));
      fetch(`/api/ads/impression/${id}`, {
        method: "POST",
        keepalive: true
      }).catch(() => {});

      link.addEventListener("click", () => {
        fetch(`/api/ads/click/${id}`, {
          method: "POST",
          keepalive: true
        }).catch(() => {});
      }, { once: true });
    }
  }

  async function loadAds() {
    for (const container of document.querySelectorAll("[data-ad-slot]")) {
      const placement = container.dataset.adSlot;
      const category = container.dataset.adCategory || "all";
      const mall = container.dataset.adMall || "";

      const params = new URLSearchParams({ placement, category, mall });

      try {
        const response = await fetch(`/api/ads?${params.toString()}`);
        if (!response.ok) continue;

        const ad = await response.json();
        renderAd(container, ad);
      } catch {
        // Ad failure must not break the destination page.
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadAds, { once: true });
  } else {
    loadAds();
  }
})();
