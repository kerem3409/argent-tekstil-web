// Ürünler: tek katalog – kategori filtresi ve ürün penceresi (stok bilgisi dahil)
(() => {
  const root = document.getElementById('urun-katalog');
  if (!root) return;
  const { ui, p: data } = JSON.parse(document.getElementById('uk-data').textContent);
  const cards = [...root.querySelectorAll('.uk-card')];
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  root.querySelectorAll('.kc-tab').forEach((tab) => tab.addEventListener('click', () => {
    root.querySelectorAll('.kc-tab').forEach((t) => t.classList.toggle('is-active', t === tab));
    cards.forEach((c) => { c.hidden = tab.dataset.cat !== 'all' && c.dataset.cat !== tab.dataset.cat; });
  }));

  const dlg = $('uk-dialog');
  let cur = null;
  const top = () => { if (dlg.scrollTop > 40) dlg.scrollTo({ top: 0, behavior: 'smooth' }); };
  const show = (src, alt) => { $('uk-d-img').src = src; $('uk-d-img').alt = alt; };
  // Açık ürünün (ve seçili rengin) doğrudan bağlantısı
  const link = () => `${location.origin}${location.pathname}#urun=${cur.id}${cur.ci != null ? `&renk=${cur.ci + 1}` : ''}`;
  const wa = (msg) => `https://wa.me/905425135777?text=${encodeURIComponent(`${msg}\n${link()}`)}`;

  const shareBtn = dlg.querySelector('.uk-share');
  const shareText = shareBtn.querySelector('span');
  let shareTimer = null;
  const shareLabel = (text) => {
    clearTimeout(shareTimer);
    shareText.textContent = text;
    if (text !== ui.share) shareTimer = setTimeout(() => shareLabel(ui.share), 2200);
  };
  shareBtn.addEventListener('click', async () => {
    const color = cur.ci != null ? cur.stok.renk[cur.ci].ad : '';
    const title = color ? `${cur.ad} – ${color}` : cur.ad;
    // Paylaşımda, önizlemede rengin fotoğrafı çıkan sayfa kullanılır
    const page = cur.ci != null ? cur.stok.renk[cur.ci].pay : cur.pay;
    const url = page ? new URL(page, location.href.split('#')[0]).href : link();
    window.argentTrack?.('share', { content_type: 'product', item_id: cur.id });
    if (navigator.share) {
      try { await navigator.share({ title, text: title, url }); return; } catch (error) {
        if (error.name === 'AbortError') return;
      }
    }
    try { await navigator.clipboard.writeText(url); shareLabel(ui.copied); } catch (error) { window.prompt(ui.share, url); }
  });

  const setColor = (i) => {
    const r = cur.stok.renk[i]; cur.ci = i;
    $('uk-d-vname').textContent = r.ad;
    $('uk-d-vstat').textContent = ui.status[r.durum] || ''; $('uk-d-vstat').dataset.s = r.durum;
    $('uk-d-variants').querySelectorAll('button').forEach((b, j) => b.classList.toggle('is-active', j === i));
    const th = $('uk-d-thumbs');
    if (r.th && r.th.length) {
      th.parentElement.hidden = false;
      th.innerHTML = r.th.map((src) => `<button type="button"><img src="${esc(src)}" alt="" width="96" height="96"></button>`).join('');
      th.querySelectorAll('button').forEach((b, k) => b.addEventListener('click', () => {
        show(r.th[k], `${cur.ad} – ${r.ad}`); top();
        th.querySelectorAll('button').forEach((x, n) => x.classList.toggle('is-active', n === k));
      }));
      show(r.th[0], `${cur.ad} – ${r.ad}`);
      th.querySelector('button').classList.add('is-active');
    } else {
      if (r.img) show(r.img, `${cur.ad} – ${r.ad}`);
      th.querySelectorAll('button').forEach((b) => b.classList.remove('is-active'));
      if (cur.imgs.length < 2) { th.innerHTML = ''; th.parentElement.hidden = true; }
    }
    $('uk-d-wa').href = wa(ui.msg_stock.replace('{p}', cur.ad).replace('{c}', r.ad.toLocaleLowerCase(document.documentElement.lang)));
  };

  const open = (id, ci = 0) => {
    cur = data[id]; if (!cur) return;
    cur.id = id; cur.ci = null;
    shareLabel(ui.share);
    $('uk-d-cat').textContent = cur.cat;
    $('uk-d-name').innerHTML = esc(cur.ad) + (cur.stok && ui.stock ? ` <span class="uk-badge uk-badge--inline">${esc(ui.stock)}</span>` : '');
    $('uk-d-desc').textContent = cur.aciklama;
    $('uk-d-specs').innerHTML = cur.oz.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('');
    $('uk-d-note').textContent = cur.not || ''; $('uk-d-note').hidden = !cur.not;
    const th = $('uk-d-thumbs');
    th.parentElement.hidden = cur.imgs.length < 2;
    th.innerHTML = cur.imgs.map((g) => `<button type="button" aria-label="${esc(g.alt)}"><img src="${esc(g.src)}" alt="" width="96" height="96"></button>`).join('');
    th.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => {
      show(cur.imgs[i].src, cur.imgs[i].alt); top();
      th.querySelectorAll('button').forEach((x, j) => x.classList.toggle('is-active', j === i));
    }));
    const st = $('uk-d-stock');
    if (cur.stok) {
      st.hidden = false;
      const s = cur.stok;
      $('uk-d-variants').innerHTML = s.renk.map((r) =>
        `<button type="button" aria-label="${esc(r.ad)}" class="${r.durum === 'tukendi' ? 'is-out' : ''}">${r.img ? `<img src="${esc(r.img)}" alt="" width="60" height="72">` : ''}<span style="--c:${esc(r.hex)}"></span></button>`).join('');
      $('uk-d-variants').querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => { setColor(i); top(); }));
      // Seri şartı yoksa (yalnızca adet bazlı satış) seri bilgisi gösterilmez, sadece en az adet yazılır
      const bySeries = !!s.minS;
      const minTxt = bySeries ? ui.min.replace('{s}', s.minS).replace('{p}', s.minP || 10) : ui.min_pcs.replace('{p}', s.minP || 10);
      $('uk-d-sinfo').innerHTML = (bySeries ? `<li><b>${esc(ui.series)}:</b> ${esc(s.seri)} (${esc(ui.pcs.replace('{n}', s.adet))})</li>` : '') + `<li>${esc(minTxt)}</li>` + (ui.fast ? `<li>${esc(ui.fast)}</li>` : '');
      $('uk-d-wa').textContent = ui.wa_stock;
      show(cur.imgs[0].src, cur.imgs[0].alt);
      setColor(Math.min(Math.max(ci, 0), s.renk.length - 1));
    } else {
      st.hidden = true;
      $('uk-d-wa').textContent = ui.wa_quote;
      $('uk-d-wa').href = wa(ui.msg_quote.replace('{p}', cur.ad));
      show(cur.imgs[0].src, cur.imgs[0].alt);
      th.querySelector('button')?.classList.add('is-active');
    }
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    dlg.scrollTop = 0;
  };
  cards.forEach((c) => c.querySelector('button').addEventListener('click', () => open(c.dataset.id)));
  const fromHash = () => {
    const raw = location.hash.slice(1);
    const h = new URLSearchParams(raw);
    if (h.get('urun')) return open(h.get('urun'), (parseInt(h.get('renk'), 10) || 1) - 1);
    if (data[raw]) return open(raw);
    const bySid = Object.keys(data).find((k) => data[k].stok && data[k].stok.sid === raw);
    if (bySid) return open(bySid);
    const tab = root.querySelector(`.kc-tab[data-cat="${CSS.escape(raw)}"]`);
    if (tab) { tab.click(); root.scrollIntoView({ behavior: 'smooth' }); }
  };
  fromHash();
  window.addEventListener('hashchange', fromHash);
  dlg.querySelector('.kc-dialog__close').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
})();
