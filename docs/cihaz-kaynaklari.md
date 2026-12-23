# Cihaz kütüphanesi: değerler ve kaynaklar

`data/devices.json` dosyasındaki güç (W) ve günlük kullanım (saat) değerleri,
tipik ev cihazları için **yaklaşık ortalamalardır**. Gerçek değer markaya, modele
ve kullanıma göre değişir; kullanıcı arayüzde kendi değerini girebilir.

## Nasıl okunmalı
- **power_w:** Cihazın çalışırken çektiği ortalama güç (watt).
- **hours_per_day:** Cihazın gerçekten enerji çektiği günlük süre (saat).
  Buzdolabı prize 24 saat takılıdır ama motoru günde yaklaşık 8 saat çalışır,
  bu yüzden 8 saat yazıldı. Klima, çamaşır makinesi gibi cihazlarda da güç
  sürekli sabit değildir; değer ortalamadır.

## Kaynaklar
1. U.S. Department of Energy — *Estimating Appliance and Home Electronic Energy Use*
   https://www.energy.gov/energysaver/estimating-appliance-and-home-electronic-energy-use
2. ENERGY STAR — ürün sayfaları (aydınlatma, buzdolabı, klima)
   https://www.energystar.gov
3. Avrupa Birliği ürün enerji etiketi veritabanı (EPREL) — model bazında yıllık tüketim
   https://eprel.ec.europa.eu
4. Cihazların üzerindeki etiket / kullanım kılavuzundaki güç değeri

## Karşılaştırma çiftleri
Senaryo motorunda "verimli muadiline geçersem ne olur?" sorusu için:

| Mevcut | Verimli muadil |
|---|---|
| Akkor ampul (60 W) | LED ampul (9 W) |
| Floresan ampul (15 W) | LED ampul (9 W) |
| Buzdolabı, eski (200 W) | Buzdolabı, A+++ (90 W) |
| Klima, inverter olmayan (1200 W) | Klima, inverter (900 W) |

## Akıllı önerilerde kullanılan değerler (Issue #29)
Bu alanlar `data/devices.json` içindedir ve yalnızca öneri hesabında kullanılır.

- **price_tl:** Verimli cihazın **örnek** fiyatı. Piyasa araştırması değildir; geri ödeme
  süresini göstermek için konmuştur. Kullanıcı arayüzde kendi fiyatını yazar.
- **standby_w:** Cihaz kapalıyken ama fişe takılıyken çektiği güç (W). Yaklaşık değerdir;
  yeni cihazlarda genelde daha düşüktür.

| Cihaz | Bekleme gücü | Dayanak |
|---|---|---|
| Masaüstü bilgisayar | 2,8 W | LBNL Standby Power Summary Table, kapalı masaüstü ortalaması |
| Mikrodalga fırın | 2,8 W | LBNL ölçümlerinde 7 cihazın ortalaması |
| Televizyon | 3,0 W | Kumandayla kapatılmış tüplü TV ortalaması 3,06 W (LBNL tablosunun üçüncü taraf kopyası) |
| Dizüstü bilgisayar | 4,4 W | Prizde kalan adaptör ortalaması 4,42 W (aynı kopya) |

Kaynak: Lawrence Berkeley National Laboratory, *Standby Power* — https://standby.lbl.gov
(tablonun kopyası: https://open4energy.com/forum/hc/pwr/vampire_table)

**Üç zamanlı tarife:** gündüz 06-17, puant 17-22, gece 22-06. Uygulamadaki üç birim fiyat
örnektir; güncel değerler EPDK tarife tablolarından ya da faturadan alınmalıdır.

**Geri ödeme süresi** = cihaz fiyatı / yıllık tasarruf (yıl 365 gün). Faiz, fiyat artışı ve
cihaz ömrü hesaba katılmaz.

## Karbon ayak izi (Issue #30)
**Karbon (kg CO₂ eşdeğeri) = tüketim (kWh) × 0,469**

| Türkiye, 2023 | t CO₂/MWh | t CO₂ eşd./MWh |
|---|---|---|
| **Dağıtım hattından bağlı tüketim noktası (kullanılan)** | 0,465 | **0,469** |
| İletim hattından bağlı tüketim noktası | 0,433 | 0,436 |
| Türkiye geneli elektrik üretimi | 0,430 | 0,434 |

- 1 t/MWh = 1 kg/kWh olduğu için değer doğrudan kullanılır.
- Evler dağıtım hattına bağlı olduğundan bu satır seçildi. Eşdeğer (eşd.) değer diğer sera
  gazlarını da içerir.
- Katsayı yıllık ortalamadır. Bu yüzden elektriğin hangi saatte kullanıldığı hesabı
  değiştirmez; gece çalıştırma önerisi karbon azaltımı olarak gösterilmez.
- Yalnızca kullanım sırasındaki elektrik hesaba katılır; cihazların üretimi ve taşınması
  katılmaz.

Kaynak: T.C. Enerji ve Tabii Kaynaklar Bakanlığı, *Türkiye Elektrik Üretimi ve Elektrik
Tüketim Noktası Emisyon Faktörleri Bilgi Formu* (2023) —
[PDF](https://enerji.gov.tr/Media/Dizin/EVCED/tr/%C3%87evreVe%C4%B0klim/%C4%B0klimDe%C4%9Fi%C5%9Fikli%C4%9Fi/EmisyonFaktorleri/2023_Turkiye_Elektrik_UretimiveElektrik_Tuketim_Noktasi_Emisyon_Faktorleri.pdf)