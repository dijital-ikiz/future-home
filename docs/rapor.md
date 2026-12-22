# Future Home — Yapay Zekâ Destekli Ev Dijital İkizi

**Proje Raporu (taslak)**

| Öğrenci No | Ad Soyad |
|---|---|
| 225260031 | İremsu PALA |
| 255260001 | Helin MENGÜLOĞUL |

---

## Özet

Future Home, evdeki elektrik tüketimini geçmiş faturalardan izlemek yerine evin dijital bir modeli üzerinde "Şunu değiştirirsem ne olur?" sorusunu denemeyi sağlayan bir web uygulamasıdır. Kullanıcı cihazlarını güç ve günlük kullanım süresiyle tanımlar; uygulama aylık tüketim ve maliyeti hesaplar, senaryoları mevcut durumla karşılaştırır ve sonuçları yapay zekâ ile sade Türkçeye çevirir.

> **[Doldurulacak — kullanıcı testinden sonra]** Testin temel bulgusu ve AR-GE sorusunun kısa cevabı.

## 1. Giriş

### 1.1 Problem

Elektrik faturası toplam tüketimi gösterir, ancak hangi cihazın ne kadar tükettiğini ve bir alışkanlık değişikliğinin faturayı ne kadar etkileyeceğini göstermez. Bu nedenle kullanıcı, bir değişikliğin değip değmeyeceğini önceden göremez.

### 1.2 Amaç

- Evdeki cihazları basit bir modelle temsil etmek,
- cihaz bazlı ve toplam tüketimi hesaplamak,
- değişiklikleri uygulamadan önce senaryo olarak denemek,
- sonuçları teknik olmayan bir dille açıklamak.

### 1.3 AR-GE sorusu

> Dijital ikiz ve yapay zekâ destekli gelecek senaryoları, kullanıcıların enerji tüketim alışkanlıklarını anlamalarını ve alternatif kullanım biçimlerinin etkilerini değerlendirmelerini kolaylaştırabilir mi?

### 1.4 Kapsam

Bu projedeki "dijital ikiz", kullanıcının girdiği cihaz bilgilerine dayanan **statik bir tüketim modelidir**. Sayaçtan veya sensörden canlı veri almaz.

## 2. Yöntem

### 2.1 Mimari

```
Cihaz tanımlama → Ev modeli → Tüketim hesabı → Senaryo karşılaştırma → Yapay zekâ yorumu
   (app.py)      (models.py)  (calculator.py)     (scenarios.py)          (advisor.py)
```

| Bileşen | Dosya | Görevi |
|---|---|---|
| Veri modeli | `core/models.py` | Cihaz ve ev, değer doğrulama, JSON kaydetme/yükleme |
| Hesaplama | `core/calculator.py` | Günlük/aylık kWh, maliyet, cihaz payları |
| Senaryo motoru | `core/scenarios.py` | Süre veya cihaz değiştirme, karşılaştırma |
| Yapay zekâ | `ai/advisor.py` | Hesaplanmış sonuçların yorumlanması |
| Arayüz | `app.py`, `ui.py`, `charts.py` | Giriş ekranları, özet, grafikler |
| Cihaz kütüphanesi | `data/devices.json` | 21 hazır cihaz |

### 2.2 Hesaplama modeli

```
Günlük tüketim (kWh) = Güç (W) × Günlük kullanım (saat) / 1000
Aylık tüketim (kWh)  = Günlük tüketim × 30
Aylık maliyet (TL)   = Aylık tüketim × Birim fiyat (TL/kWh)
```

Birim fiyatın varsayılan değeri 2,5 TL/kWh'tir ve kullanıcı tarafından değiştirilebilir. Kademeli tarife, vergi ve sabit ücretler hesaba katılmaz.

Kütüphanedeki güç ve süre değerleri yaklaşık ortalamalardır. Başvurulabilecek kaynaklar `docs/cihaz-kaynaklari.md` dosyasında listelenmiştir.

### 2.3 Senaryo motoru

İki tür değişiklik desteklenir: kullanım süresini değiştirmek ve bir cihazı başka bir cihazla değiştirmek. Senaryo, evin bir kopyası üzerinde uygulanır; mevcut ev değişmez. Sonuç kWh farkı, TL farkı ve yüzde değişim olarak gösterilir.

### 2.4 Yapay zekâ katmanı

Temel tasarım kararı, **yapay zekânın hesap yapmamasıdır**. Sayılar Python kodunda hesaplanır ve modele hazır olarak verilir; modelden yalnızca açıklama, alışkanlık yorumu ve öneri istenir. Böylece sayısal doğruluk test edilebilir kodda kalır.

- Kullanılan model: Google Gemini (`gemini-3.5-flash-lite`).
- API anahtarı ortam değişkeninden veya git'e girmeyen `secrets.toml` dosyasından okunur.
- Eksik anahtar, servis hatası, boş veya yarım yanıt durumunda kullanıcıya hata mesajı gösterilir.
- Modele cihaz adları, tüketim ve maliyet değerleri gönderilir.

Geliştirme sırasında `gemini-3.8-flash` ve `gemini-3.6-flash` modelleri yoğunluk nedeniyle yanıt vermediği için daha hafif olan `flash-lite` modeli seçilmiştir.

### 2.5 Teknolojiler

Python, Streamlit (arayüz), Plotly (grafikler), JSON (cihaz kütüphanesi), Google Gen AI SDK (yapay zekâ), pytest (test), Git ve GitHub (sürüm kontrolü).

### 2.6 Çalışma düzeni

İş, GitHub issue'larına bölünmüş; her issue için ayrı dal açılıp Pull Request ile birleştirme hedeflenmiştir.

## 3. Uygulama ve örnek sonuçlar

> **[Eklenecek]** Ekran görüntüleri: ana sayfa, cihaz ekleme, senaryo karşılaştırma, yapay zekâ yorumu.

Aşağıdaki sonuçlar uygulamadaki örnek ev için 2,5 TL/kWh birim fiyatla hesaplanmıştır. Gerçek bir haneye ait ölçüm değildir.

### 3.1 Mevcut tüketim

| Cihaz | Aylık kWh | Aylık TL | Pay |
|---|---:|---:|---:|
| Klima (inverter olmayan) | 144,0 | 360,00 | %50,8 |
| Buzdolabı (eski) | 48,0 | 120,00 | %16,9 |
| Çamaşır makinesi | 30,0 | 75,00 | %10,6 |
| Elektrikli fırın | 30,0 | 75,00 | %10,6 |
| Televizyon | 15,0 | 37,50 | %5,3 |
| Akkor ampul | 9,0 | 22,50 | %3,2 |
| Modem | 7,2 | 18,00 | %2,5 |
| **Toplam** | **283,2** | **708,00** | **%100** |

### 3.2 Senaryolar

Her senaryo mevcut duruma göre tek başına uygulanmıştır.

| Senaryo | Yeni aylık kWh | Aylık tasarruf | Değişim |
|---|---:|---:|---:|
| Klimayı günde 2 saat az kullanmak | 211,2 | 180,00 TL | %-25,4 |
| İnverter klimaya geçmek | 247,2 | 90,00 TL | %-12,7 |
| A+++ buzdolabına geçmek | 256,8 | 66,00 TL | %-9,3 |
| Akkor ampulü LED ile değiştirmek | 275,6 | 19,13 TL | %-2,7 |

Bu örnekte en büyük etki, yeni cihaz almadan yapılan klima süresi azaltmasından gelmektedir. Cihaz değiştirme senaryolarında satın alma maliyeti hesaba katılmamıştır.

## 4. Test ve doğrulama

Hesaplama, veri modeli, senaryo motoru, grafikler ve yapay zekâ katmanı için pytest testleri yazılmıştır. Yapay zekâ testleri sahte istemci kullanır, internet veya anahtar gerektirmez.

- `core/` klasörünün satır ve dal kapsamı %100'dür (testler PR #23'tedir).
- Gerçek Gemini çağrısı elle denenmiş ve yanıt alınmıştır.
- Yapay zekâ yorumlarının doğruluğu ve kalitesi sistematik olarak değerlendirilmemiştir.

> **[Güncellenecek]** Tüm dallar birleştikten sonra toplam test sayısı.

## 5. Kullanıcı testi (AR-GE)

> **[Doldurulacak — #11]**
>
> ### 5.1 Katılımcılar ve yöntem
> Katılımcı sayısı, seçim biçimi, verilen görevler, test süresi.
>
> ### 5.2 Anket soruları
>
> ### 5.3 Bulgular
> Sayısal sonuçlar, tablolar, katılımcı yorumları.
>
> ### 5.4 AR-GE sorusunun cevabı

## 6. Sınırlılıklar

- Tüketim, kullanıcının beyan ettiği güç ve süreye dayanır; ölçümle doğrulanmamıştır.
- Cihazların değişken güç çekişi (ör. klima kompresörü) ortalama tek bir değerle temsil edilir.
- Mevsimsel farklar ve kademeli tarife modellenmemiştir.
- Arayüzdeki ev bilgisi yalnızca oturum boyunca saklanır.
- Yapay zekâya sayı türetmemesi söylenir, ancak yanıt kod tarafında denetlenmez.
- Yapay zekâ servisinin ücretsiz katmanında yoğunluk ve kullanım sınırı yaşanabilir; gönderilen içerik Google tarafından ürün geliştirmede kullanılabilir.

## 7. Sonuç ve gelecek çalışmalar

Cihaz tanımlama, tüketim hesabı, senaryo karşılaştırma ve yapay zekâ yorumu çalışan tek bir uygulamada bir araya getirilmiştir.

> **[Doldurulacak]** Kullanıcı testine dayanan sonuç.

Olası geliştirmeler:

- Yapay zekânın önerdiği senaryoyu tek tıkla uygulama
- Evi kaydedip sonraki oturumda yükleme
- Güncel ve kademeli elektrik tarifesi desteği
- Akıllı priz veya sayaç verisiyle modelin beslenmesi

## Kaynakça

1. U.S. Department of Energy, *Estimating Appliance and Home Electronic Energy Use*. https://www.energy.gov/energysaver/estimating-appliance-and-home-electronic-energy-use
2. ENERGY STAR. https://www.energystar.gov
3. European Product Registry for Energy Labelling (EPREL). https://eprel.ec.europa.eu
4. Google, Gemini API belgeleri. https://ai.google.dev/gemini-api/docs

> **[Kontrol edilecek]** Kaynakları teslimden önce açıp doğrulayın, erişim tarihini ve dersin istediği atıf biçimini ekleyin.
