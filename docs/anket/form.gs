/**
 * Future Home anketi: Google Forms'u oluşturur (Issue #11).
 *
 * Kullanım: script.google.com > Yeni proje > bu dosyanın tamamını yapıştırın > Çalıştır.
 * Form bağlantıları "Yürütme günlüğü"nde yazar.
 * Görseller GitHub'daki docs/anket/gorseller klasöründen alınır; önce oraya (main) eklenmiş olmalı.
 *
 * Soru başındaki kodları (Ö-B1 gibi) değiştirmeyin; analiz.py soruları bu kodlarla bulur.
 */
var GORSEL_ADRESI = 'https://raw.githubusercontent.com/dijital-ikiz/future-home/main/docs/anket/gorseller/';
var GORSELLER = [
  ['1-fatura.png', 'Ekran 1: Evin aylık faturası ve cihazların payı'],
  ['2-senaryo.png', 'Ekran 2: "Klimayı günde 4 saat yerine 2 saat kullanırsam ne olur?"'],
  ['3-oneriler.png', 'Ekran 3: Eve özel öneriler, aylık kazançları ve yeni cihazın kendini ödeme süresi'],
  ['4-yapay-zeka.png', 'Ekran 4: Yapay zekânın öneriler için yazdığı yorum'],
  ['5-ev.png', 'Ekran 5: Evin dijital ikizi. Çok tüketen oda daha parlak görünür'],
  ['6-karbon.png', 'Ekran 6: Evin karbon ayak izi ve aylık özeti']
];

var EV = 'Örnek ev (elektrik 2,5 TL/kWh, bir ay 30 gün):\n' +
  '- Klima (inverter olmayan): 1200 W, günde 4 saat\n' +
  '- Buzdolabı (eski): 200 W, günde 8 saat çalışıyor\n' +
  '- Çamaşır makinesi: 1000 W, günde 1 saat\n' +
  '- Elektrikli fırın: 2000 W, günde yarım saat\n' +
  '- Televizyon: 100 W, günde 5 saat\n' +
  '- Akkor ampul: 60 W, günde 5 saat\n' +
  '- Modem: 10 W, günde 24 saat';

var BILMIYORUM = 'Bilmiyorum';

// Ekranlar görülmeden önce ve sonra aynen sorulur
var BILGI = [
  ['B1', 'Bu evde en çok elektriği hangi cihaz tüketir?',
    ['Klima', 'Buzdolabı', 'Elektrikli fırın', 'Çamaşır makinesi']],
  ['B2', 'Bu evin aylık elektrik faturası yaklaşık ne kadardır?',
    ['300 TL', '500 TL', '700 TL', '1000 TL']],
  ['B3', 'Klima günde 2 saat az kullanılırsa ayda yaklaşık ne kadar tasarruf edilir?',
    ['45 TL', '90 TL', '180 TL', '360 TL']],
  ['B4', 'Hangisi aylık faturayı en çok düşürür?',
    ['Eski buzdolabını A+++ buzdolabıyla değiştirmek', 'Akkor ampulü LED ampulle değiştirmek',
     'Klimayı günde 1 saat az kullanmak', 'Televizyonu günde 1 saat az kullanmak']],
  ['B5', 'Bu evdeki klimanın yerine 35.000 TL\'ye inverter klima alınırsa, klima kendini elektrik tasarrufuyla yaklaşık ne kadar sürede öder?',
    ['2 yıldan kısa', '2-10 yıl', '10-20 yıl', '20 yıldan uzun']]
];

var TUTUM = [
  ['T1', 'Bir evde en çok elektriği hangi cihazların tükettiği hakkında fikrim var.'],
  ['T2', 'Bir alışkanlığı değiştirmenin faturayı ne kadar etkileyeceğini tahmin edebilirim.'],
  ['T3', 'Elektrikten tasarruf etmek istesem nereden başlayacağımı biliyorum.'],
  ['T4', 'Verimli bir cihaz almanın parasına değip değmeyeceğini değerlendirebilirim.']
];

var EKRANLAR = [
  ['U1', 'Ekranlarda gösterilenleri anlamak kolaydı.'],
  ['U2', 'Senaryo sonucunu görmek (Ekran 2), bir değişikliğin etkisini anlamamı kolaylaştırdı.'],
  ['U3', 'Yapay zekâ yorumu (Ekran 4) anlaşılırdı.'],
  ['U4', 'Yapay zekâ yorumu, diğer ekranlardaki sayılara ek bir fayda sağladı.'],
  ['U5', 'Buna benzer önerileri kendi evimde uygulayabilirim.'],
  ['U6', 'Ekranlarda gösterilen sayılara güvendim.'],
  ['U7', 'Böyle bir uygulamayı kendi evim için kullanmak isterim.'],
  ['U8', 'Ev görünümü (Ekran 5), hangi odanın daha çok tükettiğini anlamamı kolaylaştırdı.'],
  ['U9', 'Karbon ayak izini görmek (Ekran 6), tüketimin çevreye etkisini anlamamı kolaylaştırdı.']
];

function formuOlustur() {
  var gorseller = gorselleriAl();  // eksik görsel varsa form hiç oluşturulmadan durur

  var form = FormApp.create('Future Home anketi');
  form.setDescription(
    'Bu anket, evdeki elektrik tüketimini gösteren Future Home adlı öğrenci projesini değerlendirmek için ' +
    'yapılıyor. Yaklaşık 8 dakika sürer. Uygulamayı kullanmanız gerekmez; ekran görüntülerini form içinde ' +
    'göreceksiniz. Adınız ve e-posta adresiniz istenmez. Yanıtlar toplu olarak proje raporunda ve olası bir ' +
    'makalede kullanılır. İstediğiniz an bırakabilirsiniz. Sizi değil, uygulamayı değerlendiriyoruz.');
  form.setCollectEmail(false);
  form.setProgressBar(true);

  secim(form, 'ONAY', 'Bilgilendirmeyi okudum, 18 yaşından büyüğüm ve gönüllü olarak katılıyorum.', ['Evet']);
  secim(form, 'D1', 'Yaş aralığınız', ['18-24', '25-34', '35-49', '50 ve üzeri']);
  secim(form, 'D2', 'Evinizin elektrik faturasıyla kim ilgilenir?', ['Ben', 'Ben ve başkası birlikte', 'Başkası']);
  secim(form, 'D3', 'Elektrik faturanızı ne sıklıkla incelersiniz?', ['Her ay', 'Ara sıra', 'Hiç']);

  sayfa(form, '1. Sizin fikriniz', '1: hiç katılmıyorum, 5: tamamen katılıyorum.');
  olcekler(form, 'Ö-', TUTUM);
  sayfa(form, '2. Örnek ev: tahmin edin',
    EV + '\n\nHesap yapmadan ve internete bakmadan tahmin edin. Emin değilseniz "Bilmiyorum" seçin. ' +
    'Sonraki sayfaya geçtikten sonra buraya dönüp yanıtlarınızı değiştirmeyin.');
  bilgi(form, 'Ö-');

  sayfa(form, '3. Aynı ev Future Home uygulamasında',
    'Aşağıdaki altı ekran aynı örnek eve ait. İnceleyin, sonra altlarındaki soruları ekranlara bakarak ' +
    'yanıtlayın. Sorular öncekiyle aynı. Cihaz fiyatları örnektir.');
  gorseller.forEach(function (g) {
    form.addImageItem().setTitle(g[1]).setImage(g[0]).setAlignment(FormApp.Alignment.CENTER).setWidth(700);
  });
  bilgi(form, 'S-');

  sayfa(form, '4. Şimdi ne düşünüyorsunuz?', '1: hiç katılmıyorum, 5: tamamen katılıyorum.');
  olcekler(form, 'S-', TUTUM);
  olcekler(form, '', EKRANLAR);
  form.addParagraphTextItem().setTitle('A1) Ekranlardaki hangi bilgi en çok işinize yarar? Neden?');
  form.addParagraphTextItem().setTitle('A2) Anlamadığınız ya da eksik bulduğunuz bir şey var mı?');
  form.addParagraphTextItem().setTitle('A3) Bugünden sonra evinizde değiştirmeyi düşündüğünüz bir şey var mı? Varsa ne?');

  Logger.log('Katılımcı bağlantısı: ' + form.getPublishedUrl());
  Logger.log('Düzenleme bağlantısı: ' + form.getEditUrl());
}

function gorselleriAl() {
  return GORSELLER.map(function (g) {
    var yanit = UrlFetchApp.fetch(GORSEL_ADRESI + g[0], { muteHttpExceptions: true });
    if (yanit.getResponseCode() !== 200) {
      throw new Error('Görsel bulunamadı: ' + g[0] + '. docs/anket/gorseller klasörü main dalında mı?');
    }
    return [yanit.getBlob(), g[1]];
  });
}

function sayfa(form, baslik, aciklama) {
  form.addPageBreakItem().setTitle(baslik).setHelpText(aciklama);
}

function secim(form, kod, soru, secenekler) {
  form.addMultipleChoiceItem().setTitle(kod + ') ' + soru).setChoiceValues(secenekler).setRequired(true);
}

function bilgi(form, on) {
  BILGI.forEach(function (b) { secim(form, on + b[0], b[1], b[2].concat([BILMIYORUM])); });
}

function olcekler(form, on, liste) {
  liste.forEach(function (t) {
    form.addScaleItem().setTitle(on + t[0] + ') ' + t[1]).setBounds(1, 5)
      .setLabels('Hiç katılmıyorum', 'Tamamen katılıyorum').setRequired(true);
  });
}
