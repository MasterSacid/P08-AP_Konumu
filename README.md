# P08 · AP odanın neresine konulmalı?

**BTÜ Kablosuz Ağlar · 2026–2027** · Ahmet Sacid Aktan ve İsmail Bilgin

[Final raporu (PDF)](P08-Final_Raporu.pdf) · [Ham ölçümler](P08_raw.csv) · [İstatistiksel özet](Analizor/results/P08_summary.csv) · [Deney matrisi](Teacher-validation/matrix.json)

20 × 12 metrelik bir odada 16 istemciyi sabit tutarak Wi-Fi erişim noktasını (AP) merkezde, kenarda ve köşede denedik. Merkezin en uzak istemciye olan mesafeyi azaltarak toplam veri aktarım hızını artırmasını bekledik.

**Merkez yerleşimi iki modelde de en yüksek ortalama hızı sağlamadı.** Kalibre edilmiş modelde (P1) köşe ile kenar arasındaki fark yalnızca **2,36 kbit/s** oldu. Bu yük altında toplam hız ve istemciler arasındaki adalet açısından üç yerleşim birbirine çok yakın sonuç verdi.

![Merkez, kenar ve köşe için P0 ve P1 modellerinde toplam throughput, paket teslim oranı, Jain indeksi ve gecikmenin karşılaştırması](Analizor/results/P08_comparison.png)

## Bulgular

Her satır aynı konumda yapılan beş koşunun ortalamasını gösterir. Birincil ölçüt, AP'ye ulaşan toplam IP trafiğinin hızıdır (aggregate throughput). Jain indeksinin 1'e yakın olması, istemcilerin birbirine yakın hızlar elde ettiğini gösterir.

| Model | AP konumu | Toplam hız (Mbps) | PDR (%) | Jain indeksi | Gecikme (ms) |
|---|---|---:|---:|---:|---:|
| P0 | Merkez | 32,6943 | 99,8560 | 0,9999984 | 4,016 |
| P0 | Kenar | 32,6958 | 99,8608 | 0,9999986 | 4,186 |
| P0 | Köşe | 32,6941 | 99,8554 | 0,9999986 | 4,006 |
| P1 | Merkez | 32,6929 | 99,8518 | 0,9999986 | 4,614 |
| P1 | Kenar | 32,6921 | 99,8494 | 0,9999984 | 4,683 |
| P1 | Köşe | 32,6945 | 99,8566 | 0,9999986 | 4,611 |

P0'dan P1'e geçildiğinde ortalama gecikme üç konumda da arttı. Artış konuma göre %11,9 ile %15,1 arasında değişti. Kaydedilen ölçümler bu artışın nedenini tek başına açıklamıyor.

**Sonucun sınırları.** Deney sabit trafik yükü altındaki performansı ölçüyor. Ağın maksimum kapasitesi, duvarlar, mobilyalar ve komşu ağların girişimi bu deneyin kapsamı dışında. Beş tekrardan elde edilen ortalamalar gerçek bir binada en iyi AP konumunu belirlemek için yeterli değil.

## İstemci bazlı sonuçlar

[ns-3 kaynağında](btu-calibrated-wifi.cc) FlowMonitor akışlarını kaynak IP adresi üzerinden istemci kimlikleriyle eşleştirdik. Her istemcinin gerçek konumunu, aldığı veri miktarından hesaplanan hızı ve paket teslim oranını (PDR) kaydettik. [Ham CSV](P08_raw.csv) her koşu için bir satır içerir. 26 ortak alan, 2 AP koordinatı ve 16 istemcinin her biri için 4 alan toplam 92 sütun oluşturur.

| Yayılım modeli | İstemci başına hız | Paket teslim oranı |
|---|---|---|
| P0 · Ders kitabı, n = 2 | [P0 hız haritası](Analizor/results/P0_throughput.png) | [P0 PDR haritası](Analizor/results/P0_pdr.png) |
| P1 · Sınıf kalibrasyonu, n = 0,489060 | [P1 hız haritası](Analizor/results/P1_throughput.png) | [P1 PDR haritası](Analizor/results/P1_pdr.png) |

Her hücre bir istemcinin beş koşudaki ortalamasını, kırmızı yıldız AP konumunu gösterir. Aynı metrik için iki model ortak renk ölçeği kullanır. Örneğin P1'de AP merkezden köşeye geçtiğinde STA 15'in AP'ye yatay uzaklığı 10,30 m'den 21,27 m'ye çıktı. Bu istemcinin ortalama hızı 2,0430 Mbps'den 2,0434 Mbps'ye değişti.

## Kayıtlı veriden grafikleri üretme

Simülasyonu tekrarlamadan grafikleri ve özet tabloyu oluşturmak için Linux veya macOS'ta proje kökünden çalıştırın. Depodaki PNG dosyaları Matplotlib 3.10.8 ile üretildi. Aşağıdaki komutlar Python 3.14.3 ve Matplotlib 3.11.2 ile de aynı özet CSV’yi üretti. Grafiklerin görünümü sürüme ve yazı tiplerine göre değişebilir.

```sh
python3 -m venv ../.venv-p08
source ../.venv-p08/bin/activate
python3 -m pip install matplotlib==3.11.2
python3 Analizor/scripts/heatmap.py
python3 Analizor/scripts/comparison.py
```

İki betik de kökteki `P08_raw.csv` dosyasını okur. [heatmap.py](Analizor/scripts/heatmap.py) dört ısı haritasını, [comparison.py](Analizor/scripts/comparison.py) karşılaştırma grafiğini ve altı satırlık özet tabloyu [Analizor/results](Analizor/results/) altında yeniler.

Özette `_mean` aritmetik ortalamayı, `_sd` örnek standart sapmasını, `_ci95` yaklaşık %95 güven aralığının yarı genişliğini gösterir. Grafikteki çizgiler dersin kullandığı **ortalama ± 1,96 × s / √5** aralığıdır.

## Kayıtlı sonuçları doğrulama

[Kabul testleri](Teacher-validation/test_p08.py) için Python standart kütüphanesi yeterlidir. Testler üç AP konumunu, sabit istemci koordinatlarını, 30 koşuyu ve 480 istemci ölçümünü denetler. İstemci hızlarının toplamıyla ağ hızı arasındaki mutlak fark en fazla 0,000001 Mbps olabilir. Testler ayrıca hatalı kayıtların reddedildiğini, pilot sonuçlarını, SHA-256 kayıtlarını ve iki özetin uyumunu kontrol eder.

```sh
python3 Teacher-validation/test_p08.py
```

Başarılı çalıştırmada `Ran 5 tests` ve `OK` görülür. Bu adım simülasyon başlatmaz.

## Deneyi baştan çalıştırma

### 1. Ortamı hazırlayın

Tam deney için Python 3.11+, C++ derleyicisi, CMake, Ninja ve ns-3.48 gerekir. [Deney betiği](Teacher-validation/run_experiment.py) ders deposunu ve ns-3 kaynaklarını proje klasörüyle aynı üst dizinde arar.

```text
çalışma-dizini/
├── P08-AP_Konumu/
├── btu-wireless-calibrated-ns3/
└── ns-3.48/
```

Projeyi klonladıktan sonra eksik bağımlılıkları kurmak için yukarıdaki üst dizinden başlayın. Ders deposunun kayıtlı deneyle aynı sürümünü kullanın.

```sh
git clone https://github.com/ifs5/btu-wireless-calibrated-ns3.git
git -C btu-wireless-calibrated-ns3 checkout a4dd4e139b664dd8917aefd61ecf1a5eb42f4e6e
curl -fLO https://www.nsnam.org/release/ns-3.48.tar.bz2
tar -xjf ns-3.48.tar.bz2
cd ns-3.48
./ns3 configure -d release --enable-examples --disable-tests \
  --enable-modules=core,network,mobility,wifi,internet,applications,flow-monitor
cd ../P08-AP_Konumu
```

Dersin çalıştırıcısı C++ kaynağını `ns-3.48/scratch/` altına kopyalar ve derler. Aynı adlı farklı bir kaynak varsa işlem durur. Devam etmeden önce dosyaları karşılaştırın ve varsa kendi değişikliklerinizi koruyun.

### 2. Pilotu ve ana koşuları yürütün

```sh
python3 Teacher-validation/run_experiment.py
```

Betik dersin Python araçlarını ve kalibrasyon dosyalarını geçici bir çalışma dizininde projenin C++ kaynağı ve deney matrisiyle bir araya getirir.

1. `run_matrix.py --dry-run` ile 30 koşunun planını çıkarır.
2. `student_pilot.py` ile merkez konumunda P0 ve P1 için birer pilot çalıştırır. Pilot başarısız olursa işlem durur.
3. `run_matrix.py` ile 3 konum × 2 model × 5 tekrar olmak üzere 30 ana koşuyu yürütür.
4. `validate_results.py` ile ham CSV'nin zorunlu alanlarını ve koşu kimliklerini denetler.
5. `aggregate_results.py` ile [ders özetini](Teacher-validation/P08_summary.csv) üretir.

Beş adım tamamlandığında [Teacher-validation](Teacher-validation/) içindeki pilot ve ana deney CSV'leri, iki manifest, [pilot kaydı](Teacher-validation/P08_pilot_check.json) ve ders özeti yenilenir. Kök dizindeki ham veri ve analiz sonuçları bu aşamada korunur.

### 3. Test edin, ardından analize aktarın

Yukarıdaki **Kayıtlı sonuçları doğrulama** adımını yeni deney için tekrarlayın. **Kopyalamadan önce testleri çalıştırın.** Ham veri testi yeni CSV'yi kökteki referansla bayt bayt karşılaştırır. Özet testi de ders özetini kayıtlı analiz özetiyle karşılaştırır. Hata alırsanız referans dosyalarını koruyarak farkı inceleyin.

İlk kullanımda **Kayıtlı veriden grafikleri üretme** bölümündeki sanal ortamı kurun. Aşağıdaki komutları yalnızca testler `OK` verdikten sonra çalıştırın. Kopyalama, [ana deney manifestinin](Teacher-validation/P08_raw.csv.manifest.json) doğruladığı dosyayı yerinde bırakır.

```sh
cp Teacher-validation/P08_raw.csv P08_raw.csv
source ../.venv-p08/bin/activate
python3 Analizor/scripts/heatmap.py
python3 Analizor/scripts/comparison.py
```

## Deney parametreleri

| Parametre | Değer |
|---|---|
| Oda ve istemciler | 20 × 12 m, sabit 4 × 4 ızgarada 16 STA |
| AP koordinatları (x, y) | Merkez (10, 6), kenar (10, 0.5), köşe (0.5, 0.5) m |
| Wi-Fi | 802.11ax, 5 GHz, 20 MHz, 18 dBm, IdealWifiManager |
| Trafik | Her STA'dan AP'ye 2 Mbps UDP, 1200 bayt uygulama verisi |
| Ölçüm | 10 saniye, seed `20261005`, run 1–5 |
| Yayılım | Log-distance, 1 m referans kaybı 46,427183 dB |

Toplam uygulama yükü 32 Mbps'tir. FlowMonitor IP ve UDP başlıklarını da saydığı için ölçülen IP trafiği yaklaşık 32,69 Mbps'e ulaşır.

[Dersin v2 kalibrasyonunda](https://github.com/ifs5/btu-wireless-calibrated-ns3/blob/a4dd4e139b664dd8917aefd61ecf1a5eb42f4e6e/docs/CLASSROOM_CALIBRATION_V2.md) beş grubun karma bant ölçümlerinden elde edilen medyan yol kaybı üssü 2,4 ve 5 GHz için ortak kabul edilir. Referans kaybı frekansa göre hesaplanır. P1 sonuçları bu varsayıma dayanır.

[Proje tanımı](https://github.com/ifs5/btu-wireless-calibrated-ns3/tree/a4dd4e139b664dd8917aefd61ecf1a5eb42f4e6e/projects/P08) · [Dersin başlangıç kodu](https://github.com/ifs5/btu-wireless-calibrated-ns3/blob/a4dd4e139b664dd8917aefd61ecf1a5eb42f4e6e/ns3/btu-calibrated-wifi.cc)
