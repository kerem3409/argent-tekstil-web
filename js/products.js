// Ürünlerimiz: kompakt ızgara, kategori süzme ve ürün detay penceresi
(() => {
  const body = document.body;
  if (!body.classList.contains('products-compact')) return;
  const en = (document.documentElement.lang || '').startsWith('en');
  const t = en
    ? { all: 'All', view: 'View details', close: 'Close', gallery: 'Product photos' }
    : { all: 'Tümü', view: 'İncele', close: 'Kapat', gallery: 'Ürün görselleri' };
  const stockLabel = en ? 'In stock' : 'Stokta';
  const ts = en
    ? { box: 'Available from ready stock', colors: 'Colours', order: 'Order from stock' }
    : { box: 'Bu üründen hazır stok var', colors: 'Renkler', order: 'Stoktan sipariş ver' };
  let stockMap = {};
  try { stockMap = JSON.parse(document.querySelector('[data-stock-map]')?.textContent || '{}'); } catch (e) { stockMap = {}; }
  const inStock = card => (stockMap[card.id] || []).length > 0;
  const esc = v => String(v).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[ch]);

  const cards = [...document.querySelectorAll('.product-gallery-card')];
  const groups = [...document.querySelectorAll('.product-catalog-group')];
  const nav = document.querySelector('.product-category-nav');

  // ---- dialog
  const dlg = document.createElement('dialog');
  dlg.className = 'product-dialog';
  dlg.setAttribute('aria-label', t.gallery);
  dlg.innerHTML = `<button class="product-dialog__close" type="button" aria-label="${t.close}">×</button><div class="product-dialog__body"></div>`;
  document.body.appendChild(dlg);
  const dbody = dlg.querySelector('.product-dialog__body');
  dlg.querySelector('.product-dialog__close').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('close', () => {
    body.classList.remove('dialog-open');
    if (location.hash && cards.some(c => '#' + c.id === location.hash)) history.replaceState(null, '', location.pathname + location.search);
  });

  function open(card) {
    const clone = card.cloneNode(true);
    clone.removeAttribute('id');
    clone.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'));
    clone.classList.remove('reveal');
    clone.querySelectorAll('.product-card-more, .product-card-cat, .product-card-stock').forEach(el => el.remove());
    const items = stockMap[card.id] || [];
    if (items.length) {
      const box = document.createElement('div');
      box.className = 'product-stock-box';
      box.innerHTML = `<strong>${esc(ts.box)}</strong>` + items.map(it =>
        `<p>${items.length > 1 ? esc(it.name) + ' · ' : ''}${esc(ts.colors)}: ${esc(it.colors.join(', '))}</p><a href="#${esc(it.id)}" data-stock-go>${esc(ts.order)} →</a>`).join('');
      box.querySelectorAll('[data-stock-go]').forEach(a => a.addEventListener('click', e => {
        e.preventDefault();
        const id = a.getAttribute('href').slice(1);
        dlg.close();
        const target = document.getElementById(id);
        if (target) { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); history.replaceState(null, '', '#' + id); }
      }));
      clone.querySelector('.product-gallery-title')?.after(box);
    }
    dbody.replaceChildren(clone);
    const main = clone.querySelector('[data-main-image]');
    const thumbs = clone.querySelectorAll('[data-thumbnail]');
    thumbs.forEach(th => {
      th.querySelector('img')?.removeAttribute('loading');
      th.addEventListener('click', () => {
        if (!main) return;
        main.src = th.dataset.imageSrc;
        main.alt = th.dataset.imageAlt || '';
        thumbs.forEach(x => { x.classList.remove('is-active'); x.setAttribute('aria-pressed', 'false'); });
        th.classList.add('is-active');
        th.setAttribute('aria-pressed', 'true');
      });
    });
    body.classList.add('dialog-open');
    dlg.showModal();
    dlg.scrollTop = 0;
    history.replaceState(null, '', '#' + card.id);
  }

  // ---- compact cards
  const catName = id => { const a = nav && nav.querySelector(`a[href="#${id}"]`); return a ? a.textContent.trim() : ''; };
  cards.forEach(card => {
    const group = card.closest('.product-catalog-group');
    const cat = document.createElement('span');
    cat.className = 'product-card-cat';
    cat.textContent = group ? catName(group.id) : '';
    card.prepend(cat);
    if (inStock(card)) {
      const b = document.createElement('a');
      b.className = 'product-card-stock';
      b.href = '#hazir-stok';
      b.textContent = stockLabel;
      card.querySelector('.product-main-image-wrap')?.append(b);
    }
    const more = document.createElement('span');
    more.className = 'product-card-more';
    more.textContent = t.view + ' →';
    card.querySelector('.product-gallery-viewer')?.after(more);
    card.tabIndex = 0;
    card.setAttribute('role', 'button');
    card.setAttribute('aria-haspopup', 'dialog');
    card.addEventListener('click', e => {
      if (e.target.closest('a')) return;
      e.preventDefault();
      open(card);
    });
    card.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(card); }
    });
  });

  // ---- category filter
  if (nav) {
    const links = [...nav.querySelectorAll('a')];
    const all = document.createElement('a');
    all.href = '#';
    all.textContent = t.all;
    all.className = 'is-active';
    nav.prepend(all);
    const set = id => {
      const stock = id === 'hazir-stok';
      cards.forEach(c => { c.hidden = stock && !inStock(c); });
      groups.forEach(g => {
        if (stock) g.hidden = !g.classList.contains('catalog-personnel') ? !g.querySelector('.product-gallery-card:not([hidden])') : true;
        else g.hidden = !!id && g.id !== id;
      });
      [all, ...links].forEach(a => a.classList.toggle('is-active', id ? a.getAttribute('href') === '#' + id : a === all));
    };
    all.addEventListener('click', e => { e.preventDefault(); set(null); });
    const anyStock = cards.some(inStock) || !!document.querySelector('.stock-card');
    links.forEach(a => {
      const id = (a.getAttribute('href') || '').slice(1);
      if (id === 'hazir-stok' && !anyStock) { a.remove(); return; }
      if (id !== 'hazir-stok' && !groups.some(g => g.id === id)) return;
      a.addEventListener('click', e => {
        e.preventDefault();
        set(id);
        const top = nav.getBoundingClientRect().bottom + scrollY - 90;
        if (scrollY > top) scrollTo({ top, behavior: 'smooth' });
      });
    });
  }

  if (nav && location.hash === '#hazir-stok') nav.querySelector('a[href="#hazir-stok"]')?.click();

  // ---- open product from link (e.g. urunler.html#polo-yaka)
  const fromHash = () => {
    const id = location.hash.slice(1);
    if (!id) return;
    let card = cards.find(c => c.id === id);
    if (!card) { const a = document.getElementById(id); card = a && a.closest('.product-gallery-card'); }
    if (card) { card.scrollIntoView({ block: 'center' }); open(card); }
  };
  fromHash();
  addEventListener('hashchange', fromHash);
})();
