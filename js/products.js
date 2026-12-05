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
    ? { box: 'Available from ready stock', color: 'Colour', series: '1 pack', sale: 'Sold', bySeries: n => `by pack (min. ${n})`, byPieces: n => `by size (min. ${n} pcs)`, pcs: 'pcs', price: p => `TRY ${p} / piece + VAT`, ask: 'Ask on WhatsApp', low: 'low stock',
        msg: (p, c) => `Hello, I would like to order ${p} (${c}) from your stock.` }
    : { box: 'Bu üründen hazır stok var', color: 'Renk', series: '1 seri', sale: 'Satış', bySeries: n => `seri (en az ${n} seri)`, byPieces: n => `beden bazında (en az ${n} adet)`, pcs: 'adet', price: p => `₺${p} / adet + KDV`, ask: 'WhatsApp’tan İste', low: 'az kaldı',
        msg: (p, c) => `Merhaba, stoktaki ${p} (${c}) ürününden almak istiyorum.` };
  const fmt = v => Number(v).toLocaleString(en ? 'en-US' : 'tr-TR', { maximumFractionDigits: 2 });

  function stockBox(items) {
    const box = document.createElement('div');
    box.className = 'product-stock-box';
    box.innerHTML = `<strong>${esc(ts.box)}</strong>`;
    items.forEach(it => {
      const wrap = document.createElement('div');
      wrap.className = 'product-stock-item';
      const series = it.sizes.map(z => `${z}${it.series[z]}`).join(' ');
      const sale = [it.sellSeries ? ts.bySeries(it.minSeries) : '', it.sellPieces ? ts.byPieces(it.minPieces) : ''].filter(Boolean).join(' · ');
      wrap.innerHTML =
        (items.length > 1 ? `<p class="product-stock-item__name">${esc(it.name)}</p>` : '') +
        `<div class="product-stock-colors" role="radiogroup" aria-label="${esc(ts.color)}">` +
        it.colors.map((c, i) => `<button type="button" role="radio" aria-checked="${i === 0}" class="${i === 0 ? 'is-active' : ''}" data-c="${esc(c.name)}" title="${esc(c.name)}"><span style="background:${esc(c.hex)}"></span></button>`).join('') +
        `</div><p class="product-stock-color">${esc(ts.color)}: <b data-cname>${esc(it.colors[0]?.name || '')}</b>${it.colors[0]?.status === 'az' ? ` <em>(${esc(ts.low)})</em>` : ''}</p>` +
        `<p>${esc(ts.series)}: ${esc(series)} = ${it.pieces} ${esc(ts.pcs)}</p>` +
        (sale ? `<p>${esc(ts.sale)}: ${esc(sale)}</p>` : '') +
        (it.price ? `<p class="product-stock-price">${esc(ts.price(fmt(it.price)))}</p>` : '') +
        `<a class="btn product-stock-ask" target="_blank" rel="noopener noreferrer" href="#">${esc(ts.ask)}</a>`;
      const ask = wrap.querySelector('.product-stock-ask');
      const nameEl = wrap.querySelector('[data-cname]');
      const colorP = wrap.querySelector('.product-stock-color');
      const update = c => {
        ask.href = 'https://wa.me/905425135777?text=' + encodeURIComponent(ts.msg(it.name, c.name));
        colorP.innerHTML = `${esc(ts.color)}: <b data-cname>${esc(c.name)}</b>${c.status === 'az' ? ` <em>(${esc(ts.low)})</em>` : ''}`;
      };
      wrap.querySelectorAll('[data-c]').forEach((btn, i) => btn.addEventListener('click', () => {
        wrap.querySelectorAll('[data-c]').forEach(x => { x.classList.remove('is-active'); x.setAttribute('aria-checked', 'false'); });
        btn.classList.add('is-active'); btn.setAttribute('aria-checked', 'true');
        update(it.colors[i]);
      }));
      if (it.colors[0]) update(it.colors[0]);
      box.appendChild(wrap);
    });
    return box;
  }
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
    if (items.length) clone.querySelector('.product-gallery-title')?.after(stockBox(items));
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
    const anyStock = cards.some(inStock) || !!document.querySelector('.stock-mini');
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

  document.querySelectorAll('.stock-mini[data-model]').forEach(a => {
    const card = cards.find(c => c.id === a.dataset.model);
    if (!card) return;
    a.addEventListener('click', e => { e.preventDefault(); open(card); });
  });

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
