# Takip listesi: okuma uygulaması

Son güncelleme: 24 Aralık 2026. Bu dosya senin için; her iş bittiğinde Claude
günceller. Ayrıntılı plan `PLAN.md` içinde (İngilizce, ajanlar için).

İşaretler: `[x]` bitti · `[~]` sürüyor · `[ ]` başlamadı · **SEN** = senden
bir şey bekleniyor.

## Şu an neredeyiz

Altı aşamanın ilkindeyiz: içerik. Metinler hedefe ulaştı (103 konu), kelime
sözlüğü bütün konular için hazır. Seslendirme ve uygulama kodu senden gelecek iki
karara bağlı. Henüz hiçbir şey commit edilmedi.

## Senden beklenenler

- [x] Azure anahtarı `.env` içinde, bölge Sweden Central, bağlantı test edildi
- [x] Ses kararı: 15 Almanca ses (Bernd ve Gisela yok; Avusturya ve İsviçre aksanı yok). Yavaş sesler A1–A2'de, hızlı sesler B2–C1'de
- [x] Uygulama teknolojisi: React Native + Expo + TypeScript (9 Aralık).
      Tek kodla iPhone ve Android
- [ ] **SEN** Almanca ve çeviri dilleri için kontrol edecek kişiler (Almanca
      öğretmeni; Türkçe, Arnavutça, Ukraynaca, Arapça, Farsça için birer
      kişi). Yayından önce yeterli.
- [x] Commit (11 Aralık): metinler ve sözlük, içerik paketi, uygulama
      denemesi, Spiel soruları; 4 commit. **SEN** GitHub Desktop ile push et.
      Okuma seslerinin 130 MB'ı commit edilmedi (barındırma kararı bekliyor)

## Aşama 1: İçerik

Metinler
- [x] 37 ders konusu, 5 seviye (Claude yazdı, Codex gözden geçirdi)
- [x] 33 gündelik hayat konusu ve resmî kaynaklarla doğrulama (Görev 1–3)
- [x] 14 yeni konu (Codex, Görev 4)
- [x] 15 yeni konu, toplam 101 (Codex, Görev 6); Claude okudu
- [x] Bu 15 konunun soruları seviyeye göre yeniden yazıldı (Codex,
      Görev 7); Claude kontrol etti
- [ ] Bu 15 konunun C1 metinleri fazla temkinli, resmî yazı gibi. Yeni
      sorular bu cümlelere dayandığı için düzeltme sorularla birlikte
      yapılmalı; öğretmen kontrolüne bırakıldı
- [~] Her günlük dersten bir konu eklenmeye devam. 10 Aralık: Organspende
      (102. konu; sözlüğe 50 kelime). 11 Aralık: Firmenpleiten (103. konu;
      72 kelime). Aralık okuma kotası dolduğu için sesleri Ocak'ta

Kelime sözlüğü (her kelimeye dokununca anlam)
- [x] İlk 85 konunun bütün kelimeleri: 8.889 kayıt, 6 dil
- [x] Codex denetimi (Görev 5), 522 düzeltme işlendi
- [x] Yeni 918 kaydın denetimi (Görev 8), 40 düzeltme işlendi
- [x] Yeni 16 konunun 918 kelimesi (Opus): sözlük artık 9.807 kayıt,
      101 konunun hepsi tam
- [x] Feed build, metinlerde sözlükte olmayan kelime varsa hata verir;
      başlık ve sorular şimdilik uyarı, `--strict` ile hata
- [x] Başlık, soru ve şıklardaki 1.037 kelime (Codex, Görev 9; 10 Aralık):
      sözlük 10.846 kayıt, bütün alanlarda eksik kelime yok. Codex'in
      bulduğu 6 Almanca soru hatası düzeltildi
- [ ] Anadili konuşanların örnek kontrolü

Seslendirme
- [x] Azure ile 5 ses örneği (bir A1, bir C1 metin) `stimmproben/` içinde
- [x] Ses seçimi: 15 ses, hızları eşitlendi (`generate_lesen_audio.py`)
- [x] Aralık payı: A1–B1, 303 metin (134 MB, 348.836 karakter)
- [ ] Ocak payı: B2–C1, 202 metin
- [ ] Günlük derslerin Piper'dan Azure'a geçirilmesi
- [ ] Bütün metinlerin seslendirilmesi, A1/A2 daha yavaş. Karar
      (9 Aralık): ücretsiz kotada kalınacak (ayda 500.000 karakter).
      Okuma metinleri 674.000 karakter, aylara bölünecek; her ay günlük
      derslere pay bırakılacak (okuma için ayda en çok 350.000)
- [x] Eski Piper okuma dosyalarının kaldırılması

İnsan kontrolü
- [ ] Almanca öğretmeni her seviyeden örnek okur
- [ ] Her çeviri dili için bir kişi örnek okur

## Aşama 2: İçerik akışı

- [x] Mimari ilkeler yazıldı (`app/AGENTS.md`, 9 Aralık): internetsiz
      çalışma, içerik koddan ayrı, içerik sürümleme, baştan Android uyumu,
      sade yapı, Expo Go sadece deneme için, test ve inceleme standardı,
      ücretli servis yok
- [x] Paket şeması ve kontrol kuralları (`app/FEED.md`); 5 karar önerildiği
      gibi alındı (9 Aralık)
- [x] Paket build ve doğrulama (`build_feed.py`), 16 test ve 3 konuluk
      örnek paket hazır (Codex, `app/CODEX_APP.md` Görev 2; 9 Aralık).
      Rapor: `app/REPORT_TASK2.md`
- [x] Claude'un incelemesi (10 Aralık): testler bende de geçti, çıktı
      tekrarlanabilir, kod onaylandı. Küçük notlar adım 5'e
- [x] Ayrılabilen fiiller: 1.144 eşleşme (Codex, Görev 10; 10 Aralık)
- [x] Şema genişletildi: yinelenen/önde duran ekler, ortak fiil ve farklı
      cümle parçaları destekleniyor; eksik 7 kayıt eklendi. Toplam 1.151
      grup, tam `--strict` build hatasız (Codex, Uygulama Görev 3;
      `app/REPORT_TASK3.md`)
- [ ] `fehlerkultur` B1'in sesi eski metni okuyor ("rief" → "berief"
      düzeltildi); Ocak seslendirmesinde yenilenecek
- [x] Web sitesi, uygulamanın indireceği dosyaları üretir: `build_site.py`
      artık `website/feed/v1/` yazıyor (101 konu, 12 MB, sıkıştırılmış 3 MB;
      sözlük konu dosyalarının içinde). Eksik kelime varsa build durur;
      kaldırılan konuların dosyaları silinir (10 Aralık)
- [ ] Bütün dosyaların indirilebildiğini doğrulayan kontrol
- [x] Seslerin barınması (13 Aralık): ayrı `daily-german-audio` deposu,
      GitHub Pages. Okuma sesleri ana depoda artık commit edilmiyor; adres
      tek yerde (`lesen_audio.py`), büyüyünce Cloudflare R2'ye taşınabilir
- [x] `daily-german-audio` yayında (13 Aralık): 303 ses, hepsi kontrol edildi
- [x] Ana depo push edildi (13 Aralık); site ve uygulama paketi sesleri
      yeni adresten çalıyor. Ana sitenin Pages ayarı "GitHub Actions"
      kalmalı (yanlışlıkla "Deploy from a branch" olunca site bozuldu)

## Aşama 3: Uygulama (iPhone)

- [x] 0. Okuma ekranı denemesi: 3 konu, seviye değiştirme, kelimeye
      dokunma, ses (Codex, `app/CODEX_APP.md` Görev 1). Sen iPhone'da
      denedin (11 Aralık): kelime anlamları iyi, his sorunu yok, React
      Native ile devam. Beğenilmeyen: renkler, düzen, metnin görünüşü;
      seviye konuya girmeden seçilmeli
- [x] 0b. Tasarım (iPhone denemesi: beğenildi, 11 Aralık): Athletic tarzı seçildi ve onaylandı (11 Aralık; taslak
      https://claude.ai/artifact/KHr3RzRBynHEByNZMXUUEc). Seviye konu
      listesinde, okurken başlıkta "A2 ▾"; çeviri dili ayarlardan; alt
      menü Lesen / Wörter / Einstellungen; fotoğraflar ve "Spiel" sekmesi
      sonraya. Codex'e verilebilir: `app/CODEX_APP.md` Görev 4
- [ ] 1. Proje kurulumu, gezinme, renkler ve yazı tipleri
- [x] 2. İçeriği indirme ve telefonda saklama, çevrimdışı çalışma (13 Aralık,
      Claude yazdı, Codex kredisi bitmişti; `app/REPORT_TASK5.md`). 103 konu
      ilk açılışta iner, sesler dinlerken önbelleğe alınır. iPhone: 103 konu
      yüklendi (13 Aralık)
- [x] 3. Yaşam alanına göre konu listesi (13 Aralık, Claude): metnin sonuna
      gelince seviye başına "✓ Gelesen"; son 7 günün açılmamış dersleri "NEU";
      alan simgeleri isimle eşleşiyor. iPhone: NEU (kırmızı) ve "✓ Gelesen"
      çalışıyor (13 Aralık)
- [ ] 4. Okuma ekranı: seviye değiştirme, kelimeye dokunma, kelime kaydetme
- [ ] 5. Ses oynatıcı
- [x] 6. Sorular (13 Aralık, Claude): metnin altında 3 soru, her soruya tek
      deneme, anında yeşil/kırmızı; üçü doğruysa "✓ Geschafft", değilse
      "Nochmal". Sorulardaki kelimelere de dokunulabiliyor. iPhone: çalışıyor
      (13 Aralık)
- [x] 7. Kaydedilen kelimeler ve kartlar (13 Aralık, Claude): Wörter'de "12
      Wörter heute fällig" ve Üben; ön yüz Almanca, arka yüz çeviri ve metindeki
      cümle; Gewusst 1-3-7-14-30 gün sonra, Nochmal aynı turda tekrar.
      iPhone: çalışıyor (13 Aralık)
- [ ] 8. Ayarlar: çeviri dili, yazı boyutu
- [x] 9. Yükleme, boş, çevrimdışı ve hata durumları (13 Aralık): çevrimdışı notu,
      yeni sürüm notu, kaydetme hataları; iPhone: çalışıyor

Her ekranı bir sonrakine geçmeden simülatörde göreceksin. Codex 2., 4. ve
7. adımdan sonra kodu inceler.

Yeni istekler (13 Aralık, kararlar alındı)
- [x] Sorular metin bitince: sonda „Fragen beantworten“ düğmesi (Codex, 14 Aralık; iPhone: çalışıyor)
- [x] Puan ve seri (Codex, 14 Aralık; iPhone: çalışıyor): doğru cevap +10 (her soru bir kez), 3/3 için +20, kartta
      Gewusst +2 (günde kelime başına bir kez); arka arkaya günler serisi (Codex)
- [x] Ses çalarken okunan cümle vurgulanır (Codex, 14 Aralık; Claude tarih/kısaltma düzeltmesi; iPhone: sesi takip ediyor); zamanlama MP3'lerdeki
      duraklamalardan çıkarılır (Codex)
- [x] Konu fotoğrafları: Unsplash, fotoğrafçı adıyla. Anahtar `.env` içinde;
      103 konunun hepsi için fotoğrafı sen seçtin (14 Aralık). Seçimler
      `lesen_bilder.json`'a yazılıyor, içerik paketi fotoğrafı taşıyor.
      Uygulama kısmı Codex tarafından yapıldı (15 Aralık): liste/okuma fotoğrafları,
      kaynak bağlantıları ve çevrimdışı önbellek; testler ve iOS paketleme geçti.
      Claude inceledi, iPhone: fotoğraflar ve kaynak satırı görünüyor (15 Aralık).
      Her konuya tek fotoğraf, bütün seviyelerde aynı (senin kararın).
      Yayından önce Unsplash "production" onayı (ücretsiz, ekran görüntüsü ister)

## Aşama 4: Gerçek kullanıcılarla test

- [ ] **SEN** Apple Developer hesabı (yılda 99 USD)
- [ ] TestFlight'a yükleme
- [ ] Almanca sınıfından ve arkadaşlardan 10–20 kişi dener
- [ ] Bulunan sorunların düzeltilmesi

## Aşama 5: App Store

- [x] İsim: **Lexicon Atlas** (13 Aralık; önce Lesezeit seçilmişti). Uygulama
      kimliği `com.doganncengiz.lexiconatlas`; App Store'da isim boşta mı, uygulama
      kaydı açılınca belli olur. Alt başlık önerisi: "Read German, A1–C1"
- [~] Simge (13 Aralık): lacivert üzerinde beyaz serif "L" ve kırmızı nokta;
      açılış ekranı beyaz. Ekran görüntüleri: mağaza hazırlığında
- [ ] Mağaza metni (İngilizce, Almanca)
- [ ] Gizlilik politikası sayfası
- [ ] **SEN** Mağazada görünecek iletişim e-postası
- [ ] Apple incelemesine gönderme ve yayın

## Aşama 6: Yayından sonra

- [ ] Her gün yeni konu (uygulama güncellemesi gerekmeden)
- [ ] Sürüm 2 adayları: dil bilgisi notları, Android, gelir modeli, koyu
      tema, konu fotoğrafları, "Spiel" sekmesi
- [~] Spiel soru bankası (şimdiden hazırlanıyor): A1–B2, seviye başına 12
      konu, test başına 10 soru (48 test, 480 soru), açıklamalar 6 dilde.
      Deneme testi (A2 Dativ edatları) birlikte oynandı, zorluk yerinde
      bulundu (11 Aralık). Codex: `CODEX_SPIEL.md` Görev 1 (4 deneme testi
      ve kontrol script'i)

## Web sitesi güncellemesi (planlandı 24 Aralık)

Codex yapar, Claude inceler. Ayrıntılar `CODEX_WEBSITE.md` içinde, sırayla:

- [x] W1. Eski 53 dersin alıştırmaları (9 Temmuz – 9 Eylül): çoktan seçmeli
      sorular, açıklamalar, örnek cevaplar, Lösungen sekmesi
- [x] W2. Okuma sayfasında (`lesen.html`) konu fotoğrafları ve fotoğrafçı adı
      (24 Aralık, Claude ile birlikte; açılır liste kaldı, fotoğraf metnin üstünde)
- [x] W3. Ana sayfada arama ve filtreler: başlık, kelime, dil bilgisi konusu,
      hafta içi / hafta sonu, alıştırması olanlar
- [x] W4. Kişisel ilerleme: "okundu" işareti, kelime kaydetme, kelime kartları
      ile tekrar sayfası (`wiederholen.html`), verileri dışa ve içe aktarma.
      Her şey ziyaretçinin kendi tarayıcısında kalır, hesap yok

## Codex görevleri

| Görev | Ne | Durum |
|---|---|---|
| 1 | 4 gündelik hayat konusu | bitti |
| 2 | 37 konunun gözden geçirilmesi | bitti |
| 3 | Resmî kaynaklarla doğrulama | bitti |
| 4 | 14 yeni konu | bitti |
| 5 | Sözlük denetimi | bitti |
| 6 | 15 yeni konu | bitti |
| 7 | 15 konunun sorularını seviyeye göre yazma | bitti |
| 8 | 918 yeni sözlük kaydının denetimi | bitti |
| 9 | Sorulardaki ve başlıklardaki kelimeler için sözlük kayıtları | bitti |
| 10 | Ayrılabilen fiiller (`lesen_trennbar.json`) | bitti |
| Uygulama 1 | Okuma ekranı denemesi (`app/CODEX_APP.md`) | bitti (11 Aralık), Claude onayladı; iPhone denemesi: beğenildi |
| Uygulama 2 | Paket build, kontrol, testler, örnek paket | bitti, Claude onayladı |
| Uygulama 3 | Ayrılabilen fiillerde şemaya sığmayan 46+7 eşleşme | bitti, Claude onayladı (24 test, strict build hatasız) |
| Uygulama 4 | Onaylanan tasarımın denemeye uygulanması | bitti (11 Aralık), Claude onayladı; iPhone denemesi: beğenildi |
| Uygulama 5 | İçeriği indirme, saklama, çevrimdışı (Claude yaptı; Codex kredisi yoktu) | bitti; iPhone: 103 konu yüklendi |
| Uygulama 6 | Claude'un adımlarının incelemesi ve TestFlight öncesi cila (kelime silme, sağdan sola, kilit ekranında ses) | bitti, Claude inceledi (13 Aralık): 10 bulgu düzeltildi, expo-doctor 20/20; Claude açılış hızını düzeltti (her açılışta 103 dosya okunmuyor). iPhone: çalışıyor |
| Uygulama 7 | Sorular metin bitince (düğme), puan ve günlük seri, sesle cümle takibi (duraklamalardan zamanlama) | bitti, Claude inceledi ve zamanlamayı düzeltti; iPhone: çalışıyor (14 Aralık) |
| Uygulama 8 | Liste ve okuma ekranında konu fotoğrafları, Unsplash kaynakları, önbellek | bitti (15 Aralık), Claude onayladı; iPhone: fotoğraflar ve kaynaklar görünüyor |
| Web 1 | Eski 53 dersin alıştırmaları (`CODEX_WEBSITE.md`) | bitti (24 Aralık), Claude inceledi: 3 soruda küçük düzeltme; artık 158 dersin hepsinde alıştırma var |
| Web 2 | Okuma sayfasında konu fotoğrafları | bitti (24 Aralık), Claude yaptı; masaüstü ve dar ekranda denendi |
| Web 3 | Ana sayfada arama ve filtreler | bitti (24 Aralık), Codex yaptı, Claude inceledi; dil bilgisi listesi 18 konuya toplandı |
| Web 4 | Okundu işareti, kelime kaydetme, tekrar sayfası | bitti (24 Aralık), Claude yaptı; tarayıcıda denendi |
| Spiel 1 | 4 deneme testi (A1, A2, B1, B2) ve `check_spiel.py` (`CODEX_SPIEL.md`) | bitti, Claude onayladı (11 Aralık) |
| Spiel 2 | Kalan 44 test, A2 düzeltmeleri | bitti, Claude onayladı (48 test, 480 soru) |
| Spiel 3 | Tahmin edilebilir soruların çeşitlendirilmesi | bitti, Claude onayladı (15 testte 73 soru değişti) |
