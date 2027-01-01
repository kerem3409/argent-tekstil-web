"""Stoklu Ürünler kataloğunu üretir.

Kullanım:
  python3 scripts/stock/build_stock.py            # data/stok.json -> urunler.html (#hazir-stok) + en/products.html
  python3 scripts/stock/build_stock.py --draft    # data/stok-ornek.json -> taslak-stok.html (noindex, linksiz)

Not: scripts/i18n/make_en.py en/products.html dosyasını Türkçe sayfadan yeniden üretir,
bu yüzden bu betik önce make_en.py'yi çalıştırır, sonra katalogu iki dile de yerleştirir.
"""
import urllib.parse, html, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://argenttekstil.com/"
E = lambda s: html.escape(str(s), quote=True)
PRODUCTS_JS_V = 5
START, END = "<!-- STOK-KATALOG-BASLANGIC -->", "<!-- STOK-KATALOG-BITIS -->"
WA = "905425135777"

UI = {
    "tr": {
        "all": "Tümü", "per_piece": "/ adet", "status": {"stokta": "Stokta", "az": "Az kaldı", "tukendi": "Tükendi"},
        "color": "Renk", "sizes": "Bedenler", "series": "1 seri", "pieces": "adet", "fabric": "Kumaş",
        "mode_series": "Seri", "mode_sizes": "Adet (beden bazında)", "qty_series": "Seri adedi",
        "min": "Minimum", "add": "Listeye Ekle", "soldout": "Bu renk tükendi",
        "list_title": "Sipariş Talebi", "ask_price": "Fiyat için sorun", "ask": "WhatsApp’tan Gönder", "sale": "Satış", "sale_series": "Seri (en az {n} seri)", "sale_pieces": "Beden bazında adet (en az {n} adet)", "sizes_hint": "İstediğiniz bedenlerden adet girin. En az toplam {n} adet.", "ask_msg": "Merhaba, stoktaki {p} ({c}) hakkında bilgi almak istiyorum.", "cats": "Ürün kategorileri", "catalog": "Ürünler",
    },
    "en": {
        "all": "All", "per_piece": "/ piece", "status": {"stokta": "In stock", "az": "Low stock", "tukendi": "Sold out"},
        "color": "Colour", "sizes": "Sizes", "series": "1 pack", "pieces": "pcs", "fabric": "Fabric",
        "mode_series": "By pack", "mode_sizes": "By size", "qty_series": "Number of packs",
        "min": "Minimum", "add": "Add to List", "soldout": "This colour is sold out",
        "list_title": "Order Request", "ask_price": "Price on request", "ask": "Send via WhatsApp", "sale": "Sold", "sale_series": "By pack (min. {n} packs)", "sale_pieces": "By size (min. {n} pcs)", "sizes_hint": "Enter quantities for the sizes you need. Minimum {n} pcs in total.", "ask_msg": "Hello, I would like information about {p} ({c}) from your stock.", "cats": "Product categories", "catalog": "Products",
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

def _key(name):
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return re.sub(r"[^a-z]", "", str(name).translate(tr).lower())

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
EXTRA_COLORS = {  # serbest yazılan renk adları için (anahtar: Türkçe karaktersiz, boşluksuz)
    "gri": ("Gri", "Grey", "#9a9b9d"), "acikgri": ("Açık Gri", "Light Grey", "#c9cacc"), "koyugri": ("Koyu Gri", "Dark Grey", "#55575a"),
    "mavi": ("Mavi", "Blue", "#2f6db5"), "acikmavi": ("Açık Mavi", "Light Blue", "#8fbbe6"), "koyumavi": ("Koyu Mavi", "Dark Blue", "#1d3a6b"),
    "turkuaz": ("Turkuaz", "Turquoise", "#2bb3b1"), "petrol": ("Petrol", "Teal", "#1f5e66"), "indigo": ("İndigo", "Indigo", "#3b3f8f"),
    "fume": ("Füme", "Smoke Grey", "#4b4d52"), "vizon": ("Vizon", "Mink", "#9d8a78"), "taba": ("Taba", "Tan", "#a86b3c"),
    "camel": ("Camel", "Camel", "#b98a55"), "krem": ("Krem", "Cream", "#efe6d2"), "tas": ("Taş", "Stone", "#cfc6b4"),
    "hardal": ("Hardal", "Mustard", "#c99a2e"), "limon": ("Limon", "Lime", "#d6e04a"), "fistikyesili": ("Fıstık Yeşili", "Pistachio", "#9cc26b"),
    "nefti": ("Nefti", "Dark Green", "#2f4a35"), "koyuyesil": ("Koyu Yeşil", "Dark Green", "#24563a"), "mint": ("Mint", "Mint", "#9fdcc4"),
    "somon": ("Somon", "Salmon", "#f0907a"), "pudra": ("Pudra", "Powder Pink", "#ecc9c6"), "fusya": ("Fuşya", "Fuchsia", "#c8327d"),
    "murdum": ("Mürdüm", "Plum", "#5a2a4a"), "erguvan": ("Erguvan", "Magenta", "#9b2f6b"), "lacivertmelanj": ("Lacivert Melanj", "Navy Melange", "#3a4560"),
    "antrasitmelanj": ("Antrasit Melanj", "Anthracite Melange", "#4a4b4e"), "kirikbeyaz": ("Kırık Beyaz", "Off White", "#f1eee6"),
    "saks": ("Saks", "Royal Blue", "#2a5fb0"), "saksmavi": ("Saks Mavi", "Royal Blue", "#2a5fb0"), "bebekmavi": ("Bebek Mavi", "Baby Blue", "#a9c9e8"),
    "camyesili": ("Çam Yeşili", "Pine Green", "#2f7a46"), "koyusaks": ("Koyu Saks", "Dark Royal Blue", "#2a5fb0"),
    "krempemberibana": ("Krem – Pembe Ribana", "Cream – Pink Rib", "#efe6d2"), "taspemberibana": ("Taş – Pembe Ribana", "Stone – Pink Rib", "#cfc6b4"),
    "bebemavisi": ("Bebe Mavisi", "Baby Blue", "#a9c9e8"), "bebemavi": ("Bebe Mavi", "Baby Blue", "#a9c9e8"),
}

def color_info(name):
    """Serbest yazılmış renk adı -> (TR ad, EN ad, hex)."""
    k = _key(name)
    for key, val in list(COLORS.items()) + list(EXTRA_COLORS.items()):
        if _key(key) == k or _key(val[0]) == k:
            return (str(name).strip() or val[0], val[1], val[2])
    for key, val in list(EXTRA_COLORS.items()) + list(COLORS.items()):  # "Koyu Lacivert" gibi kısmi eşleşme
        if _key(val[0]) and _key(val[0]) in k:
            return (str(name).strip(), str(name).strip(), val[2])
    return (str(name).strip(), str(name).strip(), "#c9c4b8")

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
        pid = "stok-" + (slug(p["name"]) or "urun")
        while pid in used:
            pid += "-2"
        used.add(pid)
        cat = CATS.get(p.get("category") or "diger", CATS["diger"])
        colors = []
        for c in p.get("colors") or []:
            if c.get("name"):
                tr, en, hx = color_info(c["name"])
            else:  # eski format (listeden seçim)
                key = c.get("color") or "ozel"
                tr, en, hx = COLORS.get(key, (c.get("custom_name") or "Özel renk", c.get("custom_name") or "Custom", "#c9c4b8"))
                if key == "ozel" and c.get("custom_name"):
                    tr, en, hx = color_info(c["custom_name"])
            colors.append({"name": tr, "name_en": en, "hex": hx, "status": c.get("status") or "stokta", "image": optimise(c.get("image"))})
        if not colors:
            print("  ! renk yok, atlandı:", p.get("name")); continue
        st = p.get("sale_type")
        if st not in ("ikisi", "seri", "adet"):  # eski iki düğmeli format
            ss, sp = p.get("sell_series") is not False, p.get("sell_pieces") is not False
            st = "ikisi" if ss == sp else ("seri" if ss else "adet")
        out["products"].append({
            "id": pid, "name": p["name"], "name_en": p.get("name_en") or "", "category": cat[0], "category_en": cat[1], "cat_key": p.get("category") or "diger",
            "price": (p.get("price") or None) if p.get("show_price") is True else None, "description": p.get("description") or "", "description_en": p.get("description_en") or "",
            "fabric": p.get("fabric") or "", "gsm": p.get("gsm") or "", "sizes": sizes, "series": series,
            "min_series": int(p.get("min_series") or 1), "colors": colors,
            "sell_series": st in ("ikisi", "seri"), "sell_pieces": st in ("ikisi", "adet"),
            "min_pieces": int(p.get("min_pieces") or 10),
            "model": p.get("model") or "",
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
        sell_series = p.get("sell_series", True)
        sell_pieces = p.get("sell_pieces", True)
        if not (sell_series or sell_pieces):
            sell_series = True
        payload = {
            "id": p["id"], "name": name, "price": p.get("price"), "sizes": p["sizes"], "series": p["series"],
            "minSeries": p.get("min_series", 1), "minPieces": p.get("min_pieces", 10), "pieces": pieces,
            "colors": [{"name": L(c, "name", lang), "status": c.get("status", "stokta"), "image": prefix + c["image"]} for c in colors],
        }
        sw = "".join(
            f'<button type="button" class="swatch{" is-active" if i == first else ""}{" is-out" if c.get("status") == "tukendi" else ""}" '
            f'data-color="{i}" style="--c:{E(c["hex"])}" title="{E(L(c, "name", lang))}" aria-label="{E(L(c, "name", lang))}: {E(u["status"][c.get("status","stokta")])}" aria-pressed="{"true" if i == first else "false"}"></button>'
            for i, c in enumerate(colors))
        series_txt = " · ".join(f'{s} {p["series"].get(s, 0)}' for s in p["sizes"])
        fab = " · ".join(x for x in [L(p, "fabric", lang), p.get("gsm", "")] if x)
        fabric_row = f'<div><dt>{E(u["fabric"])}</dt><dd>{E(fab)}</dd></div>' if fab else ""
        rows = [fabric_row, f'<div><dt>{E(u["sizes"])}</dt><dd>{E(" · ".join(p["sizes"]))}</dd></div>']
        if sell_series:
            rows.append(f'<div><dt>{E(u["series"])}</dt><dd>{E(series_txt)} = {pieces} {E(u["pieces"])}</dd></div>')
        sales = []
        if sell_series:
            sales.append(u["sale_series"].format(n=p.get("min_series", 1)))
        if sell_pieces:
            sales.append(u["sale_pieces"].format(n=p.get("min_pieces", 10)))
        rows.append(f'<div><dt>{E(u["sale"])}</dt><dd>{E(" · ".join(sales))}</dd></div>')
        price = (f'<p class="stock-card__price"><strong>{E(fmt_price(p["price"], lang))}</strong> {E(u["per_piece"])} <span>{E(note)}</span></p>'
                 if p.get("price") else f'<p class="stock-card__price"><span>{E(u["ask_price"])}</span></p>')
        modes = ""
        if sell_series and sell_pieces:
            modes = (f'<div class="stock-mode" role="radiogroup" aria-label="{E(u["sale"])}"><label><input type="radio" name="mode-{E(p["id"])}" value="series" checked> {E(u["mode_series"])}</label>'
                     f'<label><input type="radio" name="mode-{E(p["id"])}" value="sizes"> {E(u["mode_sizes"])}</label></div>')
        default_mode = "series" if sell_series else "sizes"
        series_panel = (f'<div class="stock-qty" data-panel="series"{"" if default_mode == "series" else " hidden"}><label>{E(u["qty_series"])} <small>({E(u["min"])} {p.get("min_series",1)})</small>'
                        f'<span class="stepper"><button type="button" data-step="-1" aria-label="-">−</button><input type="number" min="0" step="1" inputmode="numeric" value="0" data-series-qty aria-label="{E(u["qty_series"])}">'
                        f'<button type="button" data-step="1" aria-label="+">+</button></span></label></div>') if sell_series else ""
        size_inputs = "".join(f'<label><span>{E(s)}</span><input type="number" min="0" step="1" inputmode="numeric" value="0" data-size="{E(s)}"></label>' for s in p["sizes"])
        sizes_panel = (f'<div class="stock-sizes-wrap" data-panel="sizes"{"" if default_mode == "sizes" else " hidden"}><p class="stock-sizes__hint">{E(u["sizes_hint"].format(n=p.get("min_pieces", 10)))}</p>'
                       f'<div class="stock-sizes">{size_inputs}</div></div>') if sell_pieces else ""
        out.append(f'''<article class="stock-card" id="{E(p["id"])}" data-cat="{E(slug(L(p, "category", lang)))}" data-mode="{default_mode}" data-product='{E(json.dumps(payload, ensure_ascii=False))}'>
<div class="stock-card__media"><img src="{E(prefix + c0["image"])}" alt="{E(name)} – {E(L(c0, "name", lang))}" width="561" height="701" loading="lazy" decoding="async"><span class="stock-status" data-status="{E(c0.get("status","stokta"))}">{E(u["status"][c0.get("status","stokta")])}</span></div>
<div class="stock-card__body">
<p class="stock-card__cat">{E(L(p, "category", lang))}</p>
<h2>{E(name)}</h2>
{price}
{f'<p class="stock-card__desc">{E(desc)}</p>' if desc else ""}
<dl class="stock-card__specs">{"".join(rows)}</dl>
<div class="stock-card__colors"><span>{E(u["color"])}: <strong data-color-name>{E(L(c0, "name", lang))}</strong></span><div class="swatches">{sw}</div></div>
<div class="stock-order">
{modes}{series_panel}{sizes_panel}
<p class="stock-order__sum" data-sum></p>
<button type="button" class="btn stock-ask" data-send>{E(u["ask"])}</button>
</div>
</div>
</article>''')
    out.append("</div></section>")
    smap = {}
    for p in prods:
        if p.get("model"):
            smap.setdefault(p["model"], []).append({"id": p["id"], "name": L(p, "name", lang),
                "colors": [L(c, "name", lang) for c in p["colors"] if c.get("status") != "tukendi"]})
    out.append('<script type="application/json" data-stock-map>' + json.dumps(smap, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    out.append(END)
    return "\n".join(out)

WA_MSG = {"tr": "Merhaba, stoktaki {p} ({c}) ürününden almak istiyorum.",
          "en": "Hello, I would like to order {p} ({c}) from your stock."}

def render_compact(data, lang, prefix):
    """Küçük stok şeridi + ürün penceresi için stok verisi (data-stock-map)."""
    u = UI[lang]
    out = [START, f'<section class="stock-catalog stock-catalog--mini" aria-label="{E(u["catalog"])}"><div class="stock-strip">']
    smap = {}
    for p in data["products"]:
        name = L(p, "name", lang)
        colors = p["colors"]
        avail = [c for c in colors if c.get("status") != "tukendi"] or colors
        c0 = avail[0]
        dots = "".join(f'<span class="stock-mini__dot" style="background:{E(c["hex"])}" title="{E(L(c, "name", lang))}"></span>' for c in avail[:6])
        if p.get("model"):
            href = "#" + p["model"]
        else:
            href = "https://wa.me/" + WA + "?text=" + urllib.parse.quote(WA_MSG[lang].format(p=name, c=L(c0, "name", lang)))
        ext = '' if p.get("model") else ' target="_blank" rel="noopener noreferrer"'
        out.append(f'<a class="stock-mini" id="{E(p["id"])}" href="{E(href)}"{ext} data-model="{E(p.get("model") or "")}">'
                   f'<span class="stock-mini__img"><img src="{E(prefix + c0["image"])}" alt="{E(name)} – {E(L(c0, "name", lang))}" loading="lazy" decoding="async" width="300" height="375"></span>'
                   f'<span class="stock-mini__name">{E(name)}</span><span class="stock-mini__dots">{dots}</span></a>')
        if p.get("model"):
            smap.setdefault(p["model"], []).append({
                "id": p["id"], "name": name, "price": p.get("price"), "sizes": p["sizes"], "series": p["series"],
                "pieces": sum(p["series"].get(x, 0) for x in p["sizes"]),
                "sellSeries": p.get("sell_series", True), "sellPieces": p.get("sell_pieces", True),
                "minSeries": p.get("min_series", 1), "minPieces": p.get("min_pieces", 10),
                "colors": [{"name": L(c, "name", lang), "hex": c["hex"], "status": c.get("status", "stokta")} for c in avail]})
    out.append("</div></section>")
    out.append('<script type="application/json" data-stock-map>' + json.dumps(smap, ensure_ascii=False).replace("</", "<\\/") + "</script>")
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
        if p.get("price"):
            items.append({"@type": "ListItem", "position": i, "item": prod})
        else:
            # Fiyat yayınlanmadığı için Product (offers zorunlu) yerine sade liste öğesi: rich result hatası vermez.
            items.append({"@type": "ListItem", "position": i, "name": prod["name"],
                          "url": prod["url"], "image": prod["image"][0]})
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
        "lead": "Şu an stokta olan ürünlerimiz. Renkleri ve seri bilgisini görmek için ürüne dokunun; fiyat ve sipariş için WhatsApp’tan yazın.",
        "steps": [("Ürünü inceleyin", "Renklere dokunarak fotoğrafları ve stok durumunu görün."),
                  ("Adetleri girin, gönderin", "Seri ya da beden bazında adetleri girin; “WhatsApp’tan Gönder” seçiminizle hazır bir mesaj açar."),
                  ("Hızlıca teslim alın", "Ürünler hazır olduğu için üretim süresi beklemeden siparişinizi hazırlarız.")],
        "how": "Nasıl sipariş verilir?",
    },
    "en": {
        "lead": "Products currently in stock. Tap a product to see colours and pack details; message us on WhatsApp for prices and orders.",
        "steps": [("Browse the product", "Tap the colours to see photos and stock status."),
                  ("Enter quantities and send", "Enter quantities by pack or by size; “Send via WhatsApp” opens a ready message with your selection."),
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
    lt = EMPTY[lang] if empty else LAYOUT_SIMPLE[lang]
    s = re.sub(r'(<p class="faq-lead stock-lead">)[^<]*(</p>)', lambda m: m.group(1) + E(lt["lead"]) + m.group(2), s, count=1)
    s = re.sub(r'<div class="stock-steps">(?:(?!<h2 class="stock-how">).)*?</div>\s*</div>\s*(?=(?:<!--[^>]*-->\s*)?(?:' + re.escape(START) + r'|<div class="stock-grid"))', "", s, count=1, flags=re.S)
    steps = "".join(f'<div><span>0{i}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(lt["steps"], 1))
    block = "" if True else f'<h2 class="stock-how">{E(lt["how"])}</h2><div class="stock-steps">{steps}</div>'
    s = re.sub(r'<h2 class="stock-how">.*?</div></div>', "", s, count=1, flags=re.S)
    s = s.replace(END, END + block, 1)
    return s

GROUP = {"tisort": "tisort", "sweatshirt": "sweatshirt", "alt-giyim": "alt-giyim", "takim": "takimlar", "personel": "personel-kiyafetleri"}
FLAG = {"tr": "Hazır stokta var", "en": "Available from stock"}

def flags(s, data, lang):
    """Ürün grubu başlıklarına 'Hazır stokta var' etiketi ekler/kaldırır."""
    s = re.sub(r'<a class="stock-flag"[^>]*>.*?</a>', "", s)
    keys = {GROUP.get(p.get("cat_key")) for p in (data or {}).get("products", [])} - {None}
    for g in keys:
        s = re.sub(r'(<h2 class="product-catalog-heading" id="' + re.escape(g) + r'-heading">.*?</h2>)',
                   lambda m: m.group(1) + f'<a class="stock-flag" href="#hazir-stok">{E(FLAG[lang])} →</a>', s, count=1, flags=re.S)
    return s

def clear(path, lang, prefix):
    """Ürün yoksa katalogu kaldırır, sayfayı ilk hâline döndürür."""
    s = open(path, encoding="utf8").read()
    s = re.sub(r'<!-- (STOK LİSTESİ|STOCK)[^>]*-->\s*', "", s)
    if START not in s:
        s = re.sub(r'<div class="stock-grid" hidden></div>', START + END, s, count=1)
    s = re.sub(re.escape(START) + r".*?" + re.escape(END), START + END, s, flags=re.S)
    s = relayout(s, lang, empty=True)
    s = flags(s, None, lang)
    s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
    s = re.sub(r'<script src="[^"]*js/stock\.js[^"]*" defer></script>', "", s)
    open(path, "w", encoding="utf8").write(s)

def inject(path, data, lang, prefix, page_url, draft=False):
    s = open(path, encoding="utf8").read()
    block = render_compact(data, lang, prefix)
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, s, flags=re.S)
    else:
        s = re.sub(r'<!-- STOK LİSTESİ[^>]*-->\s*<div class="stock-grid" hidden></div>|<!-- STOCK[^>]*-->\s*<div class="stock-grid" hidden></div>|<div class="stock-grid" hidden></div>',
                   lambda m: block, s, count=1)
        assert START in s, f"katalog yeri bulunamadı: {path}"
    s = relayout(s, lang)
    s = flags(s, data, lang)
    s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
    s = s.replace("</head>", jsonld(data, lang, page_url) + "</head>", 1)
    s = re.sub(r'<script src="[^"]*js/stock\.js[^"]*" defer></script>', "", s)
    if draft:
        if 'name="robots"' not in s:
            s = s.replace("</head>", '<meta name="robots" content="noindex, nofollow"></head>', 1)
        s = re.sub(r'<link rel="canonical"[^>]*>', "", s)
        s = re.sub(r'<link rel="alternate"[^>]*>', "", s)
        s = re.sub(r'<script type="application/ld\+json" data-stock-ld>.*?</script>', "", s, flags=re.S)
        s = s.replace('<main>', '<main><div class="container"><div class="draft-banner">TASLAK ÖNİZLEME · Ürünler, fiyatlar ve stok durumları örnektir. Bu sayfa Google’a kapalıdır.</div></div>', 1)
    open(path, "w", encoding="utf8").write(s)

def main():
    draft = "--draft" in sys.argv
    if draft:
        data = normalize(json.load(open(os.path.join(ROOT, "data", "stok-ornek.json"), encoding="utf8")))
        src = open(os.path.join(ROOT, "urunler.html"), encoding="utf8").read()
        src = re.sub(re.escape(START) + r".*?" + re.escape(END), START + END, src, flags=re.S)
        if "products-compact" not in src:
            src = src.replace('<body class="products-gallery-page">', '<body class="products-gallery-page products-compact">', 1)
        if "js/products.js" not in src:
            src = src.replace("</body>", f'<script src="js/products.js?v={PRODUCTS_JS_V}" defer></script></body>', 1)
        out = os.path.join(ROOT, "taslak-urunler.html")
        open(out, "w", encoding="utf8").write(src)
        inject(out, data, "tr", "", SITE + "taslak-urunler.html", draft=True)
        print("taslak yazıldı:", out)
        return
    data = normalize(json.load(open(os.path.join(ROOT, "data", "stok.json"), encoding="utf8")))
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "i18n", "make_en.py")], check=True, stdout=subprocess.DEVNULL)
    if not data["products"]:
        clear(os.path.join(ROOT, "urunler.html"), "tr", "")
        clear(os.path.join(ROOT, "en", "products.html"), "en", "../")
        print("stokta yayında ürün yok; sayfa bilgi sayfası olarak bırakıldı")
        return
    inject(os.path.join(ROOT, "urunler.html"), data, "tr", "", SITE + "urunler.html")
    inject(os.path.join(ROOT, "en", "products.html"), data, "en", "../", SITE + "en/products.html")
    print("katalog güncellendi:", len(data["products"]), "ürün")

if __name__ == "__main__":
    main()
