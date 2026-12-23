Kullanıcı anketi (Issue #11)
AR-GE sorusu: Dijital ikiz ve yapay zekâ destekli gelecek senaryoları, kullanıcıların enerji tüketim alışkanlıklarını anlamalarını ve alternatif kullanım biçimlerinin etkilerini değerlendirmelerini kolaylaştırabilir mi?

Yöntem
Çevrim içi anket; tek grup, önce-sonra karşılaştırması. Katılımcılar uygulamayı kullanmaz. Örnek bir ev hakkındaki soruları önce tahminle yanıtlar, sonra uygulamanın aynı eve ait altı ekran görüntüsüne bakarak yeniden yanıtlar.

Ne ölçülüyor	Sorular
Örnek ev hakkında doğru yanıt sayısı	B1-B5, önce ve sonra
Kendi değerlendirmesi	T1-T4, önce ve sonra
Ekranların, senaryonun, yapay zekâ yorumunun, ev görünümünün ve karbon bilgisinin katkısı	U1-U9, yalnızca sonra
Görüşler	A1-A3
Soruların tam metni form.gs, ekranlar gorseller/ içindedir.

Katılımcılar
18 yaş üstü, uygulamayı daha önce görmemiş kişiler. Projede çalışanlar katılmaz.
Hedef en az 20-30 kişi. Farklı yaşlardan ve faturayla ilgilenen/ilgilenmeyen kişilerden seçin.
Ad, e-posta ya da katılımcı kodu toplanmaz.
Uygulama adımları
gorseller/ içindeki altı görsel main dalında olmalı. 4-yapay-zeka.png, demo evinde (708.00 TL) "Önerileri yorumla" ile alınan gerçek Gemini yanıtının ekran görüntüsüdür; yanıt düzeltilmez ya da yeniden yazılmaz.
https://script.google.com adresinde yeni proje açın, form.gs içeriğini yapıştırın, formuOlustur fonksiyonunu bir kez çalıştırın. Bağlantılar yürütme günlüğünde yazar.
Formu telefonda ve bilgisayarda deneyin; ekranlar okunuyor mu bakın.
Bir iki kişiyle pilot yapın, gerekirse düzeltin. Deneme ve pilot yanıtlarını silin.
Katılımcı bağlantısını paylaşın. İlk gerçek yanıttan sonra soruları değiştirmeyin.
Cevap anahtarı
Soru	Doğru yanıt	Hesap	Ekran
B1	Klima	144 kWh, toplamın %50,8'i	1
B2	700 TL	283,2 kWh × 2,5 = 708 TL	1
B3	180 TL	1,2 kW × 2 saat × 30 × 2,5	2
B4	Klimayı günde 1 saat az kullanmak	90 TL; buzdolabı 66, ampul 19, televizyon 7,5 TL	3
B5	20 yıldan uzun	Ayda 90 TL tasarrufla yaklaşık 32 yıl	3
Sonuçları çıkarma
Google Forms > Yanıtlar > E-Tablolar'da görüntüle > Dosya > İndir > CSV. Sonra:

python docs/anket/analiz.py ~/Downloads/yanitlar.csv
Çıktı, docs/rapor.md dosyasının 5.3 bölümüne yapıştırılabilecek tablolardır. Ham yanıt dosyasını depoya eklemeyin.

Yorumlarken
Sonuç ne çıkarsa onu yazın; artmayan ya da azalan maddeler de rapora girer.
Bu anket kullanılabilirliği ölçmez, çünkü kimse uygulamayı kullanmadı. Ekranların sunduğu bilginin anlaşılmasını ve etkisini gösterir. Raporda "kullanıcı testi" yerine "ekran görüntülü anket" deyin.
Yanıtlar ekranlarda yazdığı için "sonra" doğru sayısının artması beklenir. Bu artış, bilginin ekranlardan doğru okunabildiğini gösterir; kalıcı öğrenmeyi ya da davranış değişikliğini değil.
Kişinin kendi evi değil, örnek bir ev kullanıldı. "Kendi alışkanlıklarını anlama" yalnızca T1-T4 ve A3 ile dolaylı olarak görülür.
Kontrol grubu yok, katılımcılar rastgele seçilmedi; sonuçlar genellenmez.
