// Ürünlerimiz: kompakt ızgara, kategori süzme ve ürün detay penceresi
(() => {
  const body = document.body;
  if (!body.classList.contains('products-compact')) return;
  const en = (document.documentElement.lang || '').startsWith('en');
  const t = en
    ? { all: 'All', view: 'View details', close: 'Close', gallery: 'Product photos' }
    : { all: 'Tümü', view: 'İncele', close: 'Kapat', gallery: 'Ürün görselleri' };
  const stockLabel = en ? 'In stock' : 'Stokta';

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
    if (group && group.querySelector('.stock-flag')) {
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
      groups.forEach(g => { g.hidden = !!id && g.id !== id; });
      [all, ...links].forEach(a => a.classList.toggle('is-active', id ? a.getAttribute('href') === '#' + id : a === all));
    };
    all.addEventListener('click', e => { e.preventDefault(); set(null); });
    links.forEach(a => {
      const id = (a.getAttribute('href') || '').slice(1);
      if (!groups.some(g => g.id === id)) return; // Hazır Stok: normal kaydırma
      a.addEventListener('click', e => {
        e.preventDefault();
        set(id);
        const top = nav.getBoundingClientRect().bottom + scrollY - 90;
        if (scrollY > top) scrollTo({ top, behavior: 'smooth' });
      });
    });
  }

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
