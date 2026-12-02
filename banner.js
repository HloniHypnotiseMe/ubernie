async function loadAds(){
  for(const el of document.querySelectorAll('[data-ad-slot]')){
    const placement=el.dataset.adSlot, category=el.dataset.adCategory||'all', mall=el.dataset.adMall||'';
    try{
      const res=await fetch(`/api/ads?placement=${placement}&category=${category}&mall=${encodeURIComponent(mall)}`);
      const ad=await res.json();
      el.innerHTML=`<a href="${ad.link_url}" target="_blank" rel="sponsored" class="ubernie-ad ubernie-ad-${placement}"><span class="ad-label">ADVERTISEMENT ${ad.is_house?'• YOUR AD HERE':''}</span><img src="${ad.image_url}" alt="${ad.title}" loading="lazy"><span class="ad-cta">${ad.cta}</span></a>`;
      el.querySelector('a').addEventListener('click',()=>fetch(`/api/ads/click/${ad.id}`,{method:'POST'}));
      if(ad.id) fetch(`/api/ads/impression/${ad.id}`,{method:'POST'});
    }catch(e){}
  }
}
document.addEventListener('DOMContentLoaded',loadAds);
