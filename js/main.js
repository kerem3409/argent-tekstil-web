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
    'ust-alt-takim': ['Üst + Alt Takım', 'Top + Bottom Set'], pijama: ['Pijama Takımı', 'Pyjama Set']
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
    window.argentTrack?.('generate_lead', { lead_source: 'quote_form', topic: topicSelect instanceof HTMLSelectElement ? topicSelect.value : '' });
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

// Harita: görünürken her 9 saniyede yeniden oynar
(function () {
  const map = document.querySelector('.kg-reach__map');
  if (!map || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let timer = null;
  const play = () => { map.classList.remove('is-play', 'is-fade'); void map.offsetWidth; map.classList.add('is-play'); };
  const loop = () => { map.classList.add('is-fade'); setTimeout(play, 600); };
  new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { if (!timer) { play(); timer = setInterval(loop, 9000); } }
    else { clearInterval(timer); timer = null; }
  }), { threshold: 0.35 }).observe(map);
})();

// Yürüyen Mona: bölüm ekrandayken yürür
(function () {
  const sec = document.querySelector('.kg-reach');
  if (!sec || !('IntersectionObserver' in window)) return;
  new IntersectionObserver(es => es.forEach(e => sec.classList.toggle('is-on', e.isIntersecting)), { threshold: 0.2 }).observe(sec);
})();

// Kendi Markanız: süreç okları bölüm ekrandayken akar
(function () {
  const sec = document.querySelector('.ku-process');
  if (!sec || !('IntersectionObserver' in window)) return;
  new IntersectionObserver(es => es.forEach(e => sec.classList.toggle('is-on', e.isIntersecting)), { threshold: 0.1 }).observe(sec);
})();


// Load the Google tag only when the visitor allows analytics cookies.
(() => {
  window.argentTrack = window.argentTrack || (() => {});
  const footer = document.querySelector('.footer-bottom');
  if (!footer || !['argenttekstil.com', 'www.argenttekstil.com'].includes(location.hostname)) return;

  const measurementId = 'G-BLQLZMEXF2';
  const preferenceKey = 'argentAnalyticsConsent';
  const copy = document.documentElement.lang === 'en'
    ? {
        settings: 'Cookie settings',
        message: 'With your permission, we use Google Analytics cookies to measure website visits.',
        reject: 'Reject analytics',
        accept: 'Allow analytics',
        details: 'Privacy notice',
        detailsUrl: '/en/privacy.html#cerezler'
      }
    : {
        settings: 'Çerez tercihleri',
        message: 'İzin verirseniz site ziyaretlerini ölçmek için Google Analytics çerezleri kullanırız.',
        reject: 'Analitiği reddet',
        accept: 'Analitiğe izin ver',
        details: 'KVKK Aydınlatma Metni',
        detailsUrl: '/kvkk.html#cerezler'
      };

  let choice;
  try {
    choice = localStorage.getItem(preferenceKey);
  } catch {
    // The visitor can still choose on the current page.
  }

  let loaded = false;
  window.dataLayer = window.dataLayer || [];
  function gtag() {
    window.dataLayer.push(arguments);
  }

  // Conversion events (sent only after the visitor allowed analytics).
  const pageType = (document.body.className.match(/([a-z-]+)-page/) || [])[1] || 'page';
  window.argentTrack = (name, params) => {
    if (!loaded || window['ga-disable-' + measurementId]) return;
    gtag('event', name, Object.assign({ page_type: pageType, language: document.documentElement.lang || 'tr' }, params));
  };
  document.addEventListener('click', event => {
    const link = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (!link) return;
    const href = link.getAttribute('href') || '';
    const place = link.closest('header') ? 'header' : link.closest('footer') ? 'footer'
      : link.closest('dialog, [role="dialog"]') ? 'product_dialog' : 'content';
    if (href.startsWith('tel:')) window.argentTrack('phone_click', { link_location: place });
    else if (href.startsWith('mailto:')) window.argentTrack('email_click', { link_location: place });
    else if (/^https:\/\/wa\.me\//.test(href)) window.argentTrack('whatsapp_click', { link_location: place });
  }, true);

  function allowAnalytics() {
    window['ga-disable-' + measurementId] = false;
    if (loaded) return;
    loaded = true;

    gtag('consent', 'default', {
      analytics_storage: 'denied',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied'
    });
    gtag('consent', 'update', { analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', measurementId, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      page_location: location.origin + location.pathname,
      page_referrer: document.referrer ? new URL(document.referrer).origin : ''
    });

    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + measurementId;
    document.head.append(script);
  }

  function denyAnalytics() {
    window['ga-disable-' + measurementId] = true;
    for (const name of ['_ga', '_ga_' + measurementId.slice(2)]) {
      const expired = name + '=; Max-Age=0; Path=/; Secure; SameSite=Lax';
      document.cookie = expired;
      document.cookie = expired + '; Domain=argenttekstil.com';
    }
  }

  const settings = document.createElement('button');
  settings.type = 'button';
  settings.className = 'analytics-settings';
  settings.textContent = copy.settings;
  settings.setAttribute('aria-controls', 'analytics-preferences');
  footer.append(document.createTextNode(' · '), settings);

  const panel = document.createElement('section');
  panel.id = 'analytics-preferences';
  panel.className = 'analytics-preferences';
  panel.setAttribute('aria-label', copy.settings);
  panel.innerHTML = '<p></p><a></a><div class="analytics-preferences__actions"><button type="button"></button><button type="button"></button></div>';
  panel.querySelector('p').textContent = copy.message;
  const details = panel.querySelector('a');
  details.href = copy.detailsUrl;
  details.textContent = copy.details;
  const [reject, accept] = panel.querySelectorAll('button');
  reject.textContent = copy.reject;
  accept.textContent = copy.accept;
  document.body.append(panel);

  function showPreferences(show) {
    panel.hidden = !show;
    settings.setAttribute('aria-expanded', String(show));
  }

  function choose(value) {
    try {
      localStorage.setItem(preferenceKey, value);
    } catch {
      // Honor the choice even when it cannot be stored.
    }
    showPreferences(false);
    settings.focus({ preventScroll: true });
    if (value === 'granted') allowAnalytics();
    else denyAnalytics();
  }

  settings.addEventListener('click', () => {
    showPreferences(panel.hidden);
    if (!panel.hidden) details.focus({ preventScroll: true });
  });
  reject.addEventListener('click', () => choose('denied'));
  accept.addEventListener('click', () => choose('granted'));

  showPreferences(choice !== 'granted' && choice !== 'denied');
  if (choice === 'granted') allowAnalytics();
})();
