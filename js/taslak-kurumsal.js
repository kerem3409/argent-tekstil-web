// Mona: görününce bir kez, dokununca tekrar zıplar
(function () {
  const monas = document.querySelectorAll('.kg-says img');
  if (!monas.length || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const hop = el => { el.classList.remove('is-hop'); void el.offsetWidth; el.classList.add('is-hop'); };
  monas.forEach(el => {
    el.addEventListener('animationend', () => el.classList.remove('is-hop'));
    el.addEventListener('click', () => hop(el));
    el.addEventListener('mouseenter', () => hop(el));
  });
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { io.unobserve(e.target); setTimeout(() => hop(e.target), 500); }
    }), { threshold: 0.6 });
    monas.forEach(el => io.observe(el));
  }
})();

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
