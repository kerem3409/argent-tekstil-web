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
  const showTop = () => { if (dlg.scrollTop > 40) dlg.scrollTo({ top: 0, behavior: 'smooth' }); };
  const setVariant = (i) => {
    const v = current.v[i];
    current.vi = i;
    document.querySelectorAll('#kc-d-details img').forEach((im, k) => { if (v.d && v.d[k]) im.src = v.d[k]; });
    $('kc-d-img').src = v.img;
    $('kc-d-img').alt = `${current.ad} – ${v.ad}`;
    $('kc-d-vname').textContent = v.ad;
    $('kc-d-variants').querySelectorAll('button').forEach((b, j) => b.classList.toggle('is-active', j === i));
    document.querySelectorAll('#kc-d-details button').forEach((x) => x.classList.remove('is-active'));
    const link = `${location.origin}${location.pathname}#urun=${current.id}&renk=${i + 1}`;
    const msg = `${dlg.dataset.msg.replace('{p}', current.ad).replace('{v}', v.ad)}\n${link}`;
    $('kc-d-wa').href = `https://wa.me/905425135777?text=${encodeURIComponent(msg)}`;
  };
  const open = (id, vi = 0) => {
    current = data[id];
    if (!current) return;
    current.id = id;
    $('kc-d-cat').textContent = current.cat;
    $('kc-d-name').textContent = current.ad;
    $('kc-d-desc').textContent = current.aciklama;
    $('kc-d-fabric').textContent = current.kumas ? `${dlg.dataset.fabric}: ${current.kumas}` : '';
    $('kc-d-fabric').hidden = !current.kumas;
    $('kc-d-size').textContent = current.beden ? `${dlg.dataset.size}: ${current.beden}` : '';
    $('kc-d-size').hidden = !current.beden;
    $('kc-d-variants').innerHTML = current.v.map((v) =>
      `<button type="button" aria-label="${v.ad}"><img src="${v.img}" alt="" width="60" height="72"><span style="--c:${v.renk}"></span></button>`).join('');
    $('kc-d-variants').querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => { setVariant(i); showTop(); }));
    const det = $('kc-d-details');
    det.hidden = !(current.d && current.d.length);
    det.querySelector('.kc-details__row').innerHTML = (current.d || []).map((x) =>
      `<button type="button"><img src="${x.img}" alt="" width="96" height="96"><span>${x.ad}</span></button>`).join('');
    det.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => {
      $('kc-d-img').src = (current.v[current.vi].d || [])[i] || current.d[i].img; $('kc-d-img').alt = `${current.ad} – ${current.d[i].ad}`;
      showTop();
      det.querySelectorAll('button').forEach((x, j) => x.classList.toggle('is-active', j === i));
    }));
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
