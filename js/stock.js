// Stoklu Ürünler: renk seçimi, seri / beden adedi, sipariş talebi listesi (WhatsApp / e-posta)
{
  const EN = document.documentElement.lang === 'en';
  const t = (tr, en) => (EN ? en : tr);
  const WA = '905425135777';
  const MAIL = 'argenttekstil@gmail.com';
  const KEY = 'argentStockList';
  const STATUS = { stokta: t('Stokta', 'In stock'), az: t('Az kaldı', 'Low stock'), tukendi: t('Tükendi', 'Sold out') };
  const money = v => EN
    ? 'TRY ' + v.toLocaleString('en-US', { maximumFractionDigits: 2 })
    : '₺' + v.toLocaleString('tr-TR', { maximumFractionDigits: 2 });
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  let list = [];
  try { list = JSON.parse(localStorage.getItem(KEY) || '[]'); if (!Array.isArray(list)) list = []; } catch (e) { list = []; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) { /* liste sadece bu sayfada kalır */ } };

  // ---------- Kartlar
  document.querySelectorAll('.stock-card').forEach(card => {
    let p;
    try { p = JSON.parse(card.dataset.product); } catch (e) { return; }
    let color = Math.max(0, p.colors.findIndex(c => c.status !== 'tukendi'));
    const img = card.querySelector('.stock-card__media img');
    const badge = card.querySelector('.stock-status');
    const colorName = card.querySelector('[data-color-name]');
    const swatches = card.querySelectorAll('.swatch');
    const seriesInput = card.querySelector('[data-series-qty]');
    const sizeInputs = card.querySelectorAll('[data-size]');
    const panels = card.querySelectorAll('[data-panel]');
    const sum = card.querySelector('[data-sum]');
    const add = card.querySelector('[data-add]');
    const ask = card.querySelector('[data-ask]');
    const mode = () => (card.querySelector('.stock-mode input:checked') || {}).value || 'series';

    const sizesQty = () => {
      if (mode() === 'series') {
        const n = Math.max(0, parseInt(seriesInput.value, 10) || 0);
        return Object.fromEntries(p.sizes.map(s => [s, (p.series[s] || 0) * n]));
      }
      return Object.fromEntries([...sizeInputs].map(i => [i.dataset.size, Math.max(0, parseInt(i.value, 10) || 0)]));
    };
    const total = q => Object.values(q).reduce((a, b) => a + b, 0);

    const refresh = () => {
      const c = p.colors[color];
      if (ask) {
        const msg = ask.dataset.msg.replace('{p}', p.name).replace('{c}', c.name);
        ask.href = `https://wa.me/${WA}?text=${encodeURIComponent(msg)}`;
      }
      if (!add) return;
      const out = c.status === 'tukendi';
      const q = sizesQty(); const pcs = total(q);
      const seriesOk = mode() !== 'series' || (parseInt(seriesInput.value, 10) || 0) >= p.min;
      if (out) sum.textContent = t('Bu renk şu an tükendi.', 'This colour is currently sold out.');
      else if (!pcs) sum.textContent = t('Adet girin.', 'Enter a quantity.');
      else if (!seriesOk) sum.textContent = t(`En az ${p.min} seri.`, `Minimum ${p.min} packs.`);
      else sum.textContent = `${pcs} ${t('adet', 'pcs')}` + (p.price ? ` · ${money(pcs * p.price)}` : '');
      add.disabled = out || !pcs || !seriesOk;
    };

    const pick = i => {
      color = i; const c = p.colors[i];
      img.src = c.image; img.alt = `${p.name} – ${c.name}`;
      badge.textContent = STATUS[c.status] || ''; badge.dataset.status = c.status;
      colorName.textContent = c.name;
      swatches.forEach((s, j) => { s.classList.toggle('is-active', j === i); s.setAttribute('aria-pressed', String(j === i)); });
      refresh();
    };
    swatches.forEach(s => s.addEventListener('click', () => pick(+s.dataset.color)));
    card.querySelectorAll('.stock-mode input').forEach(r => r.addEventListener('change', () => {
      panels.forEach(pn => { pn.hidden = pn.dataset.panel !== mode(); });
      refresh();
    }));
    if (add) card.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => {
      seriesInput.value = Math.max(p.min, (parseInt(seriesInput.value, 10) || 0) + (+b.dataset.step));
      refresh();
    }));
    card.querySelectorAll('input[type=number]').forEach(i => i.addEventListener('input', refresh));
    if (add) add.addEventListener('click', () => {
      const q = sizesQty(); const pcs = total(q); if (!pcs) return;
      const c = p.colors[color];
      const m = mode();
      const series = m === 'series' ? (parseInt(seriesInput.value, 10) || 0) : 0;
      const ex = list.find(x => x.id === p.id && x.color === c.name && x.mode === m);
      if (ex) {
        p.sizes.forEach(s => { ex.sizes[s] = (ex.sizes[s] || 0) + (q[s] || 0); });
        ex.series += series; ex.pieces += pcs;
      } else {
        list.push({ id: p.id, name: p.name, color: c.name, mode: m, series, sizes: q, pieces: pcs, price: p.price || 0 });
      }
      save(); renderList();
      fab.classList.remove('is-bump'); void fab.offsetWidth; fab.classList.add('is-bump');
      add.textContent = t('Eklendi ✓', 'Added ✓');
      setTimeout(() => { add.textContent = t('Listeye Ekle', 'Add to List'); }, 1600);
    });
    pick(color);
  });

  // ---------- Kategori filtresi
  const filters = document.querySelectorAll('.stock-filter button');
  filters.forEach(b => b.addEventListener('click', () => {
    filters.forEach(x => x.classList.toggle('is-active', x === b));
    document.querySelectorAll('.stock-card').forEach(c => { c.hidden = b.dataset.filter !== '*' && c.dataset.cat !== b.dataset.filter; });
  }));

  // ---------- Sipariş talebi listesi (sadece sipariş butonları varsa gösterilir)
  const hasOrder = !!document.querySelector('[data-add]');
  const fab = document.createElement('button');
  fab.type = 'button'; fab.className = 'stock-fab';
  fab.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/></svg><span>${t('Sipariş Talebi', 'Order Request')}</span><b data-count>0</b>`;
  const panel = document.createElement('aside');
  panel.className = 'stock-list'; panel.hidden = true;
  panel.setAttribute('aria-label', t('Sipariş talebi listesi', 'Order request list'));
  panel.innerHTML = `<div class="stock-list__head"><h2>${t('Sipariş Talebi', 'Order Request')}</h2><button type="button" class="stock-list__close" aria-label="${t('Kapat', 'Close')}">×</button></div>
<div class="stock-list__items" data-items></div>
<div class="stock-list__foot">
<p class="stock-list__total" data-total></p>
<div class="stock-list__fields"><input type="text" placeholder="${t('Ad Soyad', 'Full name')}" autocomplete="name" data-f="name"><input type="text" placeholder="${t('Firma (isteğe bağlı)', 'Company (optional)')}" autocomplete="organization" data-f="company"><input type="tel" placeholder="${t('Telefon', 'Phone')}" autocomplete="tel" data-f="phone"></div>
<button type="button" class="btn stock-list__send" data-send="wa">${t('WhatsApp’tan Gönder', 'Send via WhatsApp')}</button>
<button type="button" class="btn btn--outline stock-list__send" data-send="mail">${t('E-postayla Gönder', 'Send via Email')}</button>
<p class="stock-list__note">${t('Bu bir ödeme adımı değildir. Talebiniz bize ulaşır, stok ve teslim bilgisiyle size dönüş yaparız.', 'This is not a payment step. Your request reaches us and we get back to you with stock and delivery details.')} <a href="${EN ? 'privacy.html' : 'kvkk.html'}">${t('KVKK', 'Privacy')}</a></p>
<button type="button" class="stock-list__clear" data-clear>${t('Listeyi temizle', 'Clear list')}</button>
</div>`;
  if (hasOrder) {
    document.body.append(fab, panel);
    document.body.classList.add('has-stock-list');
  }

  const openList = () => { panel.hidden = false; fab.setAttribute('aria-expanded', 'true'); };
  const closeList = () => { panel.hidden = true; fab.setAttribute('aria-expanded', 'false'); };
  fab.addEventListener('click', () => (panel.hidden ? openList() : closeList()));
  panel.querySelector('.stock-list__close').addEventListener('click', closeList);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeList(); });

  const line = x => {
    const sz = Object.entries(x.sizes).filter(([, v]) => v).map(([k, v]) => `${k}:${v}`).join(' ');
    const what = x.mode === 'series' ? `${x.series} ${t('seri', 'packs')} (${x.pieces} ${t('adet', 'pcs')})` : `${x.pieces} ${t('adet', 'pcs')}`;
    return { what, sz };
  };
  const renderList = () => {
    fab.querySelector('[data-count]').textContent = list.length;
    fab.hidden = !list.length;
    if (!list.length) closeList();
    const box = panel.querySelector('[data-items]');
    box.innerHTML = list.map((x, i) => {
      const l = line(x);
      return `<div class="stock-list__item"><div><strong>${esc(x.name)}</strong><span>${esc(x.color)} · ${esc(l.what)}</span><small>${esc(l.sz)}</small></div><div class="stock-list__right">${x.price ? `<span>${esc(money(x.price * x.pieces))}</span>` : ''}<button type="button" data-remove="${i}" aria-label="${t('Kaldır', 'Remove')}">×</button></div></div>`;
    }).join('');
    const pcs = list.reduce((a, x) => a + x.pieces, 0);
    const amount = list.reduce((a, x) => a + x.pieces * x.price, 0);
    panel.querySelector('[data-total]').textContent = list.length
      ? `${t('Toplam', 'Total')}: ${pcs} ${t('adet', 'pcs')}` + (amount ? ` · ${money(amount)} ${t('+ KDV', '+ VAT')}` : '') : '';
    box.querySelectorAll('[data-remove]').forEach(b => b.addEventListener('click', () => { list.splice(+b.dataset.remove, 1); save(); renderList(); }));
  };
  panel.querySelector('[data-clear]').addEventListener('click', () => { list = []; save(); renderList(); });

  const message = () => {
    const f = k => (panel.querySelector(`[data-f="${k}"]`).value || '').trim();
    const rows = list.map((x, i) => {
      const l = line(x);
      return `${i + 1}) ${x.name} – ${x.color} – ${l.what}${l.sz ? `\n   ${l.sz}` : ''}${x.price ? `\n   ${money(x.price * x.pieces)}` : ''}`;
    });
    const pcs = list.reduce((a, x) => a + x.pieces, 0);
    const amount = list.reduce((a, x) => a + x.pieces * x.price, 0);
    const out = [t('*ARGENT TEKSTİL – STOK SİPARİŞ TALEBİ*', '*ARGENT TEKSTIL – STOCK ORDER REQUEST*'), '', ...rows, '',
      `${t('Toplam', 'Total')}: ${pcs} ${t('adet', 'pcs')}${amount ? ` · ${money(amount)} ${t('+ KDV', '+ VAT')}` : ''}`];
    const who = [['name', t('Ad Soyad', 'Name')], ['company', t('Firma', 'Company')], ['phone', t('Telefon', 'Phone')]]
      .filter(([k]) => f(k)).map(([k, label]) => `${label}: ${f(k)}`);
    if (who.length) out.push('', ...who);
    return out.join('\n');
  };
  panel.querySelectorAll('[data-send]').forEach(b => b.addEventListener('click', () => {
    if (!list.length) return;
    const text = message();
    if (b.dataset.send === 'wa') window.open(`https://wa.me/${WA}?text=${encodeURIComponent(text)}`, '_blank', 'noopener,noreferrer');
    else window.location.href = `mailto:${MAIL}?subject=${encodeURIComponent(t('Stok Sipariş Talebi', 'Stock Order Request'))}&body=${encodeURIComponent(text)}`;
  }));
  if (hasOrder) renderList();
}
