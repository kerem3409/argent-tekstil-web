#!/usr/bin/env python3
"""Rehber sayfalarını üretir ve mevcut sayfalara rehber bağlantılarını ekler (tekrar çalıştırılabilir).

  - rehber.html + 6 rehber (TR) ve en/guides.html + 6 rehber (EN) yazılır.
    Üst/alt kısım (header, footer, <head>) sss.html ve en/faq.html'den alınır.
  - Altbilgiye "Rehber" / "Guides" bağlantısı eklenir.
  - Hizmet sayfalarına "İlgili rehberler" bloğu eklenir (<!--GUIDES-START--> ... <!--GUIDES-END-->).

make_en.py'den SONRA çalışmalıdır (make_en EN sayfaları yeniden ürettiği için).
Kullanım: python3 scripts/seo/guides.py
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guides_data import DATE, GUIDES, HUB  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://argenttekstil.com/"
BIZ_ID = SITE + "#isletme"
MARK_RE = re.compile(r"<!--GUIDES-START-->.*?<!--GUIDES-END-->", re.S)
esc = html.escape


def read(f):
    return open(os.path.join(ROOT, f), encoding="utf8").read()


def write(f, s):
    open(os.path.join(ROOT, f), "w", encoding="utf8").write(s)


def url(lang, slug):
    return SITE + ("en/" if lang == "en" else "") + slug


# ---------------------------------------------------------------- şablon
def template(lang):
    """sss.html / en/faq.html: yayına özel parçalar temizlenmiş hali."""
    s = read("sss.html" if lang == "tr" else "en/faq.html")
    s = MARK_RE.sub("", s)
    s = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>', "", s, flags=re.S)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">', "", s)
    return s


def set_meta(s, title, desc, page_url, lang, alt_tr, alt_en):
    s = re.sub(r"<title>.*?</title>", f"<title>{esc(title, quote=False)}</title>", s, count=1)
    for pat in (r'(<meta name="description" content=")[^"]*(")',
                r'(<meta property="og:description" content=")[^"]*(")',
                r'(<meta name="twitter:description" content=")[^"]*(")'):
        s = re.sub(pat, lambda m: m.group(1) + esc(desc) + m.group(2), s, count=1)
    for pat in (r'(<meta property="og:title" content=")[^"]*(")', r'(<meta name="twitter:title" content=")[^"]*(")'):
        s = re.sub(pat, lambda m: m.group(1) + esc(title) + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + page_url + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + page_url + m.group(2), s, count=1)
    hl = (f'<link rel="alternate" hreflang="tr" href="{alt_tr}"><link rel="alternate" hreflang="en" href="{alt_en}">'
          f'<link rel="alternate" hreflang="x-default" href="{alt_tr}">')
    s = s.replace("</head>", hl + "</head>", 1)
    return s


def set_lang_switch(s, lang, target):
    """Üstteki dil düğmeleri: TR sayfada en/faq.html -> EN karşılığı; EN sayfada ../sss.html -> TR karşılığı."""
    if lang == "tr":
        return s.replace('href="en/faq.html"', f'href="en/{target}"')
    return s.replace('href="../sss.html"', f'href="../{target}"')


def li_or_p(items):
    out = []
    for it in items:
        if isinstance(it, list):
            out.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in it) + "</ul>")
        else:
            out.append(f"<p>{esc(it)}</p>")
    return "".join(out)


def related_list(lang, current_id=None):
    """Diğer rehberlere bağlantı listesi."""
    items = []
    for g in GUIDES:
        if g["id"] == current_id:
            continue
        items.append(f'<li><a href="{g[lang + "_slug"]}">{esc(g[lang]["crumb"] if lang=="tr" else g[lang]["h1"])}</a></li>')
    return "".join(items)


def faq_html(g, lang):
    h = "Sık Sorulanlar" if lang == "tr" else "Frequently Asked"
    items = "".join(f'<details class="faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in g[lang]["faq"])
    return f'<h2>{h}</h2><div class="faq-list">{items}</div>'


def jsonld_guide(g, lang):
    d = g[lang]
    page = url(lang, g[lang + "_slug"])
    hub_url = url(lang, HUB[lang]["slug"])
    home = SITE if lang == "tr" else SITE + "en/"
    graph = [
        {"@type": "Article", "headline": d["h1"], "description": d["desc"], "inLanguage": "tr-TR" if lang == "tr" else "en",
         "datePublished": DATE, "dateModified": DATE, "mainEntityOfPage": page, "url": page,
         "image": SITE + "assets/images/social/argent-social-share.jpg",
         "author": {"@id": BIZ_ID}, "publisher": {"@id": BIZ_ID}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana Sayfa" if lang == "tr" else "Home", "item": home},
            {"@type": "ListItem", "position": 2, "name": HUB[lang]["crumb"], "item": hub_url},
            {"@type": "ListItem", "position": 3, "name": d["crumb"], "item": page}]},
    ]
    return ('<script type="application/ld+json" data-guide-ld>'
            + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")) + "</script>")


def jsonld_hub(lang):
    h = HUB[lang]
    page = url(lang, h["slug"])
    home = SITE if lang == "tr" else SITE + "en/"
    graph = [
        {"@type": "CollectionPage", "name": h["h1"], "description": h["desc"], "url": page,
         "inLanguage": "tr-TR" if lang == "tr" else "en", "isPartOf": {"@id": SITE + "#website"},
         "about": {"@id": BIZ_ID},
         "hasPart": [{"@type": "Article", "headline": g[lang]["h1"], "url": url(lang, g[lang + "_slug"])} for g in GUIDES]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana Sayfa" if lang == "tr" else "Home", "item": home},
            {"@type": "ListItem", "position": 2, "name": h["crumb"], "item": page}]},
    ]
    return ('<script type="application/ld+json" data-guide-ld>'
            + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")) + "</script>")


def build_main_guide(g, lang):
    d = g[lang]
    tr = lang == "tr"
    body = "".join(f"<h2>{esc(h)}</h2>{li_or_p(items)}" for h, items in d["sections"])
    cta_label = "Teklif Alın" if tr else "Get a Quote"
    contact = "iletisim.html" if tr else "contact.html"
    hub = HUB[lang]["slug"]
    wa = ("https://wa.me/905425135777?text=Merhaba%2C%20web%20sitenizden%20ula%C5%9F%C4%B1yorum.%20Bilgi%20almak%20istiyorum."
          if tr else "https://wa.me/905425135777?text=Hello%2C%20I%27m%20reaching%20out%20from%20your%20website.%20I%27d%20like%20some%20information.")
    wa_label = "WhatsApp’tan Sorun" if tr else "Ask on WhatsApp"
    more = "Diğer Rehberler" if tr else "More Guides"
    all_g = "Tüm rehberler" if tr else "All guides"
    return (f'<main><section class="legal-page faq-page guide-page"><div class="container">'
            f'<span class="eyebrow">{HUB[lang]["eyebrow"]}</span><h1>{esc(d["h1"])}</h1>'
            f'<p class="faq-lead guide-lead">{esc(d["lead"])}</p>'
            f'{body}{faq_html(g, lang)}'
            f'<div class="faq-cta"><a class="btn" href="{contact}">{cta_label}</a>'
            f'<a class="btn btn--outline hide-mobile" href="{wa}" target="_blank" rel="noopener noreferrer">{wa_label}</a></div>'
            f'<div class="guide-more"><h2>{more}</h2><ul>{related_list(lang, g["id"])}'
            f'<li><a href="{d["cta_href"]}">{esc(d["cta_text"])}</a></li><li><a href="{hub}">{all_g}</a></li></ul></div>'
            f'</div></section></main>')


def build_main_hub(lang):
    h = HUB[lang]
    cards = "".join(
        f'<li><a href="{g[lang + "_slug"]}"><strong>{esc(g[lang]["h1"])}</strong><span>{esc(g[lang]["lead"].split(": ", 1)[-1] if lang=="tr" else g[lang]["lead"].split(": ", 1)[-1])}</span></a></li>'
        for g in GUIDES)
    return (f'<main><section class="legal-page faq-page guide-page"><div class="container">'
            f'<span class="eyebrow">{h["eyebrow"]}</span><h1>{esc(h["h1"])}</h1><p class="faq-lead">{esc(h["lead"])}</p>'
            f'<ul class="guide-list">{cards}</ul></div></section></main>')


def render(lang, main, title, desc, page_url, alt_tr, alt_en, target_other, ld):
    s = template(lang)
    s = set_meta(s, title, desc, page_url, lang, alt_tr, alt_en)
    s = set_lang_switch(s, lang, target_other)
    s = re.sub(r"<main>.*?</main>", lambda m: main, s, count=1, flags=re.S)
    s = s.replace("</head>", ld + "</head>", 1)
    return s


# ---------------------------------------------------------------- mevcut sayfalara ekleme
def footer_link(s, lang):
    if lang == "tr":
        s = s.replace('<a href="rehber.html">Rehber</a>', "")
        return s.replace('<a href="sss.html">Sıkça Sorulan Sorular</a>', '<a href="sss.html">Sıkça Sorulan Sorular</a><a href="rehber.html">Rehber</a>', 1)
    s = re.sub(r'<a href="(?:rehber|guides)\.html">(?:Rehber|Guides)</a>', "", s)
    return s.replace('<a href="faq.html">Frequently Asked Questions</a>', '<a href="faq.html">Frequently Asked Questions</a><a href="guides.html">Guides</a>', 1)


def related_block(page, lang):
    ids = list(GUIDES) if page == "sss.html" else [g for g in GUIDES if page in g["related_pages"]]
    if not ids:
        return ""
    tr = lang == "tr"
    title = "İlgili Rehberler" if tr else "Related Guides"
    lis = "".join(f'<li><a href="{g[lang + "_slug"]}">{esc(g[lang]["h1"])}</a></li>' for g in ids)
    lis += f'<li><a href="{HUB[lang]["slug"]}">{"Tüm rehberler" if tr else "All guides"}</a></li>'
    return f'<!--GUIDES-START--><section class="related-guides"><div class="container"><h2>{title}</h2><ul>{lis}</ul></div></section><!--GUIDES-END-->'


def patch_existing(f, lang, page):
    s = read(f)
    orig = s
    s = MARK_RE.sub("", s)
    s = footer_link(s, lang)
    blk = related_block(page, lang)
    if blk:
        s = s.replace('<footer class="site-footer">', blk + '<footer class="site-footer">', 1)
    if s != orig:
        write(f, s)
        return True
    return False


def main():
    changed = []
    # --- hub + rehberler
    for lang in ("tr", "en"):
        pre = "en/" if lang == "en" else ""
        h = HUB[lang]
        write(pre + h["slug"], render(
            lang, build_main_hub(lang), h["title"], h["desc"], url(lang, h["slug"]),
            url("tr", HUB["tr"]["slug"]), url("en", HUB["en"]["slug"]),
            HUB["en" if lang == "tr" else "tr"]["slug"], jsonld_hub(lang)))
        for g in GUIDES:
            d = g[lang]
            write(pre + g[lang + "_slug"], render(
                lang, build_main_guide(g, lang), d["title"], d["desc"], url(lang, g[lang + "_slug"]),
                url("tr", g["tr_slug"]), url("en", g["en_slug"]),
                g["en_slug" if lang == "tr" else "tr_slug"], jsonld_guide(g, lang)))
    # --- mevcut sayfalar
    tr_pages = [f for f in os.listdir(ROOT) if f.endswith(".html")]
    skip = {"404.html", "taslak-stok.html", "taslak-referans.html", "taslak-urunler.html", "stoklu-urunler.html",
            "uretim.html", "is-elbiseleri.html", "kurumsal-katalog.html"}
    guide_files_tr = {HUB["tr"]["slug"]} | {g["tr_slug"] for g in GUIDES}
    guide_files_en = {HUB["en"]["slug"]} | {g["en_slug"] for g in GUIDES}
    for f in sorted(tr_pages):
        if f in skip:
            continue
        if f in guide_files_tr:
            s = read(f)
            n = footer_link(s, "tr")
            if n != s:
                write(f, n)
            continue
        if patch_existing(f, "tr", f):
            changed.append(f)
    # EN: TR sayfasının EN karşılığına göre ilgili rehber bloğu
    tr2en = {"urunler.html": "products.html", "hizmetler.html": "services.html", "ozel-uretim.html": "private-label.html",
             "personel-kiyafetleri.html": "workwear.html", "sss.html": "faq.html", "hakkimizda.html": "about.html",
             "iletisim.html": "contact.html", "index.html": "index.html", "kvkk.html": "privacy.html"}
    en_to_tr = {v: k for k, v in tr2en.items()}
    for f in sorted(os.listdir(os.path.join(ROOT, "en"))):
        if not f.endswith(".html"):
            continue
        if f in guide_files_en:
            s = read("en/" + f)
            n = footer_link(s, "en")
            if n != s:
                write("en/" + f, n)
            continue
        if f not in en_to_tr:
            continue
        if patch_existing("en/" + f, "en", en_to_tr[f]):
            changed.append("en/" + f)
    print("Rehber sayfaları yazıldı; güncellenen sayfalar:", *changed, sep="\n  ")


if __name__ == "__main__":
    main()
