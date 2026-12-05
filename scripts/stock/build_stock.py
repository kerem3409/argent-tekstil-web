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
# Sipariş listesi (sepet): False = her üründe sadece "WhatsApp'tan Sor" butonu. İleride açmak için True yapın.
ORDER_LIST = False
WA = "905425135777"

UI = {
    "tr": {
        "all": "Tümü", "per_piece": "/ adet", "status": {"stokta": "Stokta", "az": "Az kaldı", "tukendi": "Tükendi"},
        "color": "Renk", "sizes": "Bedenler", "series": "1 seri", "pieces": "adet", "fabric": "Kumaş",
        "mode_series": "Seri ile", "mode_sizes": "Beden beden", "qty_series": "Seri adedi",
        "min": "Minimum", "add": "Listeye Ekle", "soldout": "Bu renk tükendi",
        "list_title": "Sipariş Talebi", "ask_price": "Fiyat için sorun", "ask": "WhatsApp’tan Sor", "ask_msg": "Merhaba, stoktaki {p} ({c}) hakkında bilgi almak istiyorum.", "cats": "Ürün kategorileri", "catalog": "Stoktaki ürünler",
    },
    "en": {
        "all": "All", "per_piece": "/ piece", "status": {"stokta": "In stock", "az": "Low stock", "tukendi": "Sold out"},
        "color": "Colour", "sizes": "Sizes", "series": "1 pack", "pieces": "pcs", "fabric": "Fabric",
        "mode_series": "By pack", "mode_sizes": "By size", "qty_series": "Number of packs",
        "min": "Minimum", "add": "Add to List", "soldout": "This colour is sold out",
        "list_title": "Order Request", "ask_price": "Price on request", "ask": "Ask on WhatsApp", "ask_msg": "Hello, I would like information about {p} ({c}) from your stock.", "cats": "Product categories", "catalog": "Products in stock",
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

COLORS = {
    "siyah": ("Siyah", "Black", "#151515"), "beyaz": ("Beyaz", "White", "#f7f7f5"), "ekru": ("Ekru", "Ecru", "#e9e1cf"),
    "lacivert": ("Lacivert", "Navy", "#1f2a44"), "saks": ("Saks Mavisi", "Royal Blue", "#2a5fb0"),
    "bebek-mavisi": ("Bebek Mavisi", "Baby Blue", "#a9c9e8"), "gri-melanj": ("Gri Melanj", "Grey Melange", "#a7a9ac"),
    "antrasit": ("Antrasit", "Anthracite", "#3a3b3d"), "bordo": ("Bordo", "Burgundy", "#6d1f2e"), "kirmizi": ("Kırmızı", "Red", "#c62a2f"),
    "haki": ("Haki", "Khaki", "#8a7f5a"), "zeytin": ("Zeytin Yeşili", "Olive", "#5d6339"), "yesil": ("Yeşil", "Green", "#2f7a46"),
    "bej": ("Bej", "Beige", "#d8c7a8"), "kahverengi": ("Kahverengi", "Brown", "#6b4a33"), "sari": ("Sarı", "Yellow", "#f2c230"),
    "turuncu": ("Turuncu", "Orange", "#e8772e"), "pembe": ("Pembe", "Pink", "#efa7bd"), "lila": ("Lila", "Lilac", "#b9a3d6"),
    "mor": ("Mor", "Purple", "#5c3b8a"),
}
CATS = {"tisort": ("Tişört", "T-Shirts"), "sweatshirt": ("Sweatshirt", "Sweatshirts"), "alt-giyim": ("Alt Giyim", "Bottoms"),
        "takim": ("Takım", "Sets"), "personel": ("Personel Kıyafeti", "Workwear"), "diger": ("Diğer", "Other")}
PLACEHOLDER = "assets/images/products/polo-yaka/polo-front.webp"

def parse_series(txt):
    sizes, series = [], {}
    for tok in re.findall(r"([0-9]*[A-Za-zÇĞİÖŞÜçğıöşü][A-Za-z0-9ÇĞİÖŞÜçğıöşü/.\-]*)\s*[:=x×]?\s*(\d+)", str(txt or "")):
        size, n = tok[0].upper(), int(tok[1])
        if size not in series:
            sizes.append(size)
        series[size] = series.get(size, 0) + n
    return sizes, series

def optimise(img):
    """Yüklenen fotoğrafı 900px genişliğe küçültüp webp olarak kaydeder; site yolunu döndürür."""
    if not img:
        return PLACEHOLDER
    rel = img.lstrip("/")
    src = os.path.join(ROOT, rel)
    if not os.path.exists(src):
        print("  ! fotoğraf bulunamadı:", rel)
        return PLACEHOLDER
    if "/opt/" in rel or (rel.endswith(".webp") and not rel.startswith("assets/images/stok/")):
        return rel
    try:
        from PIL import Image, ImageOps
        try:
            import pillow_heif; pillow_heif.register_heif_opener()
        except Exception:
            pass
        base = re.sub(r"[^a-z0-9-]", "-", os.path.splitext(os.path.basename(rel))[0].lower()).strip("-") or "foto"
        out_rel = f"assets/images/stok/opt/{base}-{int(os.path.getmtime(src))}.webp"
        out = os.path.join(ROOT, out_rel)
        if not os.path.exists(out):
            os.makedirs(os.path.dirname(out), exist_ok=True)
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            if im.width > 900:
                im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
            im.save(out, "WEBP", quality=82, method=6)
        return out_rel
    except Exception as e:
        print("  ! fotoğraf işlenemedi:", rel, e)
        return rel

def normalize(data):
    """Panelin (Pages CMS) kaydettiği formatı katalog formatına çevirir. Eski/örnek format da kabul edilir."""
    out = {"currency": "TRY", "price_note": "KDV hariç", "price_note_en": "excl. VAT", "products": []}
    used = set()
    for p in data.get("products", []) or []:
        if p.get("active") is False or not p.get("name"):
            continue
        if "sizes" in p and isinstance(p.get("series"), dict):
            out["products"].append(p); continue
        sizes, series = parse_series(p.get("series"))
        if not sizes:
            print("  ! seri dağılımı okunamadı:", p.get("name")); continue
        pid = slug(p["name"]) or "urun"
        while pid in used:
            pid += "-2"
        used.add(pid)
        cat = CATS.get(p.get("category") or "diger", CATS["diger"])
        colors = []
        for c in p.get("colors") or []:
            key = c.get("color") or "ozel"
            tr, en, hx = COLORS.get(key, (c.get("custom_name") or "Özel renk", c.get("custom_name") or "Custom", "#c9c4b8"))
            if key == "ozel" and c.get("custom_name"):
                tr = en = c["custom_name"]
            colors.append({"name": tr, "name_en": en, "hex": hx, "status": c.get("status") or "stokta", "image": optimise(c.get("image"))})
        if not colors:
            print("  ! renk yok, atlandı:", p.get("name")); continue
        out["products"].append({
            "id": pid, "name": p["name"], "name_en": p.get("name_en") or "", "category": cat[0], "category_en": cat[1],
            "price": p.get("price") or None, "description": p.get("description") or "", "description_en": p.get("description_en") or "",
            "fabric": p.get("fabric") or "", "gsm": p.get("gsm") or "", "sizes": sizes, "series": series,
            "min_series": int(p.get("min_series") or 1), "colors": colors,
        })
    return out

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
        fab = " · ".join(x for x in [L(p, "fabric", lang), p.get("gsm", "")] if x)
        fabric_row = f'<div><dt>{E(u["fabric"])}</dt><dd>{E(fab)}</dd></div>' if fab else ""
        if ORDER_LIST:
            order = f'''<div class="stock-order">
<div class="stock-mode" role="radiogroup"><label><input type="radio" name="mode-{E(p["id"])}" value="series" checked> {E(u["mode_series"])}</label><label><input type="radio" name="mode-{E(p["id"])}" value="sizes"> {E(u["mode_sizes"])}</label></div>
<div class="stock-qty" data-panel="series"><label>{E(u["qty_series"])} <small>({E(u["min"])} {p.get("min_series",1)})</small><span class="stepper"><button type="button" data-step="-1" aria-label="-">−</button><input type="number" min="{p.get("min_series",1)}" step="1" inputmode="numeric" value="{p.get("min_series",1)}" data-series-qty><button type="button" data-step="1" aria-label="+">+</button></span></label></div>
<div class="stock-sizes" data-panel="sizes" hidden>{size_inputs}</div>
<p class="stock-order__sum" data-sum></p>
<button type="button" class="btn stock-add" data-add>{E(u["add"])}</button>

</div>'''
        else:
            from urllib.parse import quote
            msg = u["ask_msg"].format(p=name, c=L(c0, "name", lang))
            order = (f'<div class="stock-order stock-order--ask"><a class="btn stock-ask" data-ask data-msg="{E(u["ask_msg"])}" '
                     f'href="https://wa.me/{WA}?text={E(quote(msg))}" target="_blank" rel="noopener noreferrer">{E(u["ask"])}</a></div>')
        series_txt = " · ".join(f'{s} {p["series"].get(s, 0)}' for s in p["sizes"])
        price = (f'<p class="stock-card__price"><strong>{E(fmt_price(p["price"], lang))}</strong> {E(u["per_piece"])} <span>{E(note)}</span></p>'
                 if p.get("price") else f'<p class="stock-card__price"><span>{E(u["ask_price"])}</span></p>')
        out.append(f'''<article class="stock-card" id="{E(p["id"])}" data-cat="{E(slug(L(p, "category", lang)))}" data-product='{E(json.dumps(payload, ensure_ascii=False))}'>
<div class="stock-card__media"><img src="{E(prefix + c0["image"])}" alt="{E(name)} – {E(L(c0, "name", lang))}" width="561" height="701" loading="lazy" decoding="async"><span class="stock-status" data-status="{E(c0.get("status","stokta"))}">{E(u["status"][c0.get("status","stokta")])}</span></div>
<div class="stock-card__body">
<p class="stock-card__cat">{E(L(p, "category", lang))}</p>
<h2>{E(name)}</h2>
{price}
<p class="stock-card__desc">{E(desc)}</p>
<dl class="stock-card__specs">{fabric_row}<div><dt>{E(u["sizes"])}</dt><dd>{E(" · ".join(p["sizes"]))}</dd></div><div><dt>{E(u["series"])}</dt><dd>{E(series_txt)} = {pieces} {E(u["pieces"])}</dd></div></dl>
<div class="stock-card__colors"><span>{E(u["color"])}: <strong data-color-name>{E(L(c0, "name", lang))}</strong></span><div class="swatches">{sw}</div></div>
{order}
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

LAYOUT_SIMPLE = {
    "tr": {
        "lead": "Hazır stoklarımızdaki ürünleri renk ve bedenleriyle inceleyin. İlgilendiğiniz ürün için WhatsApp’tan bize yazın; stok, fiyat ve teslim bilgisini hemen iletelim.",
        "steps": [("Ürünü inceleyin", "Renklere dokunarak fotoğrafları ve stok durumunu görün."),
                  ("WhatsApp’tan sorun", "“WhatsApp’tan Sor” butonu seçtiğiniz ürün ve renkle hazır bir mesaj açar."),
                  ("Hızlıca teslim alın", "Ürünler hazır olduğu için üretim süresi beklemeden siparişinizi hazırlarız.")],
        "how": "Nasıl sipariş verilir?",
    },
    "en": {
        "lead": "Browse the products in our ready stock by colour and size. Message us on WhatsApp about the product you’re interested in and we’ll send stock, price and delivery details right away.",
        "steps": [("Browse the product", "Tap the colours to see photos and stock status."),
                  ("Ask on WhatsApp", "The “Ask on WhatsApp” button opens a ready message with the product and colour you picked."),
                  ("Receive it quickly", "Since the products are ready, we prepare your order without production lead time.")],
        "how": "How to order",
    },
}

EMPTY = {
    "tr": {"lead": "Üretim süresini beklemek istemeyen işletmeler ve mağazalar için hazır stoklarımızdan satış yapıyoruz. Stoklarımız sürekli değiştiği için güncel ürün, renk ve beden durumunu size anlık olarak iletiyoruz.",
           "steps": [("Bize yazın", "İhtiyacınız olan ürün grubunu ve yaklaşık adedi WhatsApp’tan veya telefonla iletin."),
                     ("Güncel listeyi alın", "Stokta bulunan ürünleri renk, beden ve adet bilgisiyle size gönderelim."),
                     ("Hızlıca teslim alın", "Ürünler hazır olduğu için üretim süresi beklemeden siparişinizi hazırlayalım.")],
           "how": "Nasıl çalışır?"},
    "en": {"lead": "For businesses and retailers who don’t want to wait for production, we sell from ready stock. As our stock changes constantly, we share the current products, colours and sizes with you directly.",
           "steps": [("Contact us", "Send us the product group you need and the approximate quantity via WhatsApp or phone."),
                     ("Get the current list", "We’ll send you the items in stock with colour, size and quantity details."),
                     ("Receive it quickly", "Since the products are ready, we prepare your order without production lead time.")],
           "how": "How it works"},
}

def relayout(s, lang, empty=False):
    lt = EMPTY[lang] if empty else (LAYOUT if ORDER_LIST else LAYOUT_SIMPLE)[lang]
    s = re.sub(r'(<h1>[^<]*</h1>\s*<p class="faq-lead">)[^<]*(</p>)', lambda m: m.group(1) + E(lt["lead"]) + m.group(2), s, count=1)
    s = re.sub(r'<div class="stock-steps">(?:(?!<h2 class="stock-how">).)*?</div>\s*</div>\s*(?=(?:<!--[^>]*-->\s*)?(?:' + re.escape(START) + r'|<div class="stock-grid"))', "", s, count=1, flags=re.S)
    steps = "".join(f'<div><span>0{i}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(lt["steps"], 1))
    block = f'<h2 class="stock-how">{E(lt["how"])}</h2><div class="stock-steps">{steps}</div>'
    s = re.sub(r'<h2 class="stock-how">.*?</div></div>', "", s, count=1, flags=re.S)
    s = s.replace(END, END + block, 1)
    return s

def clear(path, lang, prefix):
    """Ürün yoksa katalogu kaldırır, sayfayı ilk hâline döndürür."""
    s = open(path, encoding="utf8").read()
    s = re.sub(r'<!-- (STOK LİSTESİ|STOCK)[^>]*-->\s*', "", s)
    if START not in s:
        s = re.sub(r'<div class="stock-grid" hidden></div>', START + END, s, count=1)
    s = re.sub(re.escape(START) + r".*?" + re.escape(END), START + END, s, flags=re.S)
    s = relayout(s, lang, empty=True)
    s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
    s = re.sub(r'<script src="[^"]*js/stock\.js[^"]*" defer></script>', "", s)
    open(path, "w", encoding="utf8").write(s)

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
        s = s.replace("</body>", f'<script src="{prefix}js/stock.js?v=3" defer></script></body>', 1)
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
        data = normalize(json.load(open(os.path.join(ROOT, "data", "stok-ornek.json"), encoding="utf8")))
        src = open(os.path.join(ROOT, "stoklu-urunler.html"), encoding="utf8").read()
        src = re.sub(re.escape(START) + r".*?" + re.escape(END), '<div class="stock-grid" hidden></div>', src, flags=re.S)
        out = os.path.join(ROOT, "taslak-stok.html")
        open(out, "w", encoding="utf8").write(src)
        inject(out, data, "tr", "", SITE + "taslak-stok.html", draft=True)
        print("taslak yazıldı:", out)
        return
    data = normalize(json.load(open(os.path.join(ROOT, "data", "stok.json"), encoding="utf8")))
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "i18n", "make_en.py")], check=True, stdout=subprocess.DEVNULL)
    if not data["products"]:
        clear(os.path.join(ROOT, "stoklu-urunler.html"), "tr", "")
        clear(os.path.join(ROOT, "en", "stock-products.html"), "en", "../")
        print("stokta yayında ürün yok; sayfa bilgi sayfası olarak bırakıldı")
        return
    inject(os.path.join(ROOT, "stoklu-urunler.html"), data, "tr", "", SITE + "stoklu-urunler.html")
    inject(os.path.join(ROOT, "en", "stock-products.html"), data, "en", "../", SITE + "en/stock-products.html")
    print("katalog güncellendi:", len(data["products"]), "ürün")

if __name__ == "__main__":
    main()
