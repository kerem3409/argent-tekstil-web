import re, json, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from en_dict import T

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://argenttekstil.com/"
SLUG = {
    "index.html": "index.html",
    "hakkimizda.html": "about.html",
    "urunler.html": "products.html",
    "hizmetler.html": "services.html",
    "ozel-uretim.html": "private-label.html",
    "personel-kiyafetleri.html": "workwear.html",
    "iletisim.html": "contact.html",
    "sss.html": "faq.html",
    "kvkk.html": "privacy.html",
}
ATTRS = "alt|title|placeholder|aria-label|content|data-image-alt"
missing = set()

def tr_text(s):
    key = " ".join(s.split())
    if not key or not re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", key):
        return s
    if key in T:
        lead = s[: len(s) - len(s.lstrip())]
        trail = s[len(s.rstrip()):]
        return lead + T[key] + trail
    missing.add(key)
    return s

def translate_html(s):
    # protect scripts/styles
    blocks = []
    def keep(m):
        blocks.append(m.group(0)); return f"\x00{len(blocks)-1}\x00"
    s = re.sub(r"<!-- KATALOG-(PENCERE-)?BASLANGIC -->.*?<!-- KATALOG-(PENCERE-)?BITIS -->", keep, s, flags=re.S)  # build_katalog doldurur
    s = re.sub(r"<!-- ONE-CIKAN-BASLANGIC -->.*?<!-- ONE-CIKAN-BITIS -->", keep, s, flags=re.S)  # build_katalog doldurur
    s = re.sub(r"<!-- URUN-KATALOG-BASLANGIC -->.*?<!-- URUN-KATALOG-BITIS -->", keep, s, flags=re.S)  # build_urunler doldurur
    s = re.sub(r"<(script|style)\b.*?</\1>", keep, s, flags=re.S)
    s = re.sub(r"<!--.*?-->", keep, s, flags=re.S)
    # attributes
    def attr(m):
        name, val = m.group(1), html.unescape(m.group(2))
        if val.startswith("http") or re.fullmatch(r"[\w\-./:#?=&%]+", val):
            return m.group(0)
        key = " ".join(val.split())
        if key in T:
            return f'{name}="{html.escape(T[key], quote=True)}"'
        if re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", key) and "width=" not in key:
            missing.add(key)
        return m.group(0)
    s = re.sub(rf'\b({ATTRS})="([^"]*)"', attr, s)
    # text nodes
    def text(m):
        raw = m.group(1)
        un = html.unescape(raw)
        out = tr_text(un)
        if out == un:
            return ">" + raw + "<"
        return ">" + html.escape(out, quote=False) + "<"
    s = re.sub(r">([^<>\x00]+)<", text, s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: blocks[int(m.group(1))], s)
    return s

def fix_links(s):
    # internal page links
    def href(m):
        url = m.group(2)
        base, frag = (url.split("#", 1) + [""])[:2]
        base_q = base.split("?")[0]
        if base_q in SLUG:
            new = SLUG[base_q] + (base[len(base_q):]) + ("#" + frag if frag else "")
            return f'{m.group(1)}="{new}"'
        return m.group(0)
    s = re.sub(r'\b(href)="([^"]+)"', href, s)
    # relative assets
    s = re.sub(r'\b(href|src)="(assets/|css/|js/|favicon|apple-touch-icon)', r'\1="../\2', s)
    s = re.sub(r'(srcset="[^"]*")', lambda m: re.sub(r'(^srcset="|, )assets/', r'\1../assets/', m.group(1)), s)
    s = s.replace("url(../assets/", "url(../assets/")
    # absolute canonical / og
    for tr, en in SLUG.items():
        s = s.replace(SITE + tr, SITE + "en/" + en)
    s = s.replace('href="' + SITE + '"', 'href="' + SITE + 'en/"')
    s = s.replace('content="' + SITE + '"', 'content="' + SITE + 'en/"')
    return s

def hreflang(tr_file):
    en = SLUG[tr_file]
    tr_url = SITE if tr_file == "index.html" else SITE + tr_file
    en_url = SITE + "en/" if en == "index.html" else SITE + "en/" + en
    return (f'<link rel="alternate" hreflang="tr" href="{tr_url}">'
            f'<link rel="alternate" hreflang="en" href="{en_url}">'
            f'<link rel="alternate" hreflang="x-default" href="{tr_url}">')

def lang_link(target_href, label, lang):
    full = "English" if lang == "en" else "Türkçe"
    return f'<a class="lang-switch" href="{target_href}" hreflang="{lang}" lang="{lang}">{label}<span class="lang-full"> · {full}</span></a>'

os.makedirs(f"{ROOT}/en", exist_ok=True)
for tr_file, en_file in SLUG.items():
    src = open(f"{ROOT}/{tr_file}", encoding="utf8").read()
    # ---- TR page: add hreflang + EN switch (idempotent)
    if '<link rel="alternate" hreflang="en"' not in src:
        src = src.replace("</head>", hreflang(tr_file) + "</head>", 1)
    if 'class="lang-switch"' not in src:
        src = src.replace("</nav>", lang_link("en/" + en_file, "EN", "en") + "</nav>", 1)
    open(f"{ROOT}/{tr_file}", "w", encoding="utf8").write(src)

    # ---- EN page
    s = src
    s = s.replace('<html lang="tr"', '<html lang="en"')
    s = s.replace('content="tr_TR"', 'content="en_US"')
    s = translate_html(s)
    s = fix_links(s)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">', "", s)
    s = s.replace("</head>", hreflang(tr_file) + "</head>", 1)
    # language switch back to TR
    s = re.sub(r'<a class="lang-switch"[^>]*>EN(<span class="lang-full">[^<]*</span>)?</a>',
               lang_link("../" + tr_file, "TR", "tr"), s)
    s = re.sub(r'<div class="header-lang"[^>]*>.*?</div>',
               f'<div class="header-lang" role="group" aria-label="Language"><a href="../{tr_file}" hreflang="tr" lang="tr">TR</a><span class="is-current" aria-current="true">EN</span></div>', s, count=1, flags=re.S)
    # numbers
    s = s.replace("<strong>15.000</strong>", "<strong>15,000</strong>")
    s = s.replace("images/home/kategori-kurumsal.webp", "images/home/kategori-kurumsal-en.webp")
    s = s.replace('href="tel:+905425135777">0542 513 57 77</a>', 'href="tel:+905425135777">+90 542 513 57 77</a>')
    # genel WhatsApp hazır mesajları
    s = s.replace("?text=Merhaba%2C%20web%20sitenizden%20ula%C5%9F%C4%B1yorum.%20Kurumsal%20giyim%20hakk%C4%B1nda%20bilgi%20almak%20istiyorum.", "?text=Hello%2C%20I%27m%20reaching%20out%20from%20your%20website.%20I%27d%20like%20some%20information%20about%20corporate%20wear.")
    s = s.replace("?text=Merhaba%2C%20web%20sitenizden%20ula%C5%9F%C4%B1yorum.%20Bilgi%20almak%20istiyorum.", "?text=Hello%2C%20I%27m%20reaching%20out%20from%20your%20website.%20I%27d%20like%20some%20information.")
    # stock WhatsApp prefill
    s = s.replace("?text=Merhaba%2C%20g%C3%BCncel%20stok%20listenizi%20%C3%B6%C4%9Frenmek%20istiyorum.",
                  "?text=Hello%2C%20I%27d%20like%20to%20receive%20your%20current%20stock%20list.")
    # JSON-LD: FAQ
    def ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if d.get("@type") == "FAQPage":
            for q in d["mainEntity"]:
                q["name"] = T.get(q["name"], q["name"])
                q["acceptedAnswer"]["text"] = T.get(q["acceptedAnswer"]["text"], q["acceptedAnswer"]["text"])
        if d.get("@type") == "LocalBusiness":
            d["url"] = SITE + "en/"
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "</script>"
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, s, flags=re.S)
    open(f"{ROOT}/en/{en_file}", "w", encoding="utf8").write(s)

# Kurumsal Giyim kataloğu (EN içerik data/katalog.json'dan)
try:
    sys.path.insert(0, os.path.join(ROOT, "scripts", "katalog"))
    import build_katalog
    build_katalog.inject_en()
except Exception as e:
    print("katalog EN atlandı:", e)

# SEO: kök adresler + yapılandırılmış veri (JSON-LD) + sitemap
try:
    sys.path.insert(0, os.path.join(ROOT, "scripts", "seo"))
    import guides
    guides.main()
    import seo_meta
    seo_meta.main()
except Exception as e:
    print("seo_meta atlandı:", e)

if missing:
    print("MISSING:", *sorted(missing), sep="\n  ")
