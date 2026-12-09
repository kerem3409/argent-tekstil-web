#!/usr/bin/env python3
"""SEO / yapay zeka görünürlüğü için sayfa başlığı (head) düzenlemeleri.

Tekrar tekrar çalıştırılabilir (idempotent):
  1. Ana sayfa adreslerini kök adrese çeker:
     https://argenttekstil.com/index.html     -> https://argenttekstil.com/
     https://argenttekstil.com/en/index.html  -> https://argenttekstil.com/en/
  2. Her sayfaya yapılandırılmış veri (JSON-LD, data-seo-ld) ekler:
     işletme (LocalBusiness) + WebSite, hizmet (Service), Hakkımızda (AboutPage),
     sayfa yolu (BreadcrumbList).
  3. sitemap.xml'i kök adreslerle ve lastmod tarihiyle yeniden yazar.

Kullanım: python3 scripts/seo/seo_meta.py
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://argenttekstil.com/"
BIZ_ID = SITE + "#isletme"
SITE_ID = SITE + "#website"

# ---------------------------------------------------------------- işletme bilgileri
ADDRESS = {
    "@type": "PostalAddress",
    "streetAddress": "Ata Mahallesi, Afrodisias Bulvarı, Demirciler Sitesi No: 6/A",
    "addressLocality": "Efeler",
    "addressRegion": "Aydın",
    "postalCode": "09010",
    "addressCountry": "TR",
}
SAME_AS = ["https://www.instagram.com/argenttekstil", "https://www.youtube.com/@ArgentTekstil", "https://share.google/988z3aiq3tGLpRZs3"]

TEXT = {
    "tr": {
        "home": SITE,
        "home_name": "Ana Sayfa",
        "biz_desc": "Argent Tekstil, 2009'dan bu yana Efeler / Aydın'daki kendi tesisinde tişört, polo, "
                    "sweatshirt, eşofman, pijama ve logolu personel kıyafeti üreten bir tekstil üreticisidir. "
                    "Markalar için kendi etiketiyle (private label) üretim, Argent Kurumsal Giyim adıyla logolu "
                    "personel kıyafetleri, hazır stoktan toptan satış ile kesim, dikim, nakış, baskı ve paketleme "
                    "gibi fason hizmetler sunar. Aylık yaklaşık 15.000 adet kapasiteyle Türkiye'nin her yerine gönderim yapar.",
        "knows": ["Tekstil üretimi", "Private label üretim", "Fason tekstil üretimi", "Logolu personel kıyafetleri",
                  "Kurumsal giyim", "Tişört üretimi", "Sweatshirt ve hoodie üretimi", "Pijama üretimi",
                  "Nakış", "Transfer baskı", "E-ticaret için az adetli üretim", "Toptan tekstil"],
        "country": "Türkiye",
        "lang": "tr-TR",
    },
    "en": {
        "home": SITE + "en/",
        "home_name": "Home",
        "biz_desc": "Argent Tekstil is an apparel manufacturer producing t-shirts, polos, sweatshirts, joggers, "
                    "pyjamas and branded staff uniforms in its own facility in Efeler, Aydın, Turkey, since 2009. "
                    "It offers private label manufacturing for brands, branded staff uniforms under the name "
                    "Argent Corporate Wear, wholesale from ready stock, and contract services such as cutting, sewing, "
                    "embroidery, printing and packing. Capacity is about 15,000 pieces per month, shipping across Turkey.",
        "knows": ["Apparel manufacturing", "Private label manufacturing", "Contract garment production",
                  "Branded staff uniforms", "Corporate wear", "T-shirt manufacturing",
                  "Sweatshirt and hoodie manufacturing", "Pyjama manufacturing", "Embroidery",
                  "Transfer printing", "Small-batch production for e-commerce", "Wholesale apparel"],
        "country": "Turkey",
        "lang": "en",
    },
}

# Hizmet sayfaları: dosya -> (ad, açıklama, hizmet türü)
SERVICES = {
    "tr": {
        "ozel-uretim.html": ("Kendi Markanız: Private Label Tekstil Üretimi",
                             "Kendi markanız için tekstil üretimi. Markanız hazırsa yalnızca üretim; yeni başlıyorsanız "
                             "logo, dokuma etiket, sallama kart, numune, üretim ve ambalajla anahtar teslim süreç. "
                             "E-ticaret için az adetle başlanabilir.",
                             "Private label tekstil üretimi"),
        "personel-kiyafetleri.html": ("Argent Kurumsal Giyim: Logolu Personel Kıyafetleri",
                                      "İşletmeler için nakışlı ve baskılı logolu personel kıyafetleri: polo, tişört, "
                                      "polar, yelek, softshell, önlük ve iş kıyafetleri. Hazır koleksiyondan 10, özel "
                                      "üretimde 30 adetten itibaren. Üretim öncesi dijital logo önizlemesi.",
                                      "Kurumsal giyim ve personel kıyafeti üretimi"),
        "hizmetler.html": ("Atölye Hizmetleri: Kesim, Dikim, Nakış, Baskı, Paketleme",
                           "Kendi tesisimizde komple veya fason tekstil üretimi: kalıp, kesim, dikim, nakış, "
                           "baskı, kalite kontrol, ütü ve paketleme. İhtiyacınız olan aşamayı ayrı da üstlenebiliriz.",
                           "Fason tekstil üretimi"),
    },
    "en": {
        "en/private-label.html": ("Private Label Apparel Manufacturing",
                                  "Apparel production for your own brand: production only if your brand is ready, or a "
                                  "turnkey process from logo, woven labels and hang tags to samples, production and "
                                  "packaging. Small starting quantities for e-commerce.",
                                  "Private label apparel manufacturing"),
        "en/workwear.html": ("Argent Corporate Wear: Branded Staff Uniforms",
                             "Embroidered and printed branded staff uniforms: polos, t-shirts, fleece, vests, softshell, "
                             "aprons and workwear. From 10 pieces on ready-collection items, 30 pieces for custom "
                             "production. Digital logo mock-up before production.",
                             "Corporate wear and staff uniform manufacturing"),
        "en/services.html": ("Workshop Services: Cutting, Sewing, Embroidery, Printing, Packing",
                             "Full-package or contract apparel production in our own facility: patterns, cutting, "
                             "sewing, embroidery, printing, quality control, pressing and packing. Any single stage "
                             "can also be ordered on its own.",
                             "Contract apparel manufacturing"),
    },
}

ABOUT = {"tr": "hakkimizda.html", "en": "en/about.html"}

# Sayfa yolu (breadcrumb) için başlık; ana sayfalar hariç.
CRUMB = {
    "hakkimizda.html": "Hakkımızda", "urunler.html": "Ürünlerimiz", "hizmetler.html": "Atölyemiz",
    "ozel-uretim.html": "Kendi Markanız", "personel-kiyafetleri.html": "Kurumsal Giyim",
    "iletisim.html": "İletişim", "sss.html": "Sıkça Sorulan Sorular", "kvkk.html": "KVKK Aydınlatma Metni",
    "en/about.html": "About Us", "en/products.html": "Our Products", "en/services.html": "Our Workshop",
    "en/private-label.html": "Private Label", "en/workwear.html": "Corporate Wear",
    "en/contact.html": "Contact", "en/faq.html": "FAQ", "en/privacy.html": "Privacy Notice",
}

# Sitemap sırası (yalnızca yayındaki, Google'a açık sayfalar)
SITEMAP = ["index.html", "hakkimizda.html", "urunler.html", "hizmetler.html", "ozel-uretim.html",
           "personel-kiyafetleri.html", "iletisim.html", "kvkk.html", "sss.html",
           "en/index.html", "en/about.html", "en/products.html", "en/services.html", "en/private-label.html",
           "en/workwear.html", "en/contact.html", "en/faq.html", "en/privacy.html"]


def _guide_pages():
    try:
        from guides_data import GUIDES, HUB
    except Exception:
        return []
    out = [HUB["tr"]["slug"]] + [g["tr_slug"] for g in GUIDES]
    out += ["en/" + HUB["en"]["slug"]] + ["en/" + g["en_slug"] for g in GUIDES]
    return out


def page_url(f):
    if f == "index.html":
        return SITE
    if f == "en/index.html":
        return SITE + "en/"
    return SITE + f


def business(lang):
    t = TEXT[lang]
    return {
        "@type": "LocalBusiness",
        "@id": BIZ_ID,
        "name": "Argent Tekstil",
        "alternateName": ["Argent Kurumsal Giyim", "Argent Corporate Wear"] if lang == "en" else ["Argent Kurumsal Giyim"],
        "description": t["biz_desc"],
        "url": t["home"],
        "logo": SITE + "assets/images/logo/argent-logo.png",
        "image": SITE + "assets/images/social/argent-social-share.jpg",
        "email": "argenttekstil@gmail.com",
        "telephone": "+90 542 513 57 77",
        "address": ADDRESS,
        "foundingDate": "2009",
        "areaServed": {"@type": "Country", "name": t["country"]},
        "knowsAbout": t["knows"],
        "knowsLanguage": ["tr", "en"],
        "sameAs": SAME_AS,
        "hasMap": SAME_AS[1],
    }


def provider_ref():
    return {"@type": "LocalBusiness", "@id": BIZ_ID, "name": "Argent Tekstil", "url": SITE}


def breadcrumb(f, lang):
    t = TEXT[lang]
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["home_name"], "item": t["home"]},
            {"@type": "ListItem", "position": 2, "name": CRUMB[f], "item": page_url(f)},
        ],
    }


def graph_for(f):
    lang = "en" if f.startswith("en/") else "tr"
    t = TEXT[lang]
    g = []
    if f in ("index.html", "en/index.html"):
        g.append(business(lang))
        g.append({"@type": "WebSite", "@id": SITE_ID, "url": SITE, "name": "Argent Tekstil",
                  "inLanguage": ["tr-TR", "en"], "publisher": {"@id": BIZ_ID}})
        return g
    if f in SERVICES[lang]:
        name, desc, stype = SERVICES[lang][f]
        g.append({"@type": "Service", "name": name, "description": desc, "serviceType": stype,
                  "url": page_url(f), "provider": provider_ref(),
                  "areaServed": {"@type": "Country", "name": t["country"]}, "inLanguage": t["lang"]})
    if f == ABOUT[lang]:
        g.append({"@type": "AboutPage", "url": page_url(f), "inLanguage": t["lang"],
                  "about": provider_ref(), "mainEntity": {"@id": BIZ_ID}})
    if f in CRUMB:
        g.append(breadcrumb(f, lang))
    return g


LD_RE = re.compile(r'<script type="application/ld\+json" data-seo-ld>.*?</script>', re.S)
OLD_BIZ_RE = re.compile(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"LocalBusiness".*?</script>', re.S)


def fix_home_urls(s):
    s = s.replace(SITE + "en/index.html", SITE + "en/")
    s = s.replace(SITE + "index.html", SITE)
    return s


def process(f):
    path = os.path.join(ROOT, f)
    s = open(path, encoding="utf8").read()
    orig = s
    s = fix_home_urls(s)
    s = LD_RE.sub("", s)
    if f in ("index.html", "en/index.html"):
        s = OLD_BIZ_RE.sub("", s)
    g = graph_for(f)
    if g:
        block = ('<script type="application/ld+json" data-seo-ld>'
                 + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))
                 + "</script>")
        s = s.replace("</head>", block + "</head>", 1)
    if s != orig:
        open(path, "w", encoding="utf8").write(s)
        return True
    return False


def write_sitemap():
    today = datetime.date.today().isoformat()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for f in SITEMAP + _guide_pages():
        lines.append(f"  <url><loc>{page_url(f)}</loc><lastmod>{today}</lastmod></url>")
    lines.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf8").write("\n".join(lines) + "\n")


def main():
    changed = []
    files = [f for f in os.listdir(ROOT) if f.endswith(".html")]
    files += ["en/" + f for f in os.listdir(os.path.join(ROOT, "en")) if f.endswith(".html")]
    for f in sorted(files):
        if process(f):
            changed.append(f)
    write_sitemap()
    print("Güncellenen sayfalar:", *changed, sep="\n  ")


if __name__ == "__main__":
    main()
