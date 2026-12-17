# AI Kullanım Beyanı (`AI_USAGE.md`)

**P08 — AP odanın neresine konulmalı?**

## Kayıt 1 — CSV analizi ve grafikler

- **Araç:** Claude Code
- **Tarih:** 17 Aralık 2026
- **Amaç:** Ham simülasyon verilerinden istemci bazlı ısı haritaları ve ağ performansı karşılaştırmaları üretmek.
- **Etkilenen dosya / analiz:** [heatmap.py](Analizor/scripts/heatmap.py), [comparison.py](Analizor/scripts/comparison.py) ve [analiz çıktıları](Analizor/results/).
- **AI ne önerdi?** Codex, Python betiklerini yazdı. Betikler her istemcinin beş tekrardaki ölçümlerini ortalıyor, P0 ve P1 haritalarında aynı metrik için ortak renk ölçeği kullanıyor ve altı senaryonun istatistiklerini hesaplıyor.
- **Nasıl doğruladık?** [Ham CSV](P08_raw.csv) üzerinden beş grafiği ve özet tabloyu yeniden ürettik. Analiz özeti ile eğitmenin betiğinin ürettiği özetteki 72 istatistik, yuvarlama için tanınan 0,0000005 toleransı içinde eşleşti.
- **İnsan tarafından yapılan değişiklik / karar:** İstemci hızlarını ve paket teslim oranlarını oda planı üzerinde, ağ genelindeki dört metriği ise tek bir karşılaştırma grafiğinde göstermeyi seçtik.

## Kayıt 2 — Deney adımlarının tek komutla yürütülmesi

- **Araç:** OpenAI Codex
- **Tarih:** 15 Aralık 2026
- **Amaç:** Eğitmenin zorunlu tuttuğu deney adımlarını doğru sırada ve tek komutla çalıştırmak.
- **Etkilenen dosya / analiz:** [run_experiment.py](Teacher-validation/run_experiment.py).
- **AI ne önerdi?** Codex, eğitmenin betiklerini geçici bir dizinde proje kaynağı ve deney matrisiyle bir araya getiren Python betiğini yazdı. Betik sırasıyla koşu planını, P0/P1 pilotunu, 30 ana koşuyu, CSV doğrulamasını ve özetlemeyi yürütüyor. Bir adım başarısız olursa işlem duruyor.
- **Nasıl doğruladık?** [Pilot kaydı](Teacher-validation/P08_pilot_check.json) iki pilotun geçtiğini, [ana deney kaydı](Teacher-validation/P08_raw.csv.manifest.json) 30 koşunun tamamlandığını gösteriyor. Kabul testleri ham CSV, C++ kaynağı ve ana matrisin SHA-256 değerlerini kayıtlarla karşılaştırdı.
- **İnsan tarafından yapılan değişiklik / karar:** Eğitmenin betiklerini ve matrisini koruduk. P08 kabul testlerini ayrı çalıştırmaya ve doğrulama sonrasında ham CSV'yi analiz için proje köküne elle kopyalamaya karar verdik.

## Kayıt 3 — P08 kabul testleri

- **Araç:** OpenAI Codex
- **Tarih:** 15 Aralık 2026
- **Amaç:** Grubun belirlediği kontrolleri otomatikleştirmek ve hatalı kayıtların yakalandığını sınamak.
- **Etkilenen dosya / analiz:** [test_p08.py](Teacher-validation/test_p08.py).
- **AI ne önerdi?** İstediğimiz testleri Codex'e tarif ettik. Codex, bu kontrolleri Python'un `unittest` modülüyle yazdı. Ayrıca özet testindeki klasör yolunu depodaki `Analizor` adıyla eşleştirdi.
- **Nasıl doğruladık?** `python3 Teacher-validation/test_p08.py` komutuyla beş testin tamamı geçti. Bellekte oluşturulan yanlış AP ve STA koordinatları, geçersiz PDR, tutarsız hız toplamı ve eksik istemci alanı örnekleri beklendiği gibi reddedildi.
- **İnsan tarafından yapılan değişiklik / karar:** Üç AP konumunun, sabit 16 istemcinin, koşu sayısının ve istemci hızları toplamının ağ hızıyla uyumunun kontrol edilmesini istedik. Yeni sonuçların önceki kayıtlarla karşılaştırılmasını da test kapsamına aldık.

## Kayıt 4 — Eğitmenin deposunun incelenmesi

- **Araç:** Claude Code - OpenAI Codex
- **Tarih:** 11 Aralık 2026
- **Amaç:** P08'in kapsamını anlamak ve yapılacak işleri belirlemek.
- **Etkilenen dosya / analiz:** Eğitmenin [P08 görev tanımı](https://github.com/ifs5/btu-wireless-calibrated-ns3/blob/a4dd4e139b664dd8917aefd61ecf1a5eb42f4e6e/projects/P08/STUDENT_TASKS.md), deney matrisi, başlangıç kodu ve pilot yönergesi.
- **AI ne önerdi?** Codex ajanı - Claude Code eğitmenin orijinal deposunu inceledi. Hazır gelen ağ kurulumunu, grubun geliştireceği istemci ölçümlerini, kabul testlerini ve performans haritalarını ayrı ayrı açıkladı.
- **Nasıl doğruladık?** Belirlenen adımları görev tanımıyla karşılaştırdık. [Proje matrisi](Teacher-validation/matrix.json) ile eğitmenin `a4dd4e1` sürümündeki P08 matrisi bayt düzeyinde eşleşti.
- **İnsan tarafından yapılan değişiklik / karar:** Zorunlu 30 koşuyu değiştirmeden istemci bazlı ölçüm, doğrulama ve analiz adımlarını bu deney düzeni üzerine kurduk.


## Kayıt 5 — README dosyasının hazırlanması

- **Araç:** OpenAI Codex
- **Tarih:** 17 Aralık 2026
- **Amaç:** Projenin sonuçlarını, kurulumunu ve yeniden çalıştırma adımlarını tek yerde açıklamak.
- **Etkilenen dosya / analiz:** [README.md](README.md).
- **AI ne önerdi?** Codex, deponun güncel sürümünü, final raporunu ve analiz çıktılarını inceleyerek README dosyasını oluşturdu. Kayıtlı veriden grafik üretme ve simülasyonu baştan çalıştırma adımlarını ayrı anlattı.
- **Nasıl doğruladık?** Dosya bağlantılarını depo içeriğiyle karşılaştırdık. Analiz komutları kayıtlı ham veriden aynı özet CSV'yi üretti. Klasör adı düzeltildikten sonra beş kabul testi sembolik bağlantı olmadan geçti.
- **İnsan tarafından yapılan değişiklik / karar:** Geçici bir sembolik bağlantı kullanmak yerine test kodundaki dosya yolunun düzeltilmesini istedik. README'deki çalıştırma adımlarını bu karara göre güncelledik.
