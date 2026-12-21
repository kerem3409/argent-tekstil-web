// Stoklu Ürünler: renk seçimi, seri veya beden bazında adet, WhatsApp'tan gönderme
{
  const EN = document.documentElement.lang === 'en';
  const t = (tr, en) => (EN ? en : tr);
  const WA = '905425135777';
  const STATUS = { stokta: t('Stokta', 'In stock'), az: t('Az kaldı', 'Low stock'), tukendi: t('Tükendi', 'Sold out') };
  const money = v => EN
    ? 'TRY ' + v.toLocaleString('en-US', { maximumFractionDigits: 2 })
    : '₺' + v.toLocaleString('tr-TR', { maximumFractionDigits: 2 });
  const num = el => Math.max(0, parseInt(el && el.value, 10) || 0);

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
    const send = card.querySelector('[data-send]');
    const mode = () => (card.querySelector('.stock-mode input:checked') || {}).value || card.dataset.mode;

    const selection = () => {
      if (mode() === 'series') {
        const n = num(seriesInput);
        return { n, sizes: Object.fromEntries(p.sizes.map(s => [s, (p.series[s] || 0) * n])) };
      }
      return { n: 0, sizes: Object.fromEntries([...sizeInputs].map(i => [i.dataset.size, num(i)])) };
    };
    const total = q => Object.values(q).reduce((a, b) => a + b, 0);

    // 'empty' = adet girilmedi (sadece bilgi sorulur), 'low' = minimumun altında, 'ok'
    const check = () => {
      const s = selection(); const pcs = total(s.sizes);
      if (!pcs) return { state: 'empty', s, pcs };
      if (mode() === 'series' && s.n < p.minSeries) return { state: 'low', s, pcs };
      if (mode() === 'sizes' && pcs < p.minPieces) return { state: 'low', s, pcs };
      return { state: 'ok', s, pcs };
    };

    const refresh = () => {
      const c = p.colors[color];
      const out = c.status === 'tukendi';
      const r = check();
      if (out) sum.textContent = t('Bu renk şu an tükendi; benzer renkler için yazabilirsiniz.', 'This colour is sold out; message us for alternatives.');
      else if (r.state === 'empty') sum.textContent = mode() === 'series'
        ? t(`Seri adedini girin (en az ${p.minSeries}).`, `Enter the number of packs (min. ${p.minSeries}).`)
        : t(`Beden adetlerini girin (en az ${p.minPieces} adet).`, `Enter quantities per size (min. ${p.minPieces} pcs).`);
      else if (r.state === 'low') sum.textContent = mode() === 'series'
        ? t(`En az ${p.minSeries} seri gerekiyor.`, `Minimum ${p.minSeries} packs.`)
        : t(`Toplam ${r.pcs} adet; en az ${p.minPieces} adet gerekiyor.`, `${r.pcs} pcs; minimum ${p.minPieces} pcs.`);
      else sum.textContent = `${t('Toplam', 'Total')}: ${r.pcs} ${t('adet', 'pcs')}` + (p.price ? ` · ${money(r.pcs * p.price)} ${t('+ KDV', '+ VAT')}` : '');
      sum.classList.toggle('is-warn', !out && r.state === 'low');
      send.textContent = r.state === 'ok' && !out ? t('WhatsApp’tan Gönder', 'Send via WhatsApp') : t('WhatsApp’tan Sor', 'Ask on WhatsApp');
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
    card.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => {
      let v = num(seriesInput) + (+b.dataset.step);
      if (+b.dataset.step > 0 && v < p.minSeries) v = p.minSeries;
      if (v < p.minSeries) v = 0;
      seriesInput.value = v;
      refresh();
    }));
    card.querySelectorAll('input[type=number]').forEach(i => i.addEventListener('input', refresh));

    send.addEventListener('click', () => {
      const c = p.colors[color];
      const r = check();
      const lines = [];
      if (r.state === 'empty' || c.status === 'tukendi') {
        lines.push(t(`Merhaba, stoktaki ${p.name} (${c.name}) hakkında bilgi almak istiyorum.`,
                     `Hello, I would like information about ${p.name} (${c.name}) from your stock.`));
      } else {
        const sz = Object.entries(r.s.sizes).filter(([, v]) => v).map(([k, v]) => `${k}:${v}`).join('  ');
        lines.push(t('*ARGENT TEKSTİL – STOK SİPARİŞ TALEBİ*', '*ARGENT TEKSTIL – STOCK ORDER REQUEST*'), '');
        lines.push(`${p.name} – ${c.name}`);
        lines.push(mode() === 'series'
          ? `${r.s.n} ${t('seri', 'packs')} (${r.pcs} ${t('adet', 'pcs')})`
          : `${t('Beden bazında', 'By size')}: ${r.pcs} ${t('adet', 'pcs')}`);
        lines.push(sz);
        if (p.price) lines.push(`${t('Tutar', 'Amount')}: ${money(r.pcs * p.price)} ${t('+ KDV', '+ VAT')}`);
        if (r.state === 'low') lines.push('', t('(Minimum adedin altında; mümkün olup olmadığını sormak istiyorum.)', '(Below the minimum; asking whether it is possible.)'));
      }
      window.argentTrack?.('generate_lead', { lead_source: 'stock_list' });
      window.open(`https://wa.me/${WA}?text=${encodeURIComponent(lines.join('\n'))}`, '_blank', 'noopener,noreferrer');
    });

    pick(color);
  });

  const filters = document.querySelectorAll('.stock-filter button');
  filters.forEach(b => b.addEventListener('click', () => {
    filters.forEach(x => x.classList.toggle('is-active', x === b));
    document.querySelectorAll('.stock-card').forEach(c => { c.hidden = b.dataset.filter !== '*' && c.dataset.cat !== b.dataset.filter; });
  }));
}
