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