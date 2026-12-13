# Future Home — Proje Dokümantasyonu

_Son güncelleme: 13 Aralık 2026_

## 1. Proje nedir?

Future Home, evdeki enerji tüketimini yalnızca geçmiş faturalarla izlemek yerine, evin **dijital ikizi** üzerinde "Şunu değiştirirsem ne olur?" senaryolarını deneyen ve sonuçları yapay zekâ ile yorumlayan bir sistemdir.

**Ekip:** İremsu PALA (225260031), Helin MENGÜLOĞUL (255260001)

## 2. Amaç ve AR-GE sorusu

Kullanıcı evindeki cihazları, güç değerlerini (W) ve günlük ortalama kullanım sürelerini tanımlar. Sistem bu bilgiyle evin dijital modelini kurar. Örnek sorular:

- Klimayı günde 2 saat daha az kullanırsam aylık tüketimim nasıl değişir?
- Ampulleri LED ile değiştirirsem ne kadar tasarruf ederim?
- Belirli cihazların süresini azaltırsam gelecekteki tüketimim nasıl etkilenir?

**AR-GE sorusu:** Dijital ikiz ve yapay zekâ destekli gelecek senaryoları, kullanıcıların enerji tüketim alışkanlıklarını anlamasını ve alternatif kullanım biçimlerinin etkilerini değerlendirmesini kolaylaştırabilir mi? Bu soru, projenin son aşamasındaki kullanıcı testi ve anketle yanıtlanacak.

## 3. Sistem nasıl çalışır?

```
Cihaz Tanımlama → Dijital İkiz Modeli → Senaryo Simülasyonu → Yapay Zekâ Katmanı
(kullanıcı girişi)  (cihaz listesi +     (mevcut vs. yeni      (açıklama, alışkanlık
                     tüketim hesabı)      durum karşılaştırma)   yorumu, öneri)
```

Temel hesaplama:

```
Günlük tüketim (kWh) = Güç (W) × Günlük kullanım (saat) / 1000
Aylık tüketim (kWh)  = Günlük tüketim × 30
Aylık maliyet (TL)   = Aylık tüketim × Birim fiyat (TL/kWh)
```

### Temel tasarım kararı: yapay zekâ hesap yapmaz

Tüm sayılar `core/` içinde, deterministik Python kodu ile hesaplanır. Yapay zekâ yalnızca hazır sonuçları sade Türkçeye çevirir, alışkanlıkları yorumlar ve yeni senaryolar önerir. Nedeni: LLM'ler aritmetikte hata yapabilir ve uydurma sayı üretebilir. Sayıların doğruluğu testlenebilir kodda, dil işi yapay zekâda kalır.

## 4. Teknolojiler ve neden

| Katman | Teknoloji | Gerekçe |
|---|---|---|
| Dil | Python 3.11+ | Hesaplama ve veri işi için sade, ekip tanıyor |
| Arayüz | Streamlit | Ayrı ön yüz yazmadan hızlıca etkileşimli arayüz |
| Veri | JSON (SQLite seçenek) | Küçük veri; dosya tabanlı, kurulum gerektirmez |
| Grafikler | Plotly | Etkileşimli, Streamlit ile uyumlu |
| Yapay zekâ | LLM API (Claude / `anthropic` paketi) | Sonuçları doğal dilde açıklama |
| Test | pytest | Hesaplamaların doğruluğunu güvenceye alma |
| Sürüm kontrolü | Git + GitHub | Dal + Pull Request ile ikili çalışma |

README'ye göre teknolojiler ekip kararıyla değiştirilebilir. LLM sağlayıcısı olarak şu an Claude varsayıldı.

## 5. Çalışma düzeni

- `main` her zaman çalışır durumda tutulur.
- Her issue için ayrı dal: `feature/<issue-no>-kisa-aciklama`
- İş bitince Pull Request açılır, diğer ekip üyesi inceleyip birleştirir.
- Commit mesajları kısa ve açıklayıcı olur, issue numarasıyla biter: `Tüketim hesaplama fonksiyonu eklendi (#3)`

## 6. Projede şimdiye kadar ne yapıldı?

### 6.1 Dal ve issue'lardan önce (6–11 Aralık, ilk depo)

Çalışma ilk olarak ayrı bir depoda yürütüldü; bu depo şimdi `eski` adıyla bir uzak depo olarak duruyor (`dijital-ikiz/future-home-eski`). Orada:

- 6–7 Aralık: depo kuruldu, proje tanımını içeren README yazıldı.
- 8 Aralık: iskelet (bağımlılıklar, `.gitignore`, `.env` örneği); `Device`/`House` veri modeli, cihaz kütüphanesi ve örnek ev.
- 10–11 Aralık: `data/` ve `docs/` klasörleri; tüketim hesaplama motoru ve testleri; **senaryo motoru** (süre değiştirme, cihaz değiştirme, karşılaştırma, otomatik öneri); **yapay zekâ yorum katmanı** (API anahtarı yoksa kural tabanlı yedek açıklama veren).

Bu depoda #1–#5 issue'ları için dallar açılıp #1 ve #2 birleştirildi. #6–#8 (arayüz, AR-GE) dalları açıldı ama içlerinde henüz iş yok.

### 6.2 Bu depo (`dijital-ikiz/future-home`)

Çalışma 11 Aralık'ta bu depoya, README'deki yol haritasına göre **sıfırdan, temiz geçmişle** taşındı. Yani `main` yalnızca proje README'sini içerir; eski depodaki kod buraya birleştirilmedi, issue'lar yeniden açılıp iş dal dal yeniden yapılıyor.

12 issue açıldı ve ikiye bölündü:

| # | Konu | Sorumlu | Hafta | Durum |
|---|---|---|---|---|
| 1 | Proje iskeleti ve klasör yapısı | Helin | 1–2 | PR #13 açık |
| 2 | Cihaz ve Ev veri modelleri (`models.py`) | İremsu | 1–2 | PR #14 açık |
| 3 | Tüketim ve maliyet hesabı (`calculator.py`) | Helin | 3–4 | PR #15 açık (base: #2'nin dalı) |
| 4 | Örnek cihaz kütüphanesi (`devices.json`) | İremsu | 1–2 | Başlanmadı |
| 5 | Cihaz giriş arayüzü (Streamlit) | İremsu | 3–4 | Başlanmadı |
| 6 | Senaryo motoru (`scenarios.py`) | Helin | 5–6 | Başlanmadı |
| 7 | Karşılaştırma grafikleri (Plotly) | İremsu | 5–6 | Başlanmadı |
| 8 | Yapay zekâ katmanı (`advisor.py`) | Helin | 7–8 | Başlanmadı |
| 9 | Birim testler | Helin | 3–8 | Başlanmadı |
| 10 | AI yorumlarını arayüze entegre etme | İremsu | 7–8 | Başlanmadı |
| 11 | AR-GE anketi ve kullanıcı testi | İremsu | 9–10 | Başlanmadı |
| 12 | Rapor ve sunum | Helin | 9–10 | Başlanmadı |

Hiçbir PR henüz birleşmedi. Sıra: #13 → #14 → #15.

## 7. Klasör yapısı

```
future-home/
├── app.py               # Streamlit arayüzü (giriş noktası)
├── core/
│   ├── models.py        # Cihaz ve Ev veri modelleri
│   ├── calculator.py    # Tüketim / maliyet hesapları
│   └── scenarios.py     # Senaryo motoru
├── ai/advisor.py        # Yapay zekâ yorum ve öneri katmanı
├── data/devices.json    # Örnek cihaz kütüphanesi
├── docs/                # Rapor, AR-GE anketi, sunum
├── tests/
├── requirements.txt
└── README.md
```

## 8. Yol haritası

- Hafta 1–2: proje iskeleti, veri modeli, cihaz kütüphanesi
- Hafta 3–4: tüketim hesabı + cihaz giriş arayüzü
- Hafta 5–6: senaryo motoru + karşılaştırma grafikleri
- Hafta 7–8: yapay zekâ entegrasyonu
- Hafta 9–10: kullanıcı testi (AR-GE anketi), rapor, sunum

## 9. Açık konular

- Varsayılan elektrik birim fiyatı (şu an 2,5 TL/kWh) gerçek tarifeyle güncellenmeli.
- Eski depodaki senaryo motoru ve yapay zekâ kodundan bu depoda yararlanılıp yararlanılmayacağına karar verilmeli.
- Veri depolama: yalnızca JSON mu, SQLite de eklenecek mi?
