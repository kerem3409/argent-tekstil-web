"""Argent Kurumsal Giyim – Hazır Koleksiyon kataloğunu üretir.

Kullanım:
  python3 scripts/katalog/build_katalog.py           # kurumsal-katalog.html + PDF
Kaynak: data/katalog.json  (tek kaynak; site sayfası ve PDF buradan üretilir)
PDF:    assets/katalog/argent-kurumsal-giyim-katalog.pdf
"""
import html, json, os, re, base64, io, urllib.parse
import segno

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E = lambda s: html.escape(str(s), quote=True)
WA = "905425135777"
PDF_REL = "assets/katalog/argent-kurumsal-giyim-katalog.pdf"
IMG = "assets/images/katalog/{}.webp"
PAGE = "kurumsal-katalog.html"

data = json.load(open(f"{ROOT}/data/katalog.json", encoding="utf8"))
cats = data["kategoriler"]
prods = data["urunler"]
catname = {c["id"]: c["ad"] for c in cats}


def wa(text):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text)


# ---------------------------------------------------------------- site page
def card(p):
    v0 = p["varyantlar"][0]
    dots = "".join(f'<span class="kc-dot" style="--c:{E(v["renk"])}" title="{E(v["ad"])}"></span>' for v in p["varyantlar"])
    n = len(p["varyantlar"])
    count = f'<span class="kc-count">{n} seçenek</span>' if n > 1 else f'<span class="kc-count">{E(v0["ad"])}</span>'
    return (f'<article class="kc-card" data-cat="{E(p["kategori"])}" data-id="{E(p["id"])}">'
            f'<button class="kc-card__btn" type="button" aria-label="{E(p["ad"])} detayını aç">'
            f'<span class="kc-card__media"><img src="{IMG.format(v0["gorsel"])}" alt="{E(p["ad"])}" width="600" height="720" loading="lazy" decoding="async"></span>'
            f'<span class="kc-card__body"><span class="kc-card__cat">{E(catname[p["kategori"]])}</span><span class="kc-card__name">{E(p["ad"])}</span>'
            f'<span class="kc-card__meta"><span class="kc-dots">{dots}</span>{count}</span></span></button></article>')


def site_page():
    shell = open(f"{ROOT}/personel-kiyafetleri.html", encoding="utf8").read()
    head, rest = shell.split('<main class="workwear-page kg-page">', 1)
    _, tail = rest.split("</main>", 1)
    head = re.sub(r"<title>.*?</title>", "<title>Hazır Koleksiyon | Argent Kurumsal Giyim</title>", head)
    head = head.replace("https://argenttekstil.com/personel-kiyafetleri.html", "https://argenttekstil.com/" + PAGE)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\1Argent Kurumsal Giyim hazır koleksiyonu: yelek, softshell, polar ve iş güvenliği ürünleri. Logonuz nakış veya baskıyla, 10 adetten itibaren. PDF kataloğu indirin.', head)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">', "", head)
    head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*', r'\1Yelek, softshell, polar ve iş güvenliği ürünleri; logonuz nakış veya baskıyla. PDF kataloğu indirin.', head)
    head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', r'\1Hazır Koleksiyon | Argent Kurumsal Giyim', head)
    tabs = '<button class="kc-tab is-active" type="button" data-cat="all">Tümü</button>' + "".join(
        f'<button class="kc-tab" type="button" data-cat="{E(c["id"])}">{E(c["ad"])}</button>' for c in cats)
    grid = "".join(card(p) for p in prods)
    pdata = json.dumps({p["id"]: {"ad": p["ad"], "cat": catname[p["kategori"]], "aciklama": p["aciklama"], "kumas": p.get("kumas", ""),
                                 "v": [{"ad": v["ad"], "renk": v["renk"], "img": IMG.format(v["gorsel"])} for v in p["varyantlar"]]} for p in prods},
                       ensure_ascii=False)
    main = f'''<main class="workwear-page kg-page kc-page">
    <section class="kc-hero">
      <div class="container kc-hero__inner">
        <div class="kc-hero__copy reveal">
          <span class="kg-mark">ARGENT <b>KURUMSAL GİYİM</b></span>
          <h1>Hazır Koleksiyon</h1>
          <p class="kc-lead">Stoktan hızlıca teslim edilen yelek, mont, softshell ve polar ürünler. İşinizin koşuluna uygun modeli birlikte seçer, logonuzu nakış ya da baskıyla işleriz.</p>
          <ul class="kc-facts"><li><b>10 adetten</b> itibaren</li><li>Logonuz <b>nakış veya baskıyla</b></li><li>Fiyat <b>teklif üzerinden</b></li></ul>
          <div class="button-row"><a class="btn kg-btn" href="{PDF_REL}" download>Kataloğu İndir (PDF)</a><a class="text-link text-link--arrow" href="personel-kiyafetleri.html">Özel Üretim</a></div>
        </div>
        <p class="kg-says kc-hero__mona reveal"><img src="assets/images/is-elbiseleri/mona-goster.webp" alt="" width="240" height="326" decoding="async"><span>Bir ürüne dokunun; renklerini görün, tek tuşla teklif isteyin.</span></p>
      </div>
    </section>

    <section class="kc-list section" id="koleksiyon">
      <div class="container">
        <div class="kc-tabs" role="tablist" aria-label="Kategoriler">{tabs}</div>
        <div class="kc-grid">{grid}</div>
        <p class="kg-note">Ürün görselleri renk ve model fikri vermek içindir; kumaş ve renk seçeneklerini teklif aşamasında netleştiriyoruz.</p>
      </div>
    </section>

    <section class="kc-custom">
      <div class="container kc-custom__inner">
        <div><span class="eyebrow">ARADIĞINIZ BURADA YOK MU?</span><h2>Size Özel Üretim</h2><p>Kumaşından gramajına, renginden modeline kadar ekibinize özel üretim: 30 adetten itibaren, kendi atölyemizde.</p></div>
        <div class="button-row"><a class="btn kg-btn" href="personel-kiyafetleri.html">Özel Üretimi İnceleyin</a><a class="btn btn--outline kg-btn-ghost" href="https://wa.me/{WA}" target="_blank" rel="noopener noreferrer">WhatsApp’tan Yazın</a></div>
      </div>
    </section>

    <dialog class="kc-dialog" id="kc-dialog" aria-labelledby="kc-d-name">
      <button class="kc-dialog__close" type="button" aria-label="Kapat">×</button>
      <div class="kc-dialog__grid">
        <div class="kc-dialog__media"><img id="kc-d-img" src="" alt="" width="600" height="720"></div>
        <div class="kc-dialog__body">
          <span class="kc-card__cat" id="kc-d-cat"></span>
          <h2 id="kc-d-name"></h2>
          <p id="kc-d-desc"></p>
          <p class="kc-d-fabric" id="kc-d-fabric"></p>
          <p class="kc-d-label">Renk: <b id="kc-d-vname"></b></p>
          <div class="kc-variants" id="kc-d-variants"></div>
          <a class="btn kg-btn kc-d-wa" id="kc-d-wa" href="#" target="_blank" rel="noopener noreferrer">Bu Ürün İçin Teklif İsteyin</a>
          <p class="kc-d-note">Logonuz nakış veya baskıyla işlenir · 10 adetten itibaren</p>
        </div>
      </div>
    </dialog>
    <script type="application/json" id="kc-data">{pdata}</script>
  </main>'''
    tail = tail.replace("</body>", '<script src="js/katalog.js?v=2" defer></script></body>', 1)
    open(f"{ROOT}/{PAGE}", "w", encoding="utf8").write(head + main + tail)


# ---------------------------------------------------------------- PDF
def furl(rel):
    return "file://" + os.path.join(ROOT, rel)


JPG = "/tmp/katalog-jpg"


def jpg(rel, w=700, bg=(246, 241, 231)):
    """PDF için görseli hafif JPEG'e çevirir (şeffaf zemin krem olur)."""
    from PIL import Image
    os.makedirs(JPG, exist_ok=True)
    out = os.path.join(JPG, rel.replace("/", "_").rsplit(".", 1)[0] + f"-{w}.jpg")
    if not os.path.exists(out):
        im = Image.open(os.path.join(ROOT, rel)).convert("RGBA")
        if im.width > w:
            im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        c = Image.new("RGBA", im.size, bg + (255,)); c.alpha_composite(im)
        c.convert("RGB").save(out, quality=80, optimize=True, progressive=True)
    return "file://" + out


def pdf_html():
    fonts = ""
    for fam, fn, w in [("DM Sans", "dm-sans-latin-ext-400-normal", 400), ("DM Sans", "dm-sans-latin-ext-500-normal", 500), ("DM Sans", "dm-sans-latin-ext-600-normal", 600),
                       ("Manrope", "manrope-latin-500-normal", 500), ("Manrope", "manrope-latin-600-normal", 600), ("Manrope", "manrope-latin-700-normal", 700)]:
        fonts += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url({furl('assets/fonts/' + fn + '.woff2')}) format('woff2')}}\n"
    # latin base for DM Sans too
    for w in (400, 500, 600):
        fonts += f"@font-face{{font-family:'DM Sans';font-weight:{w};src:url({furl(f'assets/fonts/dm-sans-latin-{w}-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF}}\n"
    qr = segno.make(wa("Merhaba, Argent Kurumsal Giyim kataloğu hakkında bilgi almak istiyorum."), error="m")
    buf = io.BytesIO(); qr.save(buf, kind="svg", scale=6, dark="#1f2c4d", border=0)
    qr_uri = "data:image/svg+xml;base64," + base64.b64encode(buf.getvalue()).decode()

    def pcard(p):
        v = p["varyantlar"]
        thumbs = "".join(f'<img src="{jpg(IMG.format(x["gorsel"]), 160, (255, 255, 255))}">' for x in v[1:4]) if len(v) > 1 else ""
        chips = "".join(f'<span class="chip"><i style="background:{x["renk"]}"></i>{E(x["ad"])}</span>' for x in v)
        fab = f'<p class="fab"><b>Kumaş:</b> {E(p["kumas"])}</p>' if p.get("kumas") else ""
        return (f'<div class="pc"><div class="pm"><img src="{jpg(IMG.format(v[0]["gorsel"]), 520)}">'
                f'{"<div class=th>" + thumbs + "</div>" if thumbs else ""}</div>'
                f'<div class="pb"><h3>{E(p["ad"])}</h3><p>{E(p["aciklama"])}</p>{fab}<div class="chips">{chips}</div></div></div>')

    pages = []
    pages.append(f'''<section class="page cover">
      <div class="cv-top"><img class="logo" src="{furl('assets/images/logo/argent-logo.png')}"></div>
      <div class="cv-mid"><span class="mark">ARGENT <b>KURUMSAL GİYİM</b></span><h1>Hazır<br>Koleksiyon</h1>
      <p>Yelek · Mont · Softshell · Polar · İş güvenliği</p></div>
      <img class="mona" src="{jpg('assets/images/is-elbiseleri/mona-kargo.webp', 600)}">
      <div class="cv-foot">2009’dan bu yana tekstil · Logolu personel kıyafetleri · argenttekstil.com</div></section>''')
    for c in cats:
        items = [p for p in prods if p["kategori"] == c["id"]]
        for i in range(0, len(items), 4):
            chunk = items[i:i + 4]
            pages.append(f'<section class="page"><header class="ph"><span>{E(c["ad"])}</span><em>Argent Kurumsal Giyim · Hazır Koleksiyon</em></header>'
                         f'<div class="grid">{"".join(pcard(p) for p in chunk)}</div>'
                         f'<footer class="pf">Logonuz nakış veya baskıyla işlenir · Fiyat teklif üzerinden · WhatsApp 0542 513 57 77</footer></section>')
    pages.append(f'''<section class="page last">
      <header class="ph"><span>Nakış ve Baskı Kalitemiz</span><em>Argent Kurumsal Giyim</em></header>
      <div class="qual">
        <div><img src="{jpg('assets/images/is-elbiseleri/nakis-mona.webp', 900)}"><h3>Nakış</h3><p>Kaliteli iplikle çalışıyoruz; girintili çıkıntılı hatlar, ince yazılar ve en küçük detaylar bile net ve temiz işlenir.</p></div>
        <div><img src="{jpg('assets/images/is-elbiseleri/baski-argent.webp', 900)}"><h3>Baskı</h3><p>8 pass baskı ile renkler dolgun, detaylar net; çift pres ile sık yıkamalarda bile ilk günkü gibi.</p></div>
      </div>
      <div class="terms">
        <div><b>10+</b><span>Hazır koleksiyondan logolu ürün; beden ve renkler karışık olabilir.</span></div>
        <div><b>30+</b><span>Size özel üretim: kumaş, gramaj, renk ve model sizin seçiminiz.</span></div>
        <div><b>4 gün</b><span>Stoktaki ürünlere logo işlenen siparişler 4 iş günü içinde kargoda.</span></div>
        <div><b>Önizleme</b><span>Logonuzun ürün üzerindeki dijital görselini onayınıza sunarız.</span></div>
      </div>
      <div class="contact">
        <div><h3>Teklif için</h3><p>WhatsApp / Telefon: <b>0542 513 57 77</b><br>E-posta: argenttekstil@gmail.com<br>Web: argenttekstil.com · Instagram: @argenttekstil<br>Ata Mah., Afrodisias Bulvarı, Demirciler Sitesi No: 6, Efeler / Aydın</p></div>
        <div class="qr"><img src="{qr_uri}"><span>WhatsApp’tan yazın</span></div>
      </div>
      <p class="disc">Görseller renk ve model fikri vermek içindir. Kumaş ve renk seçenekleri teklif aşamasında netleşir.</p>
    </section>''')
    css = fonts + '''
    @page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
    body{font-family:'DM Sans',sans-serif;color:#1f2c4d;-webkit-print-color-adjust:exact;print-color-adjust:exact}
    .page{width:210mm;height:297mm;padding:14mm 13mm 12mm;position:relative;background:#f6f1e7;page-break-after:always;overflow:hidden}
    h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.02em}
    .cover{display:flex;flex-direction:column;background:#f6f1e7}
    .cover .logo{width:62mm}
    .cv-mid{margin-top:34mm}
    .mark{font-size:10pt;letter-spacing:.28em;color:#1f2c4d}.mark b{font-weight:600}
    .cover h1{font-size:54pt;line-height:.98;margin:8mm 0 6mm;font-weight:600}
    .cv-mid p{font-size:12pt;color:#5d6170}
    .cover .mona{position:absolute;right:12mm;bottom:22mm;width:92mm}
    .cv-foot{position:absolute;left:13mm;bottom:12mm;font-size:9pt;color:#5d6170;letter-spacing:.04em}
    .cover::after{content:"";position:absolute;left:0;right:0;bottom:0;height:7mm;background:#e0913f}
    .ph{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #e0913f;padding-bottom:3mm;margin-bottom:6mm}
    .ph span{font-family:'Manrope';font-weight:700;font-size:20pt}.ph em{font-style:normal;font-size:8.5pt;color:#8a8d97;letter-spacing:.06em}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
    .pc{background:#fff;border-radius:4mm;padding:4mm;display:flex;flex-direction:column;border:1px solid #e7dfcf;height:113mm}
    .pm{position:relative;height:72mm;background:#f6f1e7;border-radius:3mm;display:flex;align-items:center;justify-content:center;overflow:hidden}
    .pm>img{max-height:100%;max-width:100%;object-fit:contain}
    .th{position:absolute;right:2mm;bottom:2mm;display:flex;flex-direction:column;gap:1.5mm}
    .th img{width:13mm;height:15mm;object-fit:contain;background:#fff;border-radius:1.5mm;border:1px solid #e7dfcf}
    .pb{padding-top:3mm}.pb h3{font-size:12.5pt;margin-bottom:1.5mm}.pb p{font-size:8.6pt;line-height:1.45;color:#4a4f5c}
    .pb .fab{margin-top:1.5mm}
    .chips{display:flex;flex-wrap:wrap;gap:1.5mm;margin-top:2.5mm}
    .chip{display:inline-flex;align-items:center;gap:1.4mm;font-size:7.6pt;padding:1mm 2.4mm 1mm 1.4mm;border-radius:10mm;background:#f6f1e7;color:#1f2c4d}
    .chip i{width:3mm;height:3mm;border-radius:50%;border:1px solid rgba(0,0,0,.15)}
    .pf{position:absolute;left:13mm;right:13mm;bottom:8mm;font-size:8pt;color:#8a8d97;text-align:center}
    .qual{display:grid;grid-template-columns:1fr 1fr;gap:6mm}
    .qual img{width:100%;height:52mm;object-fit:cover;border-radius:3mm}
    .qual h3{font-size:13pt;margin:3mm 0 1.5mm}.qual p{font-size:9pt;line-height:1.5;color:#4a4f5c}
    .terms{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:8mm}
    .terms div{background:#fff;border:1px solid #e7dfcf;border-radius:3mm;padding:4mm}
    .terms b{display:block;font-family:'Manrope';font-size:17pt;color:#e0913f}.terms span{font-size:9pt;color:#4a4f5c;line-height:1.45}
    .contact{display:flex;justify-content:space-between;align-items:center;gap:8mm;margin-top:8mm;background:#1f2c4d;color:#fff;border-radius:4mm;padding:7mm}
    .contact h3{font-size:15pt;margin-bottom:2mm}.contact p{font-size:9.5pt;line-height:1.65;color:#dfe3ec}.contact b{color:#fff}
    .qr{display:flex;flex-direction:column;align-items:center;gap:2mm;background:#fff;border-radius:3mm;padding:3mm}
    .qr img{width:30mm;height:30mm}.qr span{font-size:8pt;color:#1f2c4d;font-weight:600}
    .disc{position:absolute;left:13mm;right:13mm;bottom:9mm;font-size:7.8pt;color:#8a8d97;text-align:center}
    '''
    return f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>'


def build_pdf():
    from playwright.sync_api import sync_playwright
    os.makedirs(f"{ROOT}/assets/katalog", exist_ok=True)
    tmp = "/tmp/katalog-print.html"
    open(tmp, "w", encoding="utf8").write(pdf_html())
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto("file://" + tmp)
        pg.wait_for_timeout(800)
        pg.pdf(path=f"{ROOT}/{PDF_REL}", format="A4", print_background=True, prefer_css_page_size=True)
        b.close()


if __name__ == "__main__":
    site_page()
    build_pdf()
    print("katalog:", len(prods), "ürün,", os.path.getsize(f"{ROOT}/{PDF_REL}") // 1024, "KB PDF")
