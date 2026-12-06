// Harita: görünürken her 9 saniyede yeniden oynar
(function () {
  const map = document.querySelector('.kg-reach__map');
  if (!map || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let timer = null;
  const play = () => { map.classList.remove('is-play', 'is-fade'); void map.offsetWidth; map.classList.add('is-play'); };
  const loop = () => { map.classList.add('is-fade'); setTimeout(play, 600); };
  new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { if (!timer) { play(); timer = setInterval(loop, 9000); } }
    else { clearInterval(timer); timer = null; }
  }), { threshold: 0.35 }).observe(map);
})();

// Yürüyen Mona: bölüm ekrandayken yürür
(function () {
  const sec = document.querySelector('.kg-reach');
  if (!sec || !('IntersectionObserver' in window)) return;
  new IntersectionObserver(es => es.forEach(e => sec.classList.toggle('is-on', e.isIntersecting)), { threshold: 0.2 }).observe(sec);
})();
