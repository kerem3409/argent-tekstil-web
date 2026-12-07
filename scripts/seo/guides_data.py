# -*- coding: utf-8 -*-
"""Rehber sayfalarının içeriği (TR + EN).

Yalnızca sitede zaten yayınlanan bilgiler kullanılır: 2009'dan bu yana tekstil, aylık ~15.000 adet,
hazır koleksiyonda 10 / özel üretimde 30 adet alt sınır, stoktan logolu siparişte 4 iş günü,
8 pass baskı + çift pres, dijital logo önizlemesi, nakış dosyasının saklanması, numune onayı.
Fiyat, gramaj, yıkama sayısı gibi rakamlar bilerek yazılmaz.

Bölüm içeriği: str = paragraf, list = madde işaretli liste.
"""

DATE = "2026-12-07"

HUB = {
    "tr": {"slug": "rehber.html", "title": "Tekstil Üretimi Rehberi | Argent Tekstil",
           "h1": "Tekstil Üretimi Rehberi",
           "desc": "Kendi markanı kurma, logolu personel kıyafeti siparişi, nakış ve baskı seçimi, numune süreci ve az adetli üretim hakkında Argent Tekstil rehberleri.",
           "lead": "Tekstil üretimi siparişi vermeden önce merak edilenleri, 2009’dan bu yana atölyede edindiğimiz tecrübeyle kısa rehberlere döktük.",
           "crumb": "Rehber", "eyebrow": "REHBER"},
    "en": {"slug": "guides.html", "title": "Apparel Manufacturing Guides | Argent Tekstil",
           "h1": "Apparel Manufacturing Guides",
           "desc": "Argent Tekstil guides on starting a clothing brand, ordering branded uniforms, choosing between embroidery and printing, the sampling process and small-batch production.",
           "lead": "Short guides on what to know before placing a manufacturing order, based on what we have learned in our workshop since 2009.",
           "crumb": "Guides", "eyebrow": "GUIDES"},
}

GUIDES = [
    # ------------------------------------------------------------------ 1
    {
        "id": "marka",
        "tr_slug": "kendi-tekstil-markami-nasil-kurarim.html",
        "en_slug": "how-to-start-a-clothing-brand.html",
        "related_pages": ["ozel-uretim.html"],
        "tr": {
            "title": "Kendi Tekstil Markamı Nasıl Kurarım? | Argent Tekstil Rehberi",
            "h1": "Kendi Tekstil Markamı Nasıl Kurarım?",
            "crumb": "Kendi Tekstil Markamı Nasıl Kurarım?",
            "desc": "Kendi giyim markanızı kurmak için adımlar: ürün seçimi, logo ve etiket, numune, küçük ilk koleksiyon ve üretim. Argent Tekstil, süreci baştan sona birlikte yönetir.",
            "lead": "Kısaca: Önce ne satacağınıza karar verir, logo ve etiket gibi marka detaylarını hazırlar, numuneyi onaylar ve küçük bir ilk koleksiyonla üretime geçersiniz. Argent Tekstil bu süreci sizinle birlikte baştan sona yönetebilir.",
            "sections": [
                ("1. Ne satacağınıza karar verin", [
                    "İlk koleksiyonu küçük tutmak en sağlıklısı: 3, 5 ya da 10 parça yeterlidir. Tişört, sweatshirt, pijama ya da eşofman gibi tek bir ürün grubuyla başlamak hem üretimi hem satışı kolaylaştırır.",
                    "Elinizde tam bir model olması gerekmez. Bir referans ürün, bir görsel ya da yalnızca bir fikir başlamak için yeterlidir; model ve kumaşı birlikte seçebiliriz.",
                ]),
                ("2. Marka kimliğini hazırlayın", [
                    "Bir ürünün müşteriyle ilk teması çoğu zaman dikişinden önce etiketi ve ambalajıdır. Markanız için şunlar gerekir:",
                    ["Marka adı, logo ve renkler", "Dokuma etiket ve yıkama talimatı", "Sallama kart ve kartvizit", "Poşet, kutu ve teşekkür kartı gibi ambalaj"],
                    "Bunların hepsini hazırlamak zorunda değilsiniz. Elinizde hazır olanları kullanır, yalnızca eksik olanları birlikte tamamlarız.",
                ]),
                ("3. Numuneyi onaylayın", [
                    "Model ve kumaş seçildikten sonra ilk ürün numune olarak hazırlanır. Ölçü, görünüm ve logo uygulaması numune üzerinde kontrol edilir; siz onaylamadan üretime geçilmez.",
                ]),
                ("4. Küçük başlayın, satışa göre büyüyün", [
                    "İlk siparişi küçük tutup satışlarınıza göre tekrar sipariş verebilirsiniz. Minimum adet ürün grubuna ve kumaşa göre değişir; talebinize özel bildiriyoruz.",
                    "Hemen başlamak isterseniz stoktaki ürünlerimizi seçip dokuma etiketinizi bize taktırabilirsiniz. Ürünler markanızın ürünü olarak teslim edilir.",
                ]),
                ("5. Üretim, paketleme ve teslim", [
                    "Üretim kesimden paketlemeye kadar kendi atölyemizde, her aşamada kalite kontrolüyle yapılır. Ürünleriniz tek tek ya da seri halinde, istediğiniz şekilde paketlenir ve Türkiye’nin her yerine kargoyla gönderilir. Ürünler size, yani markanıza teslim edilir; müşterilerinize gönderimi siz yönetirsiniz.",
                ]),
            ],
            "faq": [
                ("Markam henüz hazır değilse başlayabilir miyim?", "Evet. Yalnızca bir fikriniz bile olsa başlayabiliriz. Logo, etiket ve ambalaj gibi detayları birlikte hazırlarız."),
                ("Marka kimliği için de destek veriyor musunuz?", "Evet. Logo, dokuma etiket, sallama kart, kartvizit ve ambalaj için iş ortağı firmalarımızla çalışıyoruz. Sadece ihtiyacınız olanları seçersiniz, sabit bir paket yoktur."),
                ("Markam hazırsa yalnızca üretim yaptırabilir miyim?", "Evet. Modeliniz ve etiketiniz hazırsa numuneyle başlar, üretimi kendi atölyemizde yaparız."),
            ],
            "cta_text": "Kendi Markanız sayfası",
            "cta_href": "ozel-uretim.html",
        },
        "en": {
            "title": "How to Start Your Own Clothing Brand | Argent Tekstil Guide",
            "h1": "How to Start Your Own Clothing Brand",
            "crumb": "How to Start Your Own Clothing Brand",
            "desc": "Steps to launch your own clothing brand: choosing products, logo and labels, sampling, a small first collection and production. Argent Tekstil manages the process with you from start to finish.",
            "lead": "In short: decide what to sell, prepare brand details such as the logo and labels, approve a sample, and go into production with a small first collection. Argent Tekstil can manage this whole process together with you.",
            "sections": [
                ("1. Decide what you will sell", [
                    "Keeping the first collection small works best: 3, 5 or 10 pieces are enough. Starting with a single product group such as t-shirts, sweatshirts, pyjamas or joggers makes both production and selling easier.",
                    "You do not need a finished design. A reference product, a picture or just an idea is enough to start; we can choose the model and fabric together.",
                ]),
                ("2. Prepare your brand identity", [
                    "A customer’s first contact with a product is often its label and packaging, before the stitching. Your brand needs:",
                    ["A brand name, logo and colours", "Woven labels and care instructions", "Hang tags and business cards", "Packaging such as bags, boxes and thank-you cards"],
                    "You do not have to prepare all of it. We use what you already have and complete only what is missing, together with you.",
                ]),
                ("3. Approve the sample", [
                    "Once the model and fabric are chosen, the first product is made as a sample. Size, appearance and logo application are checked on the sample, and we do not move to production until you approve it.",
                ]),
                ("4. Start small, grow with your sales", [
                    "You can keep the first order small and reorder as your sales grow. Minimum quantities vary by product group and fabric; we tell you for your specific request.",
                    "If you want to start right away, you can choose from our ready stock and have us attach your woven label. The products are delivered as your brand’s products.",
                ]),
                ("5. Production, packing and delivery", [
                    "Production, from cutting to packing, takes place in our own workshop with quality control at every stage. Your products are packed individually or in series as you prefer and shipped across Turkey by cargo. Products are delivered to you, meaning your brand; you manage delivery to your own customers.",
                ]),
            ],
            "faq": [
                ("Can I start if my brand is not ready yet?", "Yes. Even if you only have an idea, we can start. We prepare details such as the logo, labels and packaging together."),
                ("Do you help with brand identity too?", "Yes. We work with partner companies for the logo, woven labels, hang tags, business cards and packaging. You choose only what you need; there is no fixed package."),
                ("If my brand is ready, can I order production only?", "Yes. If your model and label are ready, we start with a sample and produce in our own workshop."),
            ],
            "cta_text": "Private Label page",
            "cta_href": "private-label.html",
        },
    },
    # ------------------------------------------------------------------ 2
    {
        "id": "personel",
        "tr_slug": "logolu-personel-kiyafeti-siparisi.html",
        "en_slug": "how-to-order-branded-uniforms.html",
        "related_pages": ["personel-kiyafetleri.html"],
        "tr": {
            "title": "Logolu Personel Kıyafeti Siparişi Nasıl Verilir? | Argent Tekstil Rehberi",
            "h1": "Logolu Personel Kıyafeti Siparişi Nasıl Verilir?",
            "crumb": "Logolu Personel Kıyafeti Siparişi",
            "desc": "Logolu personel kıyafeti siparişinin adımları: ihtiyaç analizi, ürün seçimi, logo dosyası, dijital önizleme, beden toplama ve tekrar siparişler. Hazır koleksiyonda 10 adetten.",
            "lead": "Kısaca: Ekibinizin çalışma koşullarını belirler, ürünü seçer, logonuzu iletir, dijital önizlemeyi onaylar ve bedenleri toplarsınız. Argent Kurumsal Giyim’de hazır koleksiyondan logolu sipariş 10 adetten, özel üretim 30 adetten başlar.",
            "sections": [
                ("1. Ekibinizin ihtiyacını belirleyin", [
                    "Sıcak bir mutfağa ve soğuk bir depoya aynı ürün önerilmez. Ekibinizin nerede ve nasıl çalıştığını, kıyafetin ne sıklıkla yıkanacağını ve hangi mevsimde kullanılacağını netleştirmek doğru ürünü seçmenin ilk adımıdır.",
                ]),
                ("2. Hazır koleksiyon mu, özel üretim mi?", [
                    ["Hazır koleksiyon: Stoktaki polo, tişört, polar, yelek, softshell ve iş güvenliği ürünlerinden seçilir. Logolu sipariş 10 adetten başlar; beden ve renkler karışık olabilir. Stoktaki ürünlere logo işlenen siparişler 4 iş günü içinde kargoya verilir.",
                     "Özel üretim: Özel renk, kumaş veya model gerekiyorsa alt sınır 30 adettir. Süre, adede ve kumaşa göre teklifte netleşir."],
                ]),
                ("3. Logo dosyanızı hazırlayın", [
                    "Logonuzu mümkünse vektörel formatta (PDF, AI ya da SVG) gönderin; yoksa yüksek çözünürlüklü bir görsel de iş görür. Logonun göğüste, kolda ya da sırtta nerede duracağı konusunda tasarım desteği veriyoruz.",
                ]),
                ("4. Dijital önizlemeyi onaylayın", [
                    "Logonuzun ürün üzerinde nasıl duracağını gösteren dijital bir görsel gönderiyoruz. Siz onaylamadan işleme başlamıyoruz.",
                ]),
                ("5. Bedenleri toplayın", [
                    "Beden tablosunu biz gönderiyoruz; ekibiniz doldurur, siz bize iletirsiniz. Aynı siparişte beden ve renkler karışık olabilir.",
                ]),
                ("6. Üretim, kargo ve tekrar siparişler", [
                    "Ürünler kendi atölyemizde hazırlanır, her parça paketlenmeden önce tek tek kontrol edilir ve Türkiye’nin her yerine kargoyla gönderilir. Nakış dosyanız bizde saklandığı için ekibe yeni biri katıldığında ek siparişte yeniden hazırlık gerekmez.",
                ]),
            ],
            "faq": [
                ("En az kaç adet sipariş verebilirim?", "Hazır koleksiyondaki ürünlerde logolu sipariş 10 adetten başlar. Özel renk, kumaş veya model için alt sınır 30 adettir. Daha azına ihtiyacınız varsa bize yazın."),
                ("Siparişim ne zaman elime ulaşır?", "Stoktaki ürünlere logo işlenen siparişler 4 iş günü içinde kargoya verilir. Özel üretimde süre adede ve kumaşa göre teklifte netleşir."),
                ("Logomu ürün üzerinde önceden görebilir miyim?", "Evet. Dijital bir önizleme gönderiyoruz; onayınız olmadan işleme başlamıyoruz."),
            ],
            "cta_text": "Argent Kurumsal Giyim",
            "cta_href": "personel-kiyafetleri.html",
        },
        "en": {
            "title": "How to Order Branded Uniforms | Argent Tekstil Guide",
            "h1": "How to Order Branded Uniforms",
            "crumb": "How to Order Branded Uniforms",
            "desc": "Steps for ordering branded staff uniforms: needs analysis, product choice, logo file, digital preview, collecting sizes and reorders. From 10 pieces on ready collection items.",
            "lead": "In short: define your team’s working conditions, choose a product, send your logo, approve a digital preview and collect sizes. At Argent Corporate Wear, branded orders from the ready collection start at 10 pieces and custom production at 30.",
            "sections": [
                ("1. Define your team’s needs", [
                    "The same product is not recommended for a hot kitchen and a cold warehouse. Clarifying where and how your team works, how often the clothes will be washed and in which season they will be used is the first step to choosing the right product.",
                ]),
                ("2. Ready collection or custom production?", [
                    ["Ready collection: choose from stocked polos, t-shirts, fleece, vests, softshell and safety products. Branded orders start at 10 pieces; sizes and colours can be mixed. Orders where a logo is applied to stock items ship within 4 business days.",
                     "Custom production: if you need a special colour, fabric or model, the minimum is 30 pieces. Timing depends on quantity and fabric and is confirmed in the quote."],
                ]),
                ("3. Prepare your logo file", [
                    "Send your logo in a vector format (PDF, AI or SVG) if possible; a high-resolution image also works. We give design support on where the logo should sit, such as chest, sleeve or back.",
                ]),
                ("4. Approve the digital preview", [
                    "We send a digital image showing how your logo will look on the product. We do not start work until you approve it.",
                ]),
                ("5. Collect sizes", [
                    "We send the size chart; your team fills it in and you send it back to us. Sizes and colours can be mixed within the same order.",
                ]),
                ("6. Production, shipping and reorders", [
                    "Products are made in our own workshop, each piece is checked before packing, and orders ship across Turkey by cargo. Because we keep your embroidery file, no new setup is needed when you reorder for a new team member.",
                ]),
            ],
            "faq": [
                ("What is the minimum order?", "Branded orders from the ready collection start at 10 pieces. For a special colour, fabric or model the minimum is 30 pieces. If you need fewer, write to us."),
                ("When will my order arrive?", "Orders where a logo is applied to stock items ship within 4 business days. For custom production, timing depends on quantity and fabric and is confirmed in the quote."),
                ("Can I see my logo on the product beforehand?", "Yes. We send a digital preview and do not start work without your approval."),
            ],
            "cta_text": "Argent Corporate Wear",
            "cta_href": "workwear.html",
        },
    },
    # ------------------------------------------------------------------ 3
    {
        "id": "baski",
        "tr_slug": "transfer-baski-mi-nakis-mi.html",
        "en_slug": "transfer-print-or-embroidery.html",
        "related_pages": ["hizmetler.html", "personel-kiyafetleri.html"],
        "tr": {
            "title": "Transfer Baskı mı, Nakış mı? Hangisini Seçmeli? | Argent Tekstil Rehberi",
            "h1": "Transfer Baskı mı, Nakış mı?",
            "crumb": "Transfer Baskı mı, Nakış mı?",
            "desc": "Logo uygulamasında nakış ve transfer baskı farkı: hangi üründe hangisi seçilir, nerede avantajlıdır. Argent Tekstil’de 8 pass baskı ve çift pres standardı.",
            "lead": "Kısaca: Nakış; polo, şapka, yelek ve her gün yıkanan personel kıyafetlerinde uzun ömürlü ve şık bir görünüm verir. Baskı ise büyük, çok renkli tasarımlar ve tişört, sweatshirt, hoodie gibi ürünlerde ekonomik bir yoldur.",
            "sections": [
                ("Nakış ne zaman tercih edilir?", [
                    "Nakışta logo kumaşa iplikle işlenir. Bu yüzden sık yıkamaya dayanıklıdır ve ürüne kaliteli bir görünüm kazandırır. Polo, şapka, yelek ve personel kıyafetlerinde en çok tercih edilen uygulamadır.",
                    ["Göğüs, kol, sırt ve şapka uygulamaları için uygundur", "Her gün yıkanan polo ve önlüklerde önerilir", "İplik rengi ve dikiş yoğunluğu logoya göre seçilir", "Çok ince detaylı ya da fotoğraf gibi tasarımlarda sınırlıdır"],
                ]),
                ("Baskı ne zaman tercih edilir?", [
                    "Büyük logolar, sırt yazıları ve çok renkli tasarımlar baskıyla ürüne uygulanır. Tişört, sweatshirt ve hoodie’lerde markanızı öne çıkarmanın ekonomik yoludur.",
                    ["Ön, sırt ve kol baskıları için uygundur", "Büyük ve çok renkli tasarımlarda detay korunur", "Baskı tekniği, renk sayısı ve kumaşa göre belirlenir"],
                ]),
                ("Argent’te baskı kalitesi", [
                    "Baskılarımızda iki standardı uyguluyoruz. 8 pass baskıda her nokta sekiz kez işlenir; renkler dolgun, detaylar net çıkar. Çift pres uygulamasında baskı kumaşa iki kez preslenir; daha sıkı tutunur ve sık yıkamalarda bile ilk günkü görünümünü korur.",
                ]),
                ("Hangisini seçmeli?", [
                    ["Polo, şapka, yelek ve günlük iş kıyafeti: nakış", "Tişört, sweatshirt, hoodie ve büyük tasarımlar: baskı", "Küçük ve sade logo: nakış", "Çok renkli, geniş ya da detaylı tasarım: baskı"],
                    "Kararsız kaldığınızda logonuzu ve ürününüzü bize gönderin. Hangisinin daha iyi sonuç vereceğini birlikte değerlendirir, seri üretimden önce numunede onay alırız.",
                ]),
            ],
            "faq": [
                ("Nakış yıkamada bozulur mu?", "Nakış kumaşa iplikle işlendiği için sık yıkamaya dayanıklıdır. Bu yüzden her gün yıkanan polo ve önlüklerde nakışı öneriyoruz."),
                ("Baskı yıkamada çıkar mı?", "Çıkmaz. 8 pass baskı ve çift pres uygulamasıyla baskı kumaşa sıkıca tutunur."),
                ("Baskı ve nakışı kendi tesisinizde mi yapıyorsunuz?", "Evet. Baskı ve nakışı kendi tesisimizde yapıyoruz; logonun konumu ve ölçüsü seri üretimden önce numunede onaylanır."),
            ],
            "cta_text": "Atölyemiz sayfası",
            "cta_href": "hizmetler.html",
        },
        "en": {
            "title": "Transfer Print or Embroidery? How to Choose | Argent Tekstil Guide",
            "h1": "Transfer Print or Embroidery?",
            "crumb": "Transfer Print or Embroidery?",
            "desc": "The difference between embroidery and transfer printing for logos, and which to choose for which product. Argent Tekstil’s 8-pass printing and double-press standard.",
            "lead": "In short: embroidery gives polos, caps, vests and everyday-washed uniforms a long-lasting, refined look. Printing is an economical way to apply large, multi-colour designs on products such as t-shirts, sweatshirts and hoodies.",
            "sections": [
                ("When to choose embroidery", [
                    "In embroidery the logo is stitched into the fabric with thread. That is why it holds up to frequent washing and gives the product a quality look. It is the most popular application on polos, caps, vests and staff uniforms.",
                    ["Suited to chest, sleeve, back and cap applications", "Recommended for polos and aprons washed every day", "Thread colour and stitch density are chosen to suit the logo", "Limited for very fine details or photo-like designs"],
                ]),
                ("When to choose printing", [
                    "Large logos, back lettering and multi-colour designs are applied by printing. It is the economical way to make your brand stand out on t-shirts, sweatshirts and hoodies.",
                    ["Suited to front, back and sleeve prints", "Keeps detail in large, multi-colour designs", "Technique, number of colours and fabric determine the method"],
                ]),
                ("Print quality at Argent", [
                    "We apply two standards to our prints. With 8-pass printing every point is processed eight times, so colours come out full and details sharp. With double pressing the print is pressed onto the fabric twice, so it holds tighter and keeps its first-day look even with frequent washing.",
                ]),
                ("Which should you choose?", [
                    ["Polos, caps, vests and daily workwear: embroidery", "T-shirts, sweatshirts, hoodies and large designs: printing", "Small, simple logo: embroidery", "Multi-colour, wide or detailed design: printing"],
                    "If you are undecided, send us your logo and product. We assess together which gives the better result and get your approval on a sample before series production.",
                ]),
            ],
            "faq": [
                ("Does embroidery wear out in the wash?", "Because embroidery is stitched into the fabric with thread, it withstands frequent washing. That is why we recommend it for polos and aprons washed every day."),
                ("Does a print come off in the wash?", "No. With 8-pass printing and double pressing, the print holds firmly to the fabric."),
                ("Do you do printing and embroidery in your own facility?", "Yes. We do both in our own facility, and the logo’s position and size are approved on a sample before series production."),
            ],
            "cta_text": "Our Workshop page",
            "cta_href": "services.html",
        },
    },
    # ------------------------------------------------------------------ 4
    {
        "id": "azadet",
        "tr_slug": "az-adetle-tekstil-uretimi.html",
        "en_slug": "small-batch-apparel-production.html",
        "related_pages": ["ozel-uretim.html", "urunler.html"],
        "tr": {
            "title": "Az Adetle Tekstil Üretimi: E-Ticaret Satıcıları İçin Rehber | Argent Tekstil",
            "h1": "Az Adetle Tekstil Üretimi",
            "crumb": "Az Adetle Tekstil Üretimi",
            "desc": "E-ticaret satıcıları için az adetle kendi markanızla tekstil üretimi: iki yol, satışa hazır paketleme ve tekrar sipariş. Minimum adet ürün grubuna ve kumaşa göre değişir.",
            "lead": "Kısaca: Evet, kendi markanızla az adetle başlamak mümkün. Stoktaki ürünlere kendi dokuma etiketinizi taktırabilir ya da özel üretim yaptırabilirsiniz. Minimum adet ürün grubuna ve kumaşa göre değişir; talebinize özel bildiriyoruz.",
            "sections": [
                ("Neden az adetle başlamalı?", [
                    "Online satışta ürünün tutup tutmayacağını görmeden büyük stok yapmak risklidir. Küçük bir ilk siparişle ürünü test eder, satışlarınıza göre tekrar sipariş verirsiniz.",
                ]),
                ("İki yol var", [
                    ["Hazır stok + kendi etiketiniz: Stoktaki ürünlerimizi seçer, dokuma etiketinizi biz taktırırız. Ürünler markanızın ürünü olarak teslim edilir. Etiketiniz yoksa onu da birlikte hazırlarız.",
                     "Özel üretim: Kendi modeliniz, kumaşınız ve etiketinizle üretim yapılır. Kumaş alımı nedeniyle bir alt sınır vardır; bunu ürün grubuna ve kumaşa göre teklif aşamasında bildiriyoruz."],
                ]),
                ("Satışa hazır paketleme", [
                    "Ürünleri tek tek poşetleyip e-ticarete uygun şekilde gönderime hazır teslim ediyoruz. Dokuma etiket, yıkama talimatı ve sallama kartla ürünleriniz markanızı yansıtır. Ürünler size, yani markanıza teslim edilir; müşterilerinize gönderimi siz yönetirsiniz.",
                ]),
                ("Tekrar sipariş ve büyüme", [
                    "Satışlar oturunca aynı ürünü tekrar sipariş edebilir, yeni modeller ekleyebilirsiniz. Onaylanan numune referans olarak saklandığı için tekrar siparişlerde aynı referansa dönülür.",
                ]),
                ("Başlamak için neler gerekir?", [
                    ["Ürün fikriniz ya da referans görsel", "Varsa logonuz ve etiket bilgileriniz", "Yaklaşık adet ve hedef ürün grubu"],
                    "Bunları bize iletmeniz yeterli; nereden başlayacağımızı birlikte belirleriz.",
                ]),
            ],
            "faq": [
                ("E-ticaret için az adetle üretim yapıyor musunuz?", "Evet. Kendi markanız için az adetle başlayabilir, satışlarınıza göre tekrar sipariş verebilirsiniz."),
                ("Ürünleri doğrudan müşterilerime gönderiyor musunuz?", "Hayır. Ürünler size, yani markanıza teslim edilir; müşterilerinize gönderimi siz yönetirsiniz."),
                ("Stoktaki ürünlere kendi etiketimi taktırabilir miyim?", "Evet. Dokuma etiketinizi biz takıyor, ürünleri markanızın ürünü olarak teslim ediyoruz."),
            ],
            "cta_text": "Kendi Markanız sayfası",
            "cta_href": "ozel-uretim.html",
        },
        "en": {
            "title": "Small-Batch Apparel Production: A Guide for E-Commerce Sellers | Argent Tekstil",
            "h1": "Small-Batch Apparel Production",
            "crumb": "Small-Batch Apparel Production",
            "desc": "Small-batch apparel production under your own brand for e-commerce sellers: two routes, sales-ready packing and reorders. Minimum quantities vary by product group and fabric.",
            "lead": "In short: yes, you can start small under your own brand. You can have your woven label attached to stock products or order custom production. Minimum quantities vary by product group and fabric; we tell you for your specific request.",
            "sections": [
                ("Why start small?", [
                    "In online selling it is risky to build large stock before you know whether a product will sell. With a small first order you test the product and reorder as your sales grow.",
                ]),
                ("Two routes", [
                    ["Ready stock + your own label: you choose from our stocked products and we attach your woven label. Products are delivered as your brand’s products. If you do not have a label yet, we prepare it together.",
                     "Custom production: production with your own model, fabric and label. Fabric purchasing means there is a minimum; we tell you what it is for your product group and fabric at the quote stage."],
                ]),
                ("Sales-ready packing", [
                    "We bag products individually and hand them over ready to ship in a way that suits e-commerce. With woven labels, care instructions and hang tags, your products reflect your brand. Products are delivered to you, meaning your brand; you manage delivery to your own customers.",
                ]),
                ("Reorders and growth", [
                    "Once sales settle you can reorder the same product and add new models. Because the approved sample is kept as a reference, repeat orders return to the same reference.",
                ]),
                ("What you need to get started", [
                    ["A product idea or reference picture", "Your logo and label details, if you have them", "Approximate quantity and target product group"],
                    "Send us these and we decide together where to begin.",
                ]),
            ],
            "faq": [
                ("Do you produce small quantities for e-commerce?", "Yes. You can start small for your own brand and reorder as your sales grow."),
                ("Do you ship products directly to my customers?", "No. Products are delivered to you, meaning your brand; you manage delivery to your own customers."),
                ("Can I have my own label attached to stock products?", "Yes. We attach your woven label and deliver the products as your brand’s products."),
            ],
            "cta_text": "Private Label page",
            "cta_href": "private-label.html",
        },
    },
    # ------------------------------------------------------------------ 5
    {
        "id": "numune",
        "tr_slug": "tekstil-uretiminde-numune-sureci.html",
        "en_slug": "sampling-process-in-apparel-production.html",
        "related_pages": ["hizmetler.html", "ozel-uretim.html"],
        "tr": {
            "title": "Tekstil Üretiminde Numune ve Onay Süreci Nasıl İşler? | Argent Tekstil Rehberi",
            "h1": "Tekstil Üretiminde Numune ve Onay Süreci",
            "crumb": "Numune ve Onay Süreci",
            "desc": "Seri üretimden önce numune neden gerekir, hangi adımlardan geçer ve neler kontrol edilir? Argent Tekstil’de siz onaylamadan üretime geçilmez.",
            "lead": "Kısaca: Numune, seri üretimden önce ürünün kalıp, ölçü, kumaş ve uygulamalarının denenip onaylandığı ilk üründür. Argent Tekstil’de siz onaylamadan üretime geçilmez.",
            "sections": [
                ("Numune neden gerekli?", [
                    "Kâğıt üzerinde ya da ekranda iyi görünen bir model, elde farklı durabilir. Numune, hatayı yüzlerce parça üretilmeden önce yakalamanın en ucuz ve en güvenli yoludur.",
                ]),
                ("Adım adım numune süreci", [
                    ["Araştırma: Kalıp, kumaş ve aksesuar seçenekleri ürünün kullanım amacına, hedef adedine ve bütçeye göre birlikte değerlendirilir.",
                     "İlk numune: Netleşen kalıp, kumaş ve aksesuarlarla ilk ürün hazırlanır.",
                     "Kontrol: Ölçü, görünüm ve logo uygulamaları (nakış, baskı) numune üzerinde birlikte kontrol edilir.",
                     "Revizyon ve onay: Gerekirse düzeltme yapılır; onayınız alınır.",
                     "Temin ve planlama: Onaylanan numuneye göre kumaş ve aksesuarlar temin edilir, beden dağılımı ve teslim tarihi planlanır.",
                     "Üretim: Kesim, dikim, nakış, baskı, kalite kontrol ve paketleme kendi atölyemizde yapılır."],
                ]),
                ("Onaylanan numune referanstır", [
                    "Üretim boyunca onaylanan numune ölçüt olarak kullanılır. Ölçüsü, dikişi veya görünümü numuneyle uyuşmayan ürün paketlemeye geçmez. Tekrar siparişlerde de aynı referansa dönülür.",
                ]),
                ("Numune için ne hazırlamalısınız?", [
                    ["Varsa referans ürün, fotoğraf veya örnek", "Logo dosyanız ve uygulama yeri", "Yaklaşık adet ve ürün grubu"],
                    "Elinizde yalnızca bir fikir varsa da başlayabiliriz; model ve kumaşı birlikte belirleriz.",
                ]),
            ],
            "faq": [
                ("Seri üretimden önce numune hazırlıyor musunuz?", "Evet, mutlaka. Kalıp, ölçü, kumaş ve uygulamaları numune üzerinde birlikte kontrol edip onaylıyoruz."),
                ("Numuneyi beğenmezsem ne olur?", "Gerekirse revizyon yapılır. Siz onaylamadan üretime geçilmez."),
                ("Logolu üründe de numune var mı?", "Evet. Logo konumu ve ölçüsü numunede onaylanır; personel kıyafetlerinde ayrıca dijital önizleme gönderiyoruz."),
            ],
            "cta_text": "Atölyemiz sayfası",
            "cta_href": "hizmetler.html",
        },
        "en": {
            "title": "How the Sampling and Approval Process Works in Apparel Production | Argent Tekstil",
            "h1": "Sampling and Approval in Apparel Production",
            "crumb": "Sampling and Approval",
            "desc": "Why a sample is needed before series production, what steps it goes through and what is checked. At Argent Tekstil we do not move to production until you approve.",
            "lead": "In short: a sample is the first product, made to try and approve the pattern, sizing, fabric and applications before series production. At Argent Tekstil we do not move to production until you approve it.",
            "sections": [
                ("Why is a sample needed?", [
                    "A design that looks good on paper or on a screen can look different in your hands. A sample is the cheapest and safest way to catch a mistake before hundreds of pieces are made.",
                ]),
                ("The sampling process step by step", [
                    ["Research: pattern, fabric and trim options are assessed together according to the product’s purpose, target quantity and budget.",
                     "First sample: the first product is made with the agreed pattern, fabric and trims.",
                     "Check: size, appearance and logo applications (embroidery, printing) are checked together on the sample.",
                     "Revision and approval: corrections are made if needed, and your approval is taken.",
                     "Sourcing and planning: fabric and trims are sourced according to the approved sample, and the size breakdown and delivery date are planned.",
                     "Production: cutting, sewing, embroidery, printing, quality control and packing are done in our own workshop."],
                ]),
                ("The approved sample is the reference", [
                    "Throughout production the approved sample is the benchmark. A product whose size, stitching or appearance does not match the sample does not go to packing. Repeat orders return to the same reference.",
                ]),
                ("What to prepare for a sample", [
                    ["A reference product, photo or example, if you have one", "Your logo file and where it should go", "Approximate quantity and product group"],
                    "If you only have an idea, we can still start; we decide the model and fabric together.",
                ]),
            ],
            "faq": [
                ("Do you make a sample before series production?", "Yes, always. We check and approve the pattern, size, fabric and applications on the sample together."),
                ("What if I do not like the sample?", "Revisions are made if needed. We do not move to production until you approve."),
                ("Is there a sample for logo products too?", "Yes. The logo’s position and size are approved on the sample, and for staff uniforms we also send a digital preview."),
            ],
            "cta_text": "Our Workshop page",
            "cta_href": "services.html",
        },
    },
    # ------------------------------------------------------------------ 6
    {
        "id": "toptan",
        "tr_slug": "toptan-tisort-sweatshirt-alirken-dikkat-edilecekler.html",
        "en_slug": "buying-wholesale-t-shirts-and-sweatshirts.html",
        "related_pages": ["urunler.html"],
        "tr": {
            "title": "Toptan Tişört ve Sweatshirt Alırken Nelere Dikkat Edilir? | Argent Tekstil Rehberi",
            "h1": "Toptan Tişört ve Sweatshirt Alırken Nelere Dikkat Edilir?",
            "crumb": "Toptan Tişört ve Sweatshirt Alırken",
            "desc": "Toptan tişört ve sweatshirt alırken kumaş, kalıp, dikiş, baskı ve nakış kalitesi, etiket ve tedarikçi seçimi için kontrol listesi. Argent’te hazır stok seri ya da adet satılır.",
            "lead": "Kısaca: Kumaşa, kalıba ve beden dağılımına, dikiş ve baskı kalitesine bakın; mümkünse numune isteyin ve aracı değil üretici ile çalışın. Argent Tekstil’de hazır stok seri ya da adet olarak, istenirse kendi etiketinizle satılır.",
            "sections": [
                ("1. Kumaşa bakın", [
                    "Kumaşın türü ve gramajı ürünün hissini, dayanıklılığını ve kullanım mevsimini belirler. Gramaj arttıkça kumaş kalınlaşır. Satın almadan önce kumaşı elinize alın ya da numune isteyin.",
                ]),
                ("2. Kalıp ve beden dağılımını kontrol edin", [
                    "Aynı beden etiketinin her üründe aynı ölçüde çıkması gerekir. Toptan alımda bedenler seri olarak (örneğin S, M, L, XL dağılımıyla) satılır; müşteri kitlenize uygun dağılımı seçin.",
                ]),
                ("3. Dikiş ve bitiş kalitesini inceleyin", [
                    ["Yaka ve ribana düzgün oturuyor mu?", "Dikişler düz ve sağlam mı?", "Ürün yıkandıktan sonra şeklini koruyor mu?"],
                ]),
                ("4. Baskı ve nakış kalitesini sorun", [
                    "Logolu ürün alıyorsanız uygulamanın nasıl yapıldığını sorun. Bizde baskıda 8 pass ve çift pres standardı uygulanır; nakış ve baskı seri üretimden önce numunede onaylanır.",
                ]),
                ("5. Etiket ve paketlemeyi unutmayın", [
                    "Kendi markanızla satacaksanız dokuma etiket ve paketleme önemlidir. Stoktaki ürünlere kendi etiketinizi takabiliriz; e-ticaret için tek tek poşetleme de yapıyoruz.",
                ]),
                ("6. Üretici ile çalışın", [
                    "Aracı yerine üreticiyle çalışmak, sorularınızın ürünü diken ekibe doğrudan gitmesini sağlar. Argent Tekstil kendi atölyesinde, 2009’dan bu yana üretim yapar ve aylık yaklaşık 15.000 adet kapasiteyle çalışır.",
                ]),
            ],
            "faq": [
                ("Hazır stoktan seri ya da adet alabilir miyim?", "Evet. Stoktaki ürünleri seri ya da adet olarak satıyoruz. Satış şekli ürüne göre değişir."),
                ("Toptan siparişte kendi etiketimi kullanabilir miyim?", "Evet. Stoktaki ürünlere dokuma etiketinizi biz takıyor, ürünleri markanızın ürünü olarak teslim ediyoruz."),
                ("Tişört ve sweatshirt dışında ne üretiyorsunuz?", "Polo yaka tişört, hoodie, eşofman altı, jogger, şort, takımlar, pijama ve personel kıyafetleri üretiyoruz."),
            ],
            "cta_text": "Ürünlerimiz sayfası",
            "cta_href": "urunler.html",
        },
        "en": {
            "title": "What to Look For When Buying Wholesale T-Shirts and Sweatshirts | Argent Tekstil",
            "h1": "What to Look For When Buying Wholesale T-Shirts and Sweatshirts",
            "crumb": "Buying Wholesale T-Shirts and Sweatshirts",
            "desc": "A checklist for buying wholesale t-shirts and sweatshirts: fabric, pattern, stitching, print and embroidery quality, labels and choosing a supplier. At Argent, ready stock is sold by series or by piece.",
            "lead": "In short: check the fabric, the pattern and size breakdown, and the stitching and print quality; ask for a sample if you can and work with a manufacturer rather than a middleman. At Argent Tekstil, ready stock is sold by series or by piece, with your own label if you wish.",
            "sections": [
                ("1. Look at the fabric", [
                    "Fabric type and weight determine the feel, durability and season of the product. A heavier weight means a thicker fabric. Before buying, handle the fabric or ask for a sample.",
                ]),
                ("2. Check the pattern and size breakdown", [
                    "The same size label should come out the same size on every product. In wholesale, sizes are sold as series (for example an S, M, L, XL breakdown); choose the breakdown that suits your customers.",
                ]),
                ("3. Inspect stitching and finishing", [
                    ["Do the collar and rib sit properly?", "Are the seams straight and strong?", "Does the product keep its shape after washing?"],
                ]),
                ("4. Ask about print and embroidery quality", [
                    "If you are buying branded products, ask how the application is done. We apply 8-pass printing and double pressing, and embroidery and printing are approved on a sample before series production.",
                ]),
                ("5. Do not forget labels and packing", [
                    "If you will sell under your own brand, woven labels and packing matter. We can attach your own label to stock products, and we also bag items individually for e-commerce.",
                ]),
                ("6. Work with a manufacturer", [
                    "Working with a manufacturer rather than a middleman means your questions go straight to the team that makes the product. Argent Tekstil has produced in its own workshop since 2009 with a capacity of about 15,000 pieces per month.",
                ]),
            ],
            "faq": [
                ("Can I buy ready stock by series or by piece?", "Yes. We sell stock products by series or by piece. The way of sale depends on the product."),
                ("Can I use my own label on a wholesale order?", "Yes. We attach your woven label to stock products and deliver them as your brand’s products."),
                ("What do you make besides t-shirts and sweatshirts?", "We make polo shirts, hoodies, joggers, shorts, sets, pyjamas and staff uniforms."),
            ],
            "cta_text": "Our Products page",
            "cta_href": "products.html",
        },
    },
]
