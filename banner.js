function safeAdUrl(value) {
  if (typeof value !== 'string' || !value.trim()) return null;
  try {
    const url = new URL(value, window.location.origin);
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return null;
    return url.href;
  } catch {
    return null;
  }
}

async function loadAds() {
  for (const el of document.querySelectorAll('[data-ad-slot]')) {
    const placement = el.dataset.adSlot || '';
    const category = el.dataset.adCategory || 'all';
    const mall = el.dataset.adMall || '';

    try {
      const params = new URLSearchParams({ placement, category, mall });
      const res = await fetch(`/api/ads?${params.toString()}`);
      if (!res.ok) continue;

      const ad = await res.json();
      if (!ad || typeof ad !== 'object') continue;

      const linkUrl = safeAdUrl(ad.link_url);
      const imageUrl = safeAdUrl(ad.image_url);
      if (!linkUrl || !imageUrl) continue;

      // Build the creative with DOM APIs. Never interpolate advertiser-controlled
      // title, CTA, image URL or destination into innerHTML.
      const anchor = document.createElement('a');
      anchor.href = linkUrl;
      anchor.target = '_blank';
      anchor.rel = 'sponsored noopener noreferrer';
      anchor.className = `ubernie-ad ubernie-ad-${placement.replace(/[^a-zA-Z0-9_-]/g, '')}`;

      const label = document.createElement('span');
      label.className = 'ad-label';
      label.textContent = `ADVERTISEMENT${ad.is_house ? ' • YOUR AD HERE' : ''}`;

      const image = document.createElement('img');
      image.src = imageUrl;
      image.alt = typeof ad.title === 'string' ? ad.title : 'Sponsored advertisement';
      image.loading = 'lazy';
      image.referrerPolicy = 'no-referrer';

      const cta = document.createElement('span');
      cta.className = 'ad-cta';
      cta.textContent = typeof ad.cta === 'string' ? ad.cta : 'Learn more';

      anchor.append(label, image, cta);
      el.replaceChildren(anchor);

      const adId = Number(ad.id);
      if (Number.isSafeInteger(adId) && adId > 0) {
        anchor.addEventListener('click', () => {
          fetch(`/api/ads/click/${adId}`, { method: 'POST', keepalive: true }).catch(() => {});
        });
        fetch(`/api/ads/impression/${adId}`, {
          method: 'POST',
          keepalive: true
        }).catch(() => {});
      }
    } catch {
      // An unavailable ad must not break the directory page.
    }
  }
}

document.addEventListener('DOMContentLoaded', loadAds);
