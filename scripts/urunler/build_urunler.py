"""Ürünler sayfası tek katalog: data/urunler.json (+ stok bilgisi data/stok.json) -> urunler.html ve en/products.html

Stok bilgisi build_stock.normalize() ile okunur; stok ürününün "model" alanı ürün id'siyle eşleşir.
Renk fotoğrafı varsa (katalog/polo-<renk>.webp, katalog/sy-<renk>.webp, products/hoodie/hoodie-<renk>.webp) o renk seçilince gösterilir.
Kullanım: python3 scripts/urunler/build_urunler.py   (make_en -> build_katalog.inject_en de bunu çağırır)
"""
import html, io, json, os, re, sys, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "stock"))
import build_stock  # noqa: E402

E = lambda s: html.escape(str(s), quote=True)
M1, M2 = "<!-- URUN-KATALOG-BASLANGIC -->", "<!-- URUN-KATALOG-BITIS -->"
PAGES = {"tr": ("urunler.html", ""), "en": ("en/products.html", "../")}
COLOR_IMG = {"polo-yaka": "assets/images/katalog/polo-{k}.webp", "sifir-yaka": "assets/images/katalog/sy-{k}.webp",
             "hoodie": "assets/images/products/hoodie/hoodie-{k}.webp",
             "ah-101": "assets/images/products/ah-101/ah-101-{k}.webp",
             "ah-102": "assets/images/products/ah-102/ah-102-{k}.webp",
             "as-101": "assets/images/products/as-101/as-101-{k}.webp",
             "as-102": "assets/images/products/as-102/as-102-{k}.webp"}
# "stock", "fast" ve status["stokta"] boşsa sitede stok ibaresi gösterilmez (şu an stok satışı yok).
UI = {
    "tr": {"all": "Tümü", "cats": "Kategoriler", "open": "{p} detayını aç", "close": "Kapat", "stock": "", "colours": "{n} renk",
           "colour": "Renk", "share": "Paylaş", "copied": "Bağlantı kopyalandı", "status": {"stokta": "", "az": "Az kaldı", "tukendi": "Tükendi"},
           "series": "Seri", "pcs": "{n} adet", "min": "En az {s} seri veya {p} adet", "min_pcs": "En az {p} adet", "fast": "",
           "wa_stock": "Fiyat ve Sipariş İçin WhatsApp’tan Yazın", "wa_quote": "WhatsApp’tan Teklif İsteyin", "form": "Teklif formunu doldurun",
           "msg_stock": "Merhaba, \"{p}\" ürününü {c} renginde almak istiyorum. Fiyat bilgisi alabilir miyim?",
           "msg_quote": "Merhaba, \"{p}\" için teklif almak istiyorum."},
    "en": {"all": "All", "cats": "Categories", "open": "Open {p} details", "close": "Close", "stock": "", "colours": "{n} colours",
           "colour": "Colour", "share": "Share", "copied": "Link copied", "status": {"stokta": "", "az": "Low stock", "tukendi": "Sold out"},
           "series": "Pack", "pcs": "{n} pcs", "min": "Minimum {s} pack or {p} pieces", "min_pcs": "Minimum {p} pieces", "fast": "",
           "wa_stock": "Message Us on WhatsApp for Price & Order", "wa_quote": "Request a Quote on WhatsApp", "form": "Fill in the quote form",
           "msg_stock": "Hello, I'd like to buy the \"{p}\" in {c}. Could you share the price?",
           "msg_quote": "Hello, I'd like a quote for \"{p}\"."},
}
COLOR_THUMBS = {
    "polo-yaka": ["assets/images/katalog/polo-{k}.webp", "assets/images/katalog/polo-detay-1-{k}.webp", "assets/images/katalog/polo-detay-2-{k}.webp", "assets/images/katalog/polo-detay-3-{k}.webp"],
    "sifir-yaka": ["assets/images/katalog/sy-{k}.webp", "assets/images/katalog/sy-detay-1-{k}.webp", "assets/images/katalog/sy-detay-2-{k}.webp", "assets/images/katalog/sy-detay-3-{k}.webp"],
    "ah-101": [], "ah-102": [], "as-101": [], "as-102": [],
    "hoodie": ["assets/images/products/hoodie/hoodie-{k}.webp", "assets/images/products/hoodie/hoodie-detail-1-{k}.webp", "assets/images/products/hoodie/hoodie-detail-2-{k}.webp", "assets/images/products/hoodie/hoodie-back-{k}.webp"],
}
KEYS = {"siyah": "siyah", "beyaz": "beyaz", "lacivert": "lacivert", "gri": "gri", "antrasit": "antrasit", "kirmizi": "kirmizi",
        "bordo": "bordo", "saks": "saks", "saksmavisi": "saks", "bebemavisi": "bebe", "bebe": "bebe", "haki": "haki",
        "grimelanj": "gri-melanj", "bej": "bej", "yesil": "yesil", "koyusaks": "koyu-saks", "krempemberibana": "krem",
        "camyesili": "cam-yesili", "hardal": "hardal",
        "krem": "krem", "camel": "camel", "kahverengi": "kahverengi",
        "mor": "mor", "taspemberibana": "tas", "tas": "tas"}


def key(name):
    s = unicodedata.normalize("NFKD", name.lower().replace("ı", "i")).encode("ascii", "ignore").decode()
    return KEYS.get(re.sub(r"[^a-z]", "", s), "")


def L(o, k, lang):
    return (o.get(k + "_en") or o.get(k, "")) if lang == "en" else o.get(k, "")


def load():
    d = json.load(open(f"{ROOT}/data/urunler.json", encoding="utf8"))
    st = build_stock.normalize(json.load(open(f"{ROOT}/data/stok.json", encoding="utf8")))
    stock = {p["model"]: p for p in st["products"]}
    return d, stock


def color_img(pid, name):
    pat = COLOR_IMG.get(pid); k = key(name)
    if pat and k and os.path.exists(f"{ROOT}/{pat.format(k=k)}"):
        return pat.format(k=k)
    return ""


def color_thumbs(pid, name):
    """Rengin kendi fotoğrafları (ön + detaylar). Renge özel dosya yoksa katalogdaki temel detaya düşer."""
    k = key(name); out = []
    for pat in COLOR_THUMBS.get(pid, []):
        f = pat.format(k=k)
        if not os.path.exists(f"{ROOT}/{f}"):
            f = re.sub(r"-" + k + r"\.webp$", ".webp", f)
        if k and os.path.exists(f"{ROOT}/{f}"):
            out.append(f)
    return out


SITE = "https://argenttekstil.com"


def slug(name):
    s = unicodedata.normalize("NFKD", name.lower().replace("ı", "i")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def share_list():
    """Her ürün + renk için paylaşım kaydı: (dosya adı, ürün, renk ya da None, renk sırası, fotoğraf)."""
    d, stock = load(); out = []; used = set()
    for p in d["urunler"]:
        base = p["gorseller"][0]["src"] if p["gorseller"] else ""
        cols = stock.get(p["id"], {}).get("colors", [])
        for i, c in enumerate(cols or [None]):
            name = f"{p['id']}-{slug(c['name'])}" if c else p["id"]
            while name in used: name += "-2"
            used.add(name)
            img = (color_img(p["id"], c["name"]) if c else "") or base
            out.append((name, p, c, i, img))
    return out


def write_if_changed(path, data):
    if os.path.exists(path) and open(path, "rb").read() == data: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(data)


def share_image(src):
    """WhatsApp önizlemesi için kare JPEG (webp her uygulamada görünmüyor)."""
    from PIL import Image
    im = Image.open(f"{ROOT}/{src}").convert("RGBA")
    im.thumbnail((1080, 1080), Image.LANCZOS)
    if max(im.size) < 1080:
        k = 1080 / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    bg = Image.new("RGBA", (1200, 1200), "#f4f0ea")
    bg.alpha_composite(im, ((1200 - im.width) // 2, (1200 - im.height) // 2))
    buf = io.BytesIO(); bg.convert("RGB").save(buf, "JPEG", quality=85)
    return buf.getvalue()


def write_shares():
    """p/ ve en/p/ altında önizleme sayfaları; açan kişi ürün penceresine yönlendirilir."""
    keep = set()
    for name, p, c, i, src in share_list():
        if not src: continue
        jpg = f"assets/images/share/{name}.jpg"
        write_if_changed(f"{ROOT}/{jpg}", share_image(src)); keep.add(jpg)
        for lang, folder in (("tr", "p"), ("en", "en/p")):
            title = L(p, "ad", lang) + (f" – {L(c, 'name', lang)}" if c else "")
            target = "../" + os.path.basename(PAGES[lang][0]) + f"#urun={p['id']}" + (f"&renk={i + 1}" if c else "")
            desc = "Argent Tekstil · Fiyat ve sipariş için WhatsApp’tan yazın." if lang == "tr" else "Argent Tekstil · Message us on WhatsApp for price and order."
            go = "Ürünü aç" if lang == "tr" else "View product"
            url = f"{SITE}/{folder}/{name}.html"
            page = (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                    f'<title>{E(title)} | Argent Tekstil</title><meta name="robots" content="noindex">'
                    f'<meta property="og:type" content="website"><meta property="og:site_name" content="Argent Tekstil">'
                    f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
                    f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{jpg}">'
                    f'<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="1200">'
                    f'<script>location.replace({json.dumps(target)})</script></head>'
                    f'<body><p><a href="{E(target)}">{go}: {E(title)}</a></p></body></html>\n')
            write_if_changed(f"{ROOT}/{folder}/{name}.html", page.encode("utf8")); keep.add(f"{folder}/{name}.html")
    # Kaldırılan renk/ürünlerin eski dosyalarını temizle
    for folder in ("p", "en/p", "assets/images/share"):
        if not os.path.isdir(f"{ROOT}/{folder}"): continue
        for f in os.listdir(f"{ROOT}/{folder}"):
            if f"{folder}/{f}" not in keep: os.remove(f"{ROOT}/{folder}/{f}")


def block(lang):
    d, stock = load()
    u = UI[lang]; pre = PAGES[lang][1]
    gn = {g["id"]: L(g, "ad", lang) for g in d["gruplar"]}
    tabs = f'<button class="kc-tab is-active" type="button" data-cat="all">{u["all"]}</button>' + "".join(
        f'<button class="kc-tab" type="button" data-cat="{E(g["id"])}">{E(gn[g["id"]])}</button>' for g in d["gruplar"])
    cards, data = "", {}
    shares = {(p["id"], i): f"p/{n}.html" for n, p, c, i, src in share_list() if src}
    for p in d["urunler"]:
        name = L(p, "ad", lang); s = stock.get(p["id"])
        imgs = [{"src": pre + g["src"], "alt": L(g, "alt", lang)} for g in p["gorseller"]]
        item = {"ad": name, "cat": gn[p["grup"]], "aciklama": L(p, "aciklama", lang),
                "oz": [[L(o, "ad", lang), L(o, "deger", lang)] for o in p["ozellikler"]], "not": L(p, "not", lang),
                "imgs": imgs, "form": ("contact.html" if lang == "en" else "iletisim.html") + f"?urun={p['id']}#teklif"}
        cover = imgs[0]["src"] if imgs else ""
        meta = ""
        if s:
            cols = [c for c in s["colors"]]
            item["stok"] = {"sid": s["id"], "seri": " ".join(f"{z}{s['series'].get(z, 0)}" for z in s["sizes"]), "adet": sum(s["series"].values()),
                            "minS": s["min_series"] if s["sell_series"] else 0, "minP": s["min_pieces"] if s["sell_pieces"] else 0,
                            "renk": [{"ad": L(c, "name", lang), "hex": c["hex"], "durum": c.get("status", "stokta"),
                                      "img": (pre + color_img(p["id"], c["name"])) if color_img(p["id"], c["name"]) else "",
                                      "th": [pre + f for f in color_thumbs(p["id"], c["name"])]} for c in cols]}
            first = next((c for c in item["stok"]["renk"] if c["img"]), None)
            if first: cover = first["img"]
            dots = "".join(f'<span class="kc-dot" style="--c:{E(c["hex"])}" title="{E(L(c, "name", lang))}"></span>' for c in cols[:8])
            meta = f'<span class="kc-card__meta"><span class="kc-dots">{dots}</span><span class="kc-count">{E(u["colours"].format(n=len(cols)))}</span></span>'
        badge = f'<span class="uk-badge">{u["stock"]}</span>' if s and u["stock"] else ""
        cards += (f'<article class="kc-card uk-card" data-cat="{E(p["grup"])}" data-id="{E(p["id"])}" id="{E(p["id"])}">'
                  f'<button class="kc-card__btn" type="button" aria-label="{E(u["open"].format(p=name))}">'
                  f'<span class="kc-card__media">{badge}<img src="{E(cover)}" alt="{E(name)}" width="600" height="720" loading="lazy" decoding="async"></span>'
                  f'<span class="kc-card__body"><span class="kc-card__cat">{E(gn[p["grup"]])}</span><span class="kc-card__name">{E(name)}</span>{meta}</span></button></article>')
        item["pay"] = shares.get((p["id"], 0), "")
        if s:
            for i, r in enumerate(item["stok"]["renk"]): r["pay"] = shares.get((p["id"], i), "")
        data[p["id"]] = item
    ui = {k: u[k] for k in ("stock", "colour", "series", "pcs", "min", "min_pcs", "fast", "wa_stock", "wa_quote", "form", "msg_stock", "msg_quote", "share", "copied", "status")}
    dlg = (f'<dialog class="kc-dialog uk-dialog" id="uk-dialog" aria-labelledby="uk-d-name">'
           f'<button class="kc-dialog__close" type="button" aria-label="{u["close"]}">×</button>'
           f'<button class="uk-share" type="button"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg><span aria-live="polite">{u["share"]}</span></button><div class="kc-dialog__grid">'
           f'<div class="kc-dialog__media"><img id="uk-d-img" src="" alt="" width="600" height="720"><div class="kc-details"><div class="kc-details__row" id="uk-d-thumbs"></div></div></div>'
           f'<div class="kc-dialog__body"><span class="kc-card__cat" id="uk-d-cat"></span><h2 id="uk-d-name"></h2><p id="uk-d-desc"></p>'
           f'<div id="uk-d-stock" hidden><p class="kc-d-label">{u["colour"]}: <b id="uk-d-vname"></b> <span class="uk-status" id="uk-d-vstat"></span></p>'
           f'<div class="kc-variants" id="uk-d-variants"></div><ul class="uk-stockinfo" id="uk-d-sinfo"></ul></div>'
           f'<dl class="uk-specs" id="uk-d-specs"></dl><p class="uk-note" id="uk-d-note"></p>'
           f'<a class="btn kg-btn kc-d-wa" id="uk-d-wa" href="#" target="_blank" rel="noopener noreferrer"></a>'
           f'</div></div></dialog>')
    js = json.dumps({"ui": ui, "p": data}, ensure_ascii=False).replace("</", "<\\/")
    return (f'{M1}<span id="hazir-stok"></span><div class="uk-catalog" id="urun-katalog"><div class="kc-tabs" role="tablist" aria-label="{u["cats"]}">{tabs}</div>'
            f'<div class="kc-grid">{cards}</div>{dlg}<script type="application/json" id="uk-data">{js}</script></div>{M2}')


def inject(lang):
    path = f"{ROOT}/{PAGES[lang][0]}"
    if not os.path.exists(path): return
    s = open(path, encoding="utf8").read()
    if M1 not in s: return
    s = re.sub(re.escape(M1) + r".*?" + re.escape(M2), lambda m: block(lang), s, flags=re.S)
    open(path, "w", encoding="utf8").write(s)


def inject_all():
    inject("tr"); inject("en")
    write_shares()


if __name__ == "__main__":
    inject_all()
    print("ürün kataloğu yazıldı")
