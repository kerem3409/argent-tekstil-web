// Argent Kurumsal Giyim – Hazır Koleksiyon: kategori filtresi ve ürün penceresi
(() => {
  const dataEl = document.getElementById('kc-data');
  if (!dataEl) return;
  const data = JSON.parse(dataEl.textContent);
  const cards = [...document.querySelectorAll('.kc-card')];

  document.querySelectorAll('.kc-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.kc-tab').forEach((t) => t.classList.toggle('is-active', t === tab));
      const cat = tab.dataset.cat;
      cards.forEach((c) => { c.hidden = cat !== 'all' && c.dataset.cat !== cat; });
    });
  });

  const dlg = document.getElementById('kc-dialog');
  const $ = (id) => document.getElementById(id);
  let current = null;
  const setVariant = (i) => {
    const v = current.v[i];
    $('kc-d-img').src = v.img;
    $('kc-d-img').alt = `${current.ad} – ${v.ad}`;
    $('kc-d-vname').textContent = v.ad;
    $('kc-d-variants').querySelectorAll('button').forEach((b, j) => b.classList.toggle('is-active', j === i));
    const link = `${location.origin}${location.pathname}#urun=${current.id}&renk=${i + 1}`;
    const msg = `Merhaba, Argent Kurumsal Giyim hazır koleksiyonundaki "${current.ad} (${v.ad})" için teklif almak istiyorum.\n${link}`;
    $('kc-d-wa').href = `https://wa.me/905425135777?text=${encodeURIComponent(msg)}`;
  };
  const open = (id, vi = 0) => {
    current = data[id];
    if (!current) return;
    current.id = id;
    $('kc-d-cat').textContent = current.cat;
    $('kc-d-name').textContent = current.ad;
    $('kc-d-desc').textContent = current.aciklama;
    $('kc-d-fabric').textContent = current.kumas ? `Kumaş: ${current.kumas}` : '';
    $('kc-d-fabric').hidden = !current.kumas;
    $('kc-d-variants').innerHTML = current.v.map((v) =>
      `<button type="button" aria-label="${v.ad}"><img src="${v.img}" alt="" width="60" height="72"><span style="--c:${v.renk}"></span></button>`).join('');
    $('kc-d-variants').querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => setVariant(i)));
    setVariant(Math.min(Math.max(vi, 0), current.v.length - 1));
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
  };
  cards.forEach((c) => c.querySelector('button').addEventListener('click', () => open(c.dataset.id)));
  // Paylaşılan ürün linki: #urun=<id>&renk=<n>
  const fromHash = () => {
    const h = new URLSearchParams(location.hash.slice(1));
    if (h.get('urun')) open(h.get('urun'), (parseInt(h.get('renk'), 10) || 1) - 1);
  };
  fromHash();
  window.addEventListener('hashchange', fromHash);
  dlg.querySelector('.kc-dialog__close').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
})();
