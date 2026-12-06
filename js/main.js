document.addEventListener('DOMContentLoaded', () => {
  const EN = document.documentElement.lang === 'en';
  const t = (tr, en) => (EN ? en : tr);
  const body = document.body;
  const root = document.documentElement;
  const header = document.querySelector('.site-header');
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.main-nav');
  const brandIntro = document.querySelector('[data-brand-intro]');

  if (brandIntro) {
    const introWasShown = root.classList.contains('intro-seen');

    if (introWasShown) {
      brandIntro.remove();
      root.classList.remove('intro-pending');
    } else {
      const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      let introFinished = false;
      body.classList.add('intro-active');
      root.classList.add('intro-active');

      const finishIntro = () => {
        if (introFinished) return;
        introFinished = true;
        body.classList.remove('intro-active');
        root.classList.remove('intro-active');
        root.classList.add('intro-complete');
        brandIntro.style.pointerEvents = 'none';
        window.setTimeout(() => brandIntro.remove(), reducedMotion ? 20 : 80);
        window.setTimeout(() => root.classList.remove('intro-pending'), reducedMotion ? 20 : 180);
      };

      window.setTimeout(finishIntro, 2000);
      try { sessionStorage.setItem('argentIntroShown', '1'); } catch (error) { /* Intro still closes safely. */ }
      window.setTimeout(finishIntro, reducedMotion ? 180 : 1600);
    }
  }

  if (nav && !nav.querySelector('.mobile-nav-cta')) {
    const mobileCta = document.createElement('a');
    mobileCta.className = 'mobile-nav-cta';
    mobileCta.href = t('iletisim.html#teklif', 'contact.html#teklif');
    mobileCta.textContent = t('TEKLİF AL', 'GET A QUOTE');
    nav.appendChild(mobileCta);
  }

  const closeMenu = () => {
    body.classList.remove('menu-open');
    root.classList.remove('menu-open');
    menuButton?.setAttribute('aria-expanded', 'false');
    menuButton?.setAttribute('aria-label', t('Menüyü aç', 'Open menu'));
  };

  menuButton?.addEventListener('click', () => {
    const isOpen = body.classList.toggle('menu-open');
    root.classList.toggle('menu-open', isOpen);
    menuButton.setAttribute('aria-expanded', String(isOpen));
    menuButton.setAttribute('aria-label', isOpen ? t('Menüyü kapat', 'Close menu') : t('Menüyü aç', 'Open menu'));
  });
  nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && body.classList.contains('menu-open')) closeMenu();
  });
  window.addEventListener('resize', () => { if (window.innerWidth > 1024) closeMenu(); });

  const updateHeader = () => header?.classList.toggle('scrolled', window.scrollY > 20);
  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });

  document.querySelectorAll('[data-year]').forEach(el => { el.textContent = new Date().getFullYear(); });

  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: .12 });
    reveals.forEach(el => observer.observe(el));
  } else {
    reveals.forEach(el => el.classList.add('is-visible'));
  }

  const form = document.querySelector('#contact-form');
  const requestedProduct = new URLSearchParams(window.location.search).get('urun');
  const productNames = {
    'polo-yaka': ['Polo Yaka Tişört', 'Polo Shirt'], 'sifir-yaka': ['Sıfır Yaka Tişört', 'Crew Neck T-Shirt'], oversize: ['Oversize Tişört', 'Oversized T-Shirt'],
    hoodie: ['Hoodie', 'Hoodie'], 'sifir-yaka-sweatshirt': ['Sıfır Yaka Sweatshirt', 'Crew Neck Sweatshirt'], 'fermuarli-sweatshirt': ['Fermuarlı Sweatshirt', 'Zip Sweatshirt'],
    'fermuarli-sweat': ['Fermuarlı Sweatshirt', 'Zip Sweatshirt'], 'esofman-alti': ['Eşofman Altı', 'Sweatpants'], esofman: ['Eşofman Altı', 'Sweatpants'],
    jogger: ['Jogger', 'Jogger'], sort: ['Şort', 'Shorts'], 'sortlu-takim': ['Şortlu Takım', 'Shorts Set'], 'sweatshirt-takim': ['Sweatshirt Takım', 'Sweatshirt Set'],
    'ust-alt-takim': ['Üst + Alt Takım', 'Top + Bottom Set']
  };
  const topicSelect = form?.elements.namedItem('topic');
  const messageBox = form?.elements.namedItem('message');
  if (requestedProduct && topicSelect instanceof HTMLSelectElement) {
    const personnel = ['personel-kiyafetleri', 'is-elbiseleri'].includes(requestedProduct);
    topicSelect.value = personnel ? 'personel' : (requestedProduct === 'fason' ? 'fason' : 'uretim');
    const name = productNames[requestedProduct];
    if (name && messageBox instanceof HTMLTextAreaElement && !messageBox.value) {
      messageBox.value = `${t('Ürün', 'Product')}: ${t(name[0], name[1])}\n`;
    }
  }

  const buildMessage = () => {
    const formData = new FormData(form);
    const value = field => String(formData.get(field) || '').trim();
    const topicLabel = topicSelect instanceof HTMLSelectElement && topicSelect.value
      ? topicSelect.selectedOptions[0]?.textContent?.trim() : '';
    const lines = [
      t('*ARGENT TEKSTİL - YENİ TALEP*', '*ARGENT TEKSTIL - NEW REQUEST*'),
      '',
      `${t('Ad Soyad', 'Name')}: ${value('name')}`,
      `${t('Telefon', 'Phone')}: ${value('phone')}`
    ];
    if (value('company')) lines.push(`${t('Firma / Marka', 'Company / Brand')}: ${value('company')}`);
    if (topicLabel) lines.push(`${t('Konu', 'Subject')}: ${topicLabel}`);
    lines.push('', t('Mesaj:', 'Message:'), value('message'));
    return lines;
  };

  form?.addEventListener('submit', event => {
    event.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    const whatsappUrl = `https://wa.me/905425135777?text=${encodeURIComponent(buildMessage().join('\n'))}`;
    window.open(whatsappUrl, '_blank', 'noopener,noreferrer');
  });

  if (messageBox instanceof HTMLTextAreaElement) {
    const grow = () => { messageBox.style.height = 'auto'; messageBox.style.height = `${messageBox.scrollHeight + 2}px`; };
    messageBox.addEventListener('input', grow); if (messageBox.value) grow();
  }

  document.querySelectorAll('[data-map-load]').forEach(button => {
    button.addEventListener('click', () => {
      const box = button.closest('.map-consent');
      if (!box) return;
      const frame = document.createElement('iframe');
      frame.src = box.dataset.mapSrc;
      frame.title = box.dataset.mapTitle || 'Google Maps';
      frame.referrerPolicy = 'no-referrer-when-downgrade';
      frame.allowFullscreen = true;
      box.replaceWith(frame);
    });
  });

  document.querySelectorAll('[data-product-gallery]').forEach(gallery => {
    const mainImage = gallery.querySelector('[data-main-image]');
    const thumbnails = gallery.querySelectorAll('[data-thumbnail]');

    thumbnails.forEach(thumbnail => {
      thumbnail.addEventListener('click', () => {
        if (!mainImage || thumbnail.classList.contains('is-active')) return;

        mainImage.classList.add('is-changing');
        window.setTimeout(() => {
          mainImage.src = thumbnail.dataset.imageSrc;
          mainImage.alt = thumbnail.dataset.imageAlt || '';
          thumbnails.forEach(item => {
            item.classList.remove('is-active');
            item.setAttribute('aria-pressed', 'false');
          });
          thumbnail.classList.add('is-active');
          thumbnail.setAttribute('aria-pressed', 'true');
          mainImage.classList.remove('is-changing');
        }, 100);
      });
    });
  });
});

// Mobil alt iletişim çubuğu: ilk ekran geçildikten sonra görünür
(() => {
  const bar = document.querySelector('.quick-contact');
  if (!bar) return;
  let ticking = false;
  const update = () => {
    ticking = false;
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    const limit = Math.max(0, Math.min(window.innerHeight * 0.6, maxScroll - 40));
    document.body.classList.toggle('qc-visible', window.scrollY > limit);
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  window.addEventListener('load', update);
  update();
})();

// Kurumsal giyim — ekip planlayıcı
(() => {
  const form = document.getElementById('kg-planner');
  if (!form) return;
  const d = form.dataset;
  const checks = [...form.querySelectorAll('input[name="urun"]')];
  const note = form.querySelector('.kg-planner__note');
  const noteText = note ? note.textContent : '';
  const applySector = (radio) => {
    const items = (radio.dataset.items || '').split(',');
    checks.forEach((c) => { c.checked = items.includes(c.value); });
  };
  form.querySelectorAll('input[name="sektor"]').forEach((r) => {
    r.addEventListener('change', () => applySector(r));
    if (r.checked) applySector(r);
  });
  const labelOf = (input) => input.closest('label').querySelector('h3, span').textContent.trim();
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const sector = form.querySelector('input[name="sektor"]:checked');
    const products = checks.filter((c) => c.checked).map(labelOf);
    const count = form.kisi.value.trim();
    if (!count) {
      form.kisi.focus();
      if (note) { note.textContent = d.lMissing; note.classList.add('is-error'); }
      return;
    }
    if (note) { note.textContent = noteText; note.classList.remove('is-error'); }
    const logo = form.querySelector('input[name="logo"]:checked');
    const lines = [d.lIntro, ''];
    if (form.firma.value.trim()) lines.push(`${d.lCompany}: ${form.firma.value.trim()}`);
    if (sector) lines.push(`${d.lSector}: ${labelOf(sector)}`);
    lines.push(`${d.lCount}: ${count}`);
    if (products.length) lines.push(`${d.lProducts}: ${products.join(', ')}`);
    if (logo) lines.push(`${d.lLogo}: ${labelOf(logo)}`);
    window.open(`https://wa.me/905425135777?text=${encodeURIComponent(lines.join('\n'))}`, '_blank', 'noopener');
  });
})();
