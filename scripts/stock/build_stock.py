"""Stoklu Ürünler kataloğunu üretir.

Kullanım:
  python3 scripts/stock/build_stock.py            # data/stok.json -> stoklu-urunler.html + en/stock-products.html
  python3 scripts/stock/build_stock.py --draft    # data/stok-ornek.json -> taslak-stok.html (noindex, linksiz)

Not: scripts/i18n/make_en.py en/stock-products.html dosyasını Türkçe sayfadan yeniden üretir,
bu yüzden bu betik önce make_en.py'yi çalıştırır, sonra katalogu iki dile de yerleştirir.
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://argenttekstil.com/"
E = lambda s: html.escape(str(s), quote=True)
START, END = "<!-- STOK-KATALOG-BASLANGIC -->", "<!-- STOK-KATALOG-BITIS -->"

UI = {
    "tr": {
        "all": "Tümü", "per_piece": "/ adet", "status": {"stokta": "Stokta", "az": "Az kaldı", "tukendi": "Tükendi"},
        "color": "Renk", "sizes": "Bedenler", "series": "1 seri", "pieces": "adet", "fabric": "Kumaş",
        "mode_series": "Seri ile", "mode_sizes": "Beden beden", "qty_series": "Seri adedi",
        "min": "Minimum", "add": "Listeye Ekle", "soldout": "Bu renk tükendi",
        "list_title": "Sipariş Talebi", "cats": "Ürün kategorileri", "catalog": "Stoktaki ürünler",
    },
    "en": {
        "all": "All", "per_piece": "/ piece", "status": {"stokta": "In stock", "az": "Low stock", "tukendi": "Sold out"},
        "color": "Colour", "sizes": "Sizes", "series": "1 pack", "pieces": "pcs", "fabric": "Fabric",
        "mode_series": "By pack", "mode_sizes": "By size", "qty_series": "Number of packs",
        "min": "Minimum", "add": "Add to List", "soldout": "This colour is sold out",
        "list_title": "Order Request", "cats": "Product categories", "catalog": "Products in stock",
    },
}

def fmt_price(v, lang):
    s = f"{v:,.2f}".rstrip("0").rstrip(".")
    return ("₺" + s.replace(",", "X").replace(".", ",").replace("X", ".")) if lang == "tr" else ("TRY " + s)

def slug(s):
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosuCGIOSU-")
    return re.sub(r"[^a-z0-9-]", "", s.translate(tr).lower())

def L(p, key, lang):
    return p.get(f"{key}_en") if lang == "en" and p.get(f"{key}_en") else p.get(key, "")

def render(data, lang, prefix):
    u = UI[lang]
    prods = data["products"]
    cats = []
    for p in prods:
        c = L(p, "category", lang)
        if c not in cats:
            cats.append(c)
    note = data.get("price_note_en" if lang == "en" else "price_note", "")
    out = [START, f'<section class="stock-catalog" aria-label="{E(u["catalog"])}">']
    if len(cats) > 1:
        out.append(f'<nav class="stock-filter" aria-label="{E(u["cats"])}"><button type="button" class="is-active" data-filter="*">{E(u["all"])}</button>'
                   + "".join(f'<button type="button" data-filter="{E(slug(c))}">{E(c)}</button>' for c in cats) + "</nav>")
    out.append('<div class="stock-grid">')
    for p in prods:
        name, desc = L(p, "name", lang), L(p, "description", lang)
        colors = p["colors"]
        first = next((i for i, c in enumerate(colors) if c.get("status") != "tukendi"), 0)
        c0 = colors[first]
        pieces = sum(p["series"].get(s, 0) for s in p["sizes"])
        payload = {
            "id": p["id"], "name": name, "price": p.get("price"), "sizes": p["sizes"], "series": p["series"],
            "min": p.get("min_series", 1), "pieces": pieces,
            "colors": [{"name": L(c, "name", lang), "status": c.get("status", "stokta"), "image": prefix + c["image"]} for c in colors],
        }
        sw = "".join(
            f'<button type="button" class="swatch{" is-active" if i == first else ""}{" is-out" if c.get("status") == "tukendi" else ""}" '
            f'data-color="{i}" style="--c:{E(c["hex"])}" aria-label="{E(L(c, "name", lang))}: {E(u["status"][c.get("status","stokta")])}" aria-pressed="{"true" if i == first else "false"}"></button>'
            for i, c in enumerate(colors))
        size_inputs = "".join(
            f'<label><span>{E(s)}</span><input type="number" min="0" step="1" inputmode="numeric" value="0" data-size="{E(s)}"></label>' for s in p["sizes"])
        series_txt = " · ".join(f'{s} {p["series"].get(s, 0)}' for s in p["sizes"])
        price = f'<p class="stock-card__price"><strong>{E(fmt_price(p["price"], lang))}</strong> {E(u["per_piece"])} <span>{E(note)}</span></p>' if p.get("price") else ""
        out.append(f'''<article class="stock-card" id="{E(p["id"])}" data-cat="{E(slug(L(p, "category", lang)))}" data-product='{E(json.dumps(payload, ensure_ascii=False))}'>
<div class="stock-card__media"><img src="{E(prefix + c0["image"])}" alt="{E(name)} – {E(L(c0, "name", lang))}" width="561" height="701" loading="lazy" decoding="async"><span class="stock-status" data-status="{E(c0.get("status","stokta"))}">{E(u["status"][c0.get("status","stokta")])}</span></div>
<div class="stock-card__body">
<p class="stock-card__cat">{E(L(p, "category", lang))}</p>
<h2>{E(name)}</h2>
{price}
<p class="stock-card__desc">{E(desc)}</p>
<dl class="stock-card__specs"><div><dt>{E(u["fabric"])}</dt><dd>{E(L(p, "fabric", lang))}{(" · " + E(p["gsm"])) if p.get("gsm") else ""}</dd></div><div><dt>{E(u["sizes"])}</dt><dd>{E(" · ".join(p["sizes"]))}</dd></div><div><dt>{E(u["series"])}</dt><dd>{E(series_txt)} = {pieces} {E(u["pieces"])}</dd></div></dl>
<div class="stock-card__colors"><span>{E(u["color"])}: <strong data-color-name>{E(L(c0, "name", lang))}</strong></span><div class="swatches">{sw}</div></div>
<div class="stock-order">
<div class="stock-mode" role="radiogroup"><label><input type="radio" name="mode-{E(p["id"])}" value="series" checked> {E(u["mode_series"])}</label><label><input type="radio" name="mode-{E(p["id"])}" value="sizes"> {E(u["mode_sizes"])}</label></div>
<div class="stock-qty" data-panel="series"><label>{E(u["qty_series"])} <small>({E(u["min"])} {p.get("min_series",1)})</small><span class="stepper"><button type="button" data-step="-1" aria-label="-">−</button><input type="number" min="{p.get("min_series",1)}" step="1" inputmode="numeric" value="{p.get("min_series",1)}" data-series-qty><button type="button" data-step="1" aria-label="+">+</button></span></label></div>
<div class="stock-sizes" data-panel="sizes" hidden>{size_inputs}</div>
<p class="stock-order__sum" data-sum></p>
<button type="button" class="btn stock-add" data-add>{E(u["add"])}</button>
</div>
</div>
</article>''')
    out.append("</div></section>")
    out.append(END)
    return "\n".join(out)

def jsonld(data, lang, page_url):
    items = []
    for i, p in enumerate(data["products"], 1):
        avail = "https://schema.org/InStock" if any(c.get("status") != "tukendi" for c in p["colors"]) else "https://schema.org/OutOfStock"
        prod = {"@type": "Product", "name": L(p, "name", lang), "description": L(p, "description", lang),
                "image": [SITE + c["image"] for c in p["colors"]], "brand": {"@type": "Brand", "name": "Argent Tekstil"},
                "color": ", ".join(L(c, "name", lang) for c in p["colors"]), "size": ", ".join(p["sizes"]),
                "url": f"{page_url}#{p['id']}"}
        if p.get("price"):
            prod["offers"] = {"@type": "Offer", "price": p["price"], "priceCurrency": data.get("currency", "TRY"),
                              "availability": avail, "url": f"{page_url}#{p['id']}",
                              "seller": {"@type": "Organization", "name": "Argent Tekstil"}}
        items.append({"@type": "ListItem", "position": i, "item": prod})
    return '<script type="application/ld+json" data-stock-ld>' + json.dumps(
        {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}, ensure_ascii=False) + "</script>"

LAYOUT = {
    "tr": {
        "lead": "Hazır stoklarımızdaki ürünleri renk ve bedenleriyle inceleyin, istediklerinizi listeye ekleyip bize gönderin. Stok ve teslim bilgisiyle size hemen dönüş yapalım.",
        "steps": [("Ürünü seçin", "Rengi seçin; seri ya da beden bazında adedi belirleyin."),
                  ("Listeye ekleyin", "İstediğiniz kadar ürün ve rengi aynı sipariş talebine ekleyin."),
                  ("Talebinizi gönderin", "Liste WhatsApp veya e-postayla bize ulaşır; stok ve teslim bilgisiyle size dönüş yaparız.")],
        "how": "Nasıl sipariş verilir?",
    },
    "en": {
        "lead": "Browse the products in our ready stock by colour and size, add what you need to your list and send it to us. We’ll get back to you right away with stock and delivery details.",
        "steps": [("Choose a product", "Pick a colour and set the quantity by pack or by size."),
                  ("Add to your list", "Add as many products and colours as you like to one order request."),
                  ("Send your request", "Your list reaches us via WhatsApp or email, and we get back to you with stock and delivery details.")],
        "how": "How to order",
    },
}

def relayout(s, lang):
    lt = LAYOUT[lang]
    s = re.sub(r'(<h1>[^<]*</h1>\s*<p class="faq-lead">)[^<]*(</p>)', lambda m: m.group(1) + E(lt["lead"]) + m.group(2), s, count=1)
    s = re.sub(r'<div class="stock-steps">.*?</div>\s*</div>\s*(?=' + re.escape(START) + r'|<div class="stock-grid")', "", s, count=1, flags=re.S)
    steps = "".join(f'<div><span>0{i}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(lt["steps"], 1))
    block = f'<h2 class="stock-how">{E(lt["how"])}</h2><div class="stock-steps">{steps}</div>'
    s = re.sub(r'<h2 class="stock-how">.*?</div></div>', "", s, count=1, flags=re.S)
    s = s.replace(END, END + block, 1)
    return s

def inject(path, data, lang, prefix, page_url, draft=False):
    s = open(path, encoding="utf8").read()
    block = render(data, lang, prefix)
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, s, flags=re.S)
    else:
        s = re.sub(r'<!-- STOK LİSTESİ[^>]*-->\s*<div class="stock-grid" hidden></div>|<!-- STOCK[^>]*-->\s*<div class="stock-grid" hidden></div>|<div class="stock-grid" hidden></div>',
                   lambda m: block, s, count=1)
        assert START in s, f"katalog yeri bulunamadı: {path}"
    s = relayout(s, lang)
    s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
    s = s.replace("</head>", jsonld(data, lang, page_url) + "</head>", 1)
    if 'src="' + prefix + 'js/stock.js' not in s:
        s = s.replace("</body>", f'<script src="{prefix}js/stock.js?v=2" defer></script></body>', 1)
    if draft:
        if 'name="robots"' not in s:
            s = s.replace("</head>", '<meta name="robots" content="noindex, nofollow"></head>', 1)
        s = re.sub(r'<link rel="canonical"[^>]*>', "", s)
        s = re.sub(r'<link rel="alternate"[^>]*>', "", s)
        s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
        s = s.replace('<section class="legal-page stock-page"><div class="container">', '<section class="legal-page stock-page"><div class="container"><div class="draft-banner">TASLAK ÖNİZLEME · Ürünler, fiyatlar ve stok durumları örnektir. Bu sayfa Google’a kapalıdır.</div>', 1)
    open(path, "w", encoding="utf8").write(s)

def main():
    draft = "--draft" in sys.argv
    if draft:
        data = json.load(open(os.path.join(ROOT, "data", "stok-ornek.json"), encoding="utf8"))
        src = open(os.path.join(ROOT, "stoklu-urunler.html"), encoding="utf8").read()
        src = re.sub(re.escape(START) + r".*?" + re.escape(END), '<div class="stock-grid" hidden></div>', src, flags=re.S)
        out = os.path.join(ROOT, "taslak-stok.html")
        open(out, "w", encoding="utf8").write(src)
        inject(out, data, "tr", "", SITE + "taslak-stok.html", draft=True)
        print("taslak yazıldı:", out)
        return
    data = json.load(open(os.path.join(ROOT, "data", "stok.json"), encoding="utf8"))
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "i18n", "make_en.py")], check=True, stdout=subprocess.DEVNULL)
    inject(os.path.join(ROOT, "stoklu-urunler.html"), data, "tr", "", SITE + "stoklu-urunler.html")
    inject(os.path.join(ROOT, "en", "stock-products.html"), data, "en", "../", SITE + "en/stock-products.html")
    print("katalog güncellendi:", len(data["products"]), "ürün")

if __name__ == "__main__":
    main()
