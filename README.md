# 🏠 Future Home — Yapay Zekâ Destekli Ev Dijital İkizi

> Evdeki enerji tüketimini yalnızca geçmiş faturalarla izlemek yerine, evin **dijital ikizi** üzerinde farklı gelecek senaryolarını deneyip sonuçlarını yapay zekâ ile yorumlayan bir sistem.

## 👥 Proje Ekibi

| Öğrenci No | Ad Soyad |
|---|---|
| 225260031 | İremsu PALA |
| 255260001 | Helin MENGÜLOĞUL |

---

## 🎯 Amaç

Kullanıcı evindeki elektrikli cihazları, bu cihazların güç değerlerini (W) ve günlük ortalama kullanım sürelerini tanımlar. Sistem bu bilgilerle evin dijital modelini oluşturur. Kullanıcı bu model üzerinde "Şunu değiştirirsem ne olur?" sorularını deneyebilir:

- Klimayı günde 2 saat daha az kullanırsam aylık tüketimim nasıl değişir?
- Mevcut ampulleri LED ampullerle değiştirirsem ne kadar tasarruf sağlarım?
- Belirli cihazların kullanım sürelerini azaltırsam gelecekteki tüketimim nasıl etkilenir?

## 🔬 AR-GE Sorusu

> Dijital ikiz ve yapay zekâ destekli gelecek senaryoları, kullanıcıların enerji tüketim alışkanlıklarını anlamalarını ve alternatif kullanım biçimlerinin etkilerini değerlendirmelerini kolaylaştırabilir mi?

---

## ⚙️ Sistem Bileşenleri

```
┌──────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐
│  Cihaz Tanımlama │ →  │  Dijital İkiz Modeli │ →  │  Senaryo Simülasyonu │
│  (kullanıcı girişi)   │  (cihaz listesi +    │    │  (mevcut vs. yeni    │
│                  │    │   tüketim hesabı)    │    │   durum karşılaştırma)│
└──────────────────┘    └──────────────────────┘    └──────────┬───────────┘
                                                               ↓
                                                ┌──────────────────────────┐
                                                │  Yapay Zekâ Katmanı      │
                                                │  • Sonuçları açıklama    │
                                                │  • Alışkanlık yorumlama  │
                                                │  • Alternatif senaryo    │
                                                │    önerme                │
                                                └──────────────────────────┘
```

### Temel hesaplama

```
Günlük tüketim (kWh) = Güç (W) × Günlük kullanım (saat) / 1000
Aylık tüketim (kWh)  = Günlük tüketim × 30
Aylık maliyet (TL)   = Aylık tüketim × Birim fiyat (TL/kWh)
```

Yapay zekâ hesaplama yapmaz; hesaplanan sonuçları kullanıcının anlayacağı dile çevirir, tüketim alışkanlıklarını yorumlar ve yeni senaryolar önerir.

---

## 🛠️ Önerilen Teknolojiler

| Katman | Teknoloji |
|---|---|
| Dil | Python 3.11+ |
| Arayüz | Streamlit |
| Veri | JSON / SQLite |
| Grafikler | Plotly |
| Yapay Zekâ | LLM API (ör. Claude / OpenAI) |
| Sürüm kontrolü | Git + GitHub |

*(Ekip kararına göre değiştirilebilir.)*

## 📁 Klasör Yapısı (planlanan)

```
future-home/
├── app.py                 # Streamlit arayüzü (giriş noktası)
├── core/
│   ├── models.py          # Cihaz ve Ev veri modelleri
│   ├── calculator.py      # Tüketim / maliyet hesapları
│   └── scenarios.py       # Senaryo motoru
├── ai/
│   └── advisor.py         # Yapay zekâ yorum ve öneri katmanı
├── data/
│   └── devices.json       # Örnek cihaz kütüphanesi
├── docs/                  # Rapor, AR-GE anketi, sunum
├── tests/
├── requirements.txt
└── README.md
```

## 🚀 Kurulum (geliştirme başladığında)

```bash
git clone https://github.com/dijital-ikiz/future-home.git
cd future-home
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash
pip install -r requirements.txt
streamlit run app.py
```

### 🤖 Yapay zekâ yorumu (Gemini)

Yorum butonları için herkes **kendi ücretsiz anahtarını** kullanır.

1. https://aistudio.google.com/apikey adresinden bir anahtar alın.
2. Proje klasöründe `.streamlit/secrets.toml` dosyasını oluşturup şu satırı yazın:

   ```toml
   GEMINI_API_KEY = "anahtarınız"
   ```

3. Uygulamayı yeniden başlatın: `python -m streamlit run app.py`
4. "Örnek evi yükle"ye, ardından "Tüketimimi yorumla"ya basın.

- Anahtarı koda, commit'e, PR yorumuna veya grup sohbetine yazmayın. `secrets.toml` git'e girmez.
- Ücretsiz katmanda Google, gönderilen içeriği ürünlerini geliştirmek için kullanabilir; kişisel bilgi yazmayın.
- Model yoğunsa hata alabilirsiniz; birkaç dakika sonra tekrar deneyin.

## 🌿 Çalışma Düzeni

- `main` dalı her zaman çalışır durumda tutulur.
- Her issue için ayrı dal açılır: `feature/<issue-no>-kisa-aciklama`
  (ör. `feature/3-tuketim-hesabi`)
- İş bitince Pull Request açılır, diğer ekip üyesi inceleyip birleştirir.
- Commit mesajları kısa ve açıklayıcı olur: `Tüketim hesaplama fonksiyonu eklendi (#3)`

## 🗓️ Yol Haritası

1. **Hafta 1–2:** Proje iskeleti, veri modeli, cihaz kütüphanesi
2. **Hafta 3–4:** Tüketim hesaplama + cihaz giriş arayüzü
3. **Hafta 5–6:** Senaryo motoru + karşılaştırma grafikleri
4. **Hafta 7–8:** Yapay zekâ entegrasyonu
5. **Hafta 9–10:** Kullanıcı testi (AR-GE anketi), rapor ve sunum
