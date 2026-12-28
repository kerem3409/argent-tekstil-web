# İş başvurusu – geliştirme dalı
Bu dal yayına alınmamalıdır: form ve panel kapalı, kişisel veri alınmaz; bağlantı ve hukuk metni tamamlanmamıştır.
## Canlıya alma ön koşulları
1. Ayrı bir Supabase proje hesabı açın; maliyet, saklama bölgesi ve KVKK yurt dışı aktarım şartlarını kesinleştirin. Şema SQL'ini uygulayın.
2. Auth'da herkese açık kayıt olmayı kapatın. Yönetici hesabını güvenli şekilde oluşturun; doğrulanmış kullanıcı UUID'sini recruit_admins tablosuna ekleyin.
3. Cloudflare Turnstile anahtar çifti (yalnız site alan adları), doğrulanmış Resend göndericisi ve alıcı e-postası sağlayın. Secrets: TURNSTILE_SECRET, RECRUIT_NOTICE_VERSION, RESEND_API_KEY, RECRUIT_MAIL_FROM, RECRUIT_MAIL_TO. RECRUIT_ENABLED ilk test sonuna dek false olmalıdır. Service role key asla GitHub'a girilmez. Resend bildirimleri aday bilgisi içermez.
4. Edge Function recruit-apply'i deploy edin (JWT doğrulaması kapalı, Turnstile zorunlu). KVKK metninde gerçek veri sorumlusu, hukuki sebep, aktarım mekanizması, sağlayıcılar, haklar ve saklama süresi doğrulansın; silme işi ve bildirim hatası kontrolü kurulmalı.
5. Test verileriyle anonim okuma/yazma engeli, normal kullanıcı erişim engeli, yönetici erişimi, durum güncellemesi, geçersiz captcha, başarılı başvuru, bildirim e-postası, tekrar gönderim ve mobil görünüm testleri. Canlı aday kaydına geçilmeden tüm testler geçmeli.
6. js/is-basvurusu-config.js dosyasındaki yalnızca açık (publishable) URL/anahtar ve Turnstile site key ayarlansın. Gizli anahtarlar sunucu sırrı olarak kalır. Form ve sunucu enabled true; form noindex kaldırılıp sitemap'e eklenir. Değişiklikler onaylanıp main'e alınır.
7. Bildirim gönderilemeyen kayıtları notification_state üzerinden kontrol edin ve yeniden bildirin; otomatik retry henüz eklenmemiştir. Ücretsiz proje duraklaması ve saklama süresi izlenmeli.

8. Saklama kuralı: `retention-90d.sql` ayrı migration olarak uygulandı. Yönetici Olumsuz durumuna geçtiğinde 90 günlük sayaç başlar; Hukuki saklama otomatik silmeyi durdurur. Açık/işe alınan/arşiv kayıtları bu kuraldan etkilenmez. Günlük cron 02:15 UTC. Yedek ve log saklaması, diğer kayıtlar için kurallar ayrıca kesinleşmelidir.
