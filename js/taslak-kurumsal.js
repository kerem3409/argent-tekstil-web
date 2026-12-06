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
