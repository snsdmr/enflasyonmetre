/** Yayınlanan fişler ve yorumlar. Her şey önce site sahibinin onayına düşer, onaylanmadan görünmez. */
var YAYIN_BAS = ['yid', 'fis', 'kayit', 'ad', 'sehir', 'market', 'tarih', 'toplam', 'odenen', 'en', 'enMarket', 'adet', 'urunler', 'not', 'resim', 'durum'], YORUM_BAS = ['id', 'yid', 'kayit', 'ad', 'metin', 'durum'];
var ILLER = 'Adana,Adıyaman,Afyonkarahisar,Ağrı,Aksaray,Amasya,Ankara,Antalya,Ardahan,Artvin,Aydın,Balıkesir,Bartın,Batman,Bayburt,Bilecik,Bingöl,Bitlis,Bolu,Burdur,Bursa,Çanakkale,Çankırı,Çorum,Denizli,Diyarbakır,Düzce,Edirne,Elazığ,Erzincan,Erzurum,Eskişehir,Gaziantep,Giresun,Gümüşhane,Hakkari,Hatay,Iğdır,Isparta,İstanbul,İzmir,Kahramanmaraş,Karabük,Karaman,Kars,Kastamonu,Kayseri,Kırıkkale,Kırklareli,Kırşehir,Kilis,Kocaeli,Konya,Kütahya,Malatya,Manisa,Mardin,Mersin,Muğla,Muş,Nevşehir,Niğde,Ordu,Osmaniye,Rize,Sakarya,Samsun,Siirt,Sinop,Sivas,Şanlıurfa,Şırnak,Tekirdağ,Tokat,Trabzon,Tunceli,Uşak,Van,Yalova,Yozgat,Zonguldak'.split(',');
function satirlar_(s) { return s.getDataRange().getValues().slice(1); }
function kilitli_(f) { var k = LockService.getScriptLock(); k.waitLock(20000); try { return f(); } finally { k.releaseLock(); } }
/** Ürünler ziyaretçiden değil, sunucunun kendi okuduğu fişten alınır: uydurma fiş yayınlanamaz. */
function yayinla_(q) {
  if (!KIMLIK.test(String(q.id || '')) || q.izin !== true) return { hata: 'istek' };
  var v = null; try { v = JSON.parse(CacheService.getScriptCache().get('fis_' + q.id)); } catch (e) {}
  if (!v || !v.urunler) return { hata: 'eski' };
  var harf = String(q.harf || '').trim().charAt(0).toLocaleUpperCase('tr'), hitap = q.hitap === 'Hanım' || q.hitap === 'Bey' ? ' ' + q.hitap : '', img = String(q.img || ''), o = q.ozet || {};
  if (!/^[A-ZÇĞİÖŞÜ]$/.test(harf) || ILLER.indexOf(q.sehir) < 0) return { hata: 'eksik' };
  if (img.length < 2000 || img.length > 1500000 || !/^\/9j\/[A-Za-z0-9+\/=]+$/.test(img)) return { hata: 'resim' };
  if (!uyeSay_('yayin', 3600, 30)) return { hata: 'cok' };
  var s = kayitSayfa_('yayin', YAYIN_BAS); if (!s) return { hata: 'kapali' };
  if (satirlar_(s).some(function (r) { return r[1] === q.id; })) return { hata: 'var' };
  var yid = Utilities.getUuid(), resim = resimYaz_('yayin-' + yid, img); if (!resim) return { hata: 'resim' };
  var say = function (x) { x = +x; return isFinite(x) && x >= 0 && x < 1e6 ? Math.round(x * 100) / 100 : 0; };
  kilitli_(function () { s.appendRow([yid, q.id, new Date(), harf + '.' + hitap, q.sehir, uyeMetin_(v.market, 60), "'" + (/^20\d\d-\d\d-\d\d$/.test(v.tarih) ? v.tarih : ''), v.toplam, say(o.odenen), say(o.en), uyeMetin_(o.enMarket, 30), say(o.adet), JSON.stringify(v.urunler.slice(0, 100).map(function (u) { return [u.ad, u.adet, u.tartili ? 1 : 0, u.tutar]; })), uyeMetin_(q.not, 280), resim, 'bekliyor']); });
  haberVer_('Yayınlanmak istenen fiş var', harf + '.' + hitap + ', ' + q.sehir + ' fişini yayınlamak istiyor: ' + v.market + ', ' + v.toplam + ' TL, ' + v.urunler.length + ' ürün.' + (q.not ? '\nNotu: ' + String(q.not).slice(0, 280) : ''));
  return { tamam: 1 };
}
function yayinKaldir_(q) {
  if (!KIMLIK.test(String(q.id || ''))) return { hata: 'istek' };
  return kilitli_(function () { var s = kayitSayfa_('yayin', YAYIN_BAS); if (s) satirlar_(s).forEach(function (r, i) { if (r[1] === q.id) yayinSil_(s, r, i + 2); }); return { tamam: 1 }; });
}
function yayinSil_(s, r, n) {
  resimSil_(r[14]); s.deleteRow(n); CacheService.getScriptCache().remove('yayin_liste');
  var y = kayitSayfa_('yorum', YORUM_BAS), R = satirlar_(y); for (var i = R.length - 1; i >= 0; i--) if (R[i][1] === r[0]) y.deleteRow(i + 2);
}
function yorumYaz_(q) {
  var ad = uyeMetin_(q.ad, 30), m = uyeMetin_(q.metin, 500);
  if (!ad || m.length < 2 || q.hp) return { hata: 'eksik' };
  if (!uyeSay_('yorum', 3600, 60) || !uyeSay_('yorum' + q.yid, 600, 10)) return { hata: 'cok' };
  var s = kayitSayfa_('yayin', YAYIN_BAS), y = kayitSayfa_('yorum', YORUM_BAS);
  if (!s || !satirlar_(s).some(function (r) { return r[0] === q.yid && r[15] === 'yayında'; })) return { hata: 'istek' };
  kilitli_(function () { y.appendRow([Utilities.getUuid(), q.yid, new Date(), ad, m, 'bekliyor']); });
  var c = CacheService.getScriptCache(); if (!c.get('yorumHaber')) { c.put('yorumHaber', '1', 1800); haberVer_('Onay bekleyen yorum var', ad + ': ' + m); }
  return { tamam: 1 };
}
/** Herkese açık liste: fiş numarası, saat ve onaysız hiçbir şey verilmez. */
function yayinListe_() {
  var c = CacheService.getScriptCache(), v = c.get('yayin_liste'); if (v) return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
  var s = kayitSayfa_('yayin', YAYIN_BAS), y = kayitSayfa_('yorum', YORUM_BAS), Y = {};
  if (!s) return fisJson_([]);
  satirlar_(y).forEach(function (r) { if (r[5] === 'yayında') (Y[r[1]] = Y[r[1]] || []).push([uyeOku_(r[3]), uyeOku_(r[4]), Utilities.formatDate(new Date(r[2]), 'Europe/Istanbul', 'yyyy-MM-dd')]); });
  var L = satirlar_(s).filter(function (r) { return r[15] === 'yayında'; }).slice(-40).reverse().map(function (r) { return yayinDis_(r, Y[r[0]] || []); });
  v = JSON.stringify(L); if (v.length < 90000) c.put('yayin_liste', v, 600);
  return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
}
function yayinDis_(r, y) { var t = r[6] instanceof Date ? Utilities.formatDate(r[6], 'Europe/Istanbul', 'yyyy-MM-dd') : String(r[6]).replace(/^'/, ''); return { id: r[0], ad: r[3], sehir: r[4], market: uyeOku_(r[5]), tarih: t, toplam: +r[7], odenen: +r[8], en: +r[9], enMarket: uyeOku_(r[10]), adet: +r[11], urunler: JSON.parse(r[12]), not: uyeOku_(r[13]), yorum: y }; }
function yayinResim_(yid, hepsi) {
  var s = kayitSayfa_('yayin', YAYIN_BAS), r = s && satirlar_(s).filter(function (x) { return x[0] === yid && (hepsi || x[15] === 'yayında'); })[0];
  if (!r) return { hata: 'yok' };
  var b = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + encodeURIComponent(r[14]) + '?alt=media', { headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, muteHttpExceptions: true });
  return b.getResponseCode() === 200 ? { img: Utilities.base64Encode(b.getBlob().getBytes()) } : { hata: 'yok' };
}
// Onay ekranı: anahtar yalnızca site sahibine giden maildeki bağlantıda bulunur
function yonetimAnahtar_() { var P = PropertiesService.getScriptProperties(), k = P.getProperty('YONETIM_KEY'); if (!k) { k = Utilities.getUuid() + Utilities.getUuid(); P.setProperty('YONETIM_KEY', k); } return k; }
function yonetim_(q) {
  if (!uyeSay_('yonetim', 60, 60)) return { hata: 'cok' };
  if (String(q.anahtar || '').length < 60 || uyeOzet_(String(q.anahtar)) !== uyeOzet_(yonetimAnahtar_())) return { hata: 'yetki' };
  if (q.is === 'cihazlar') return trafikEkran_(q);
  var s = kayitSayfa_('yayin', YAYIN_BAS), y = kayitSayfa_('yorum', YORUM_BAS);
  if (q.is === 'resim') return yayinResim_(q.id, true);
  if (q.is === 'karar') return kilitli_(function () {
    var t = q.tur === 'yorum' ? y : s, kol = q.tur === 'yorum' ? 6 : 16, R = satirlar_(t);
    for (var i = 0; i < R.length; i++) if (R[i][0] === q.id) {
      if (q.onay === true) t.getRange(i + 2, kol).setValue('yayında'); else if (q.tur === 'yorum') t.deleteRow(i + 2); else yayinSil_(s, R[i], i + 2);
      CacheService.getScriptCache().remove('yayin_liste'); return { tamam: 1 };
    }
    return { hata: 'yok' };
  });
  return { fisler: satirlar_(s).reverse().slice(0, 100).map(function (r) { var o = yayinDis_(r, []); o.durum = r[15]; return o; }), yorumlar: satirlar_(y).reverse().slice(0, 100).map(function (r) { return { id: r[0], yid: r[1], ad: uyeOku_(r[3]), metin: uyeOku_(r[4]), durum: r[5] }; }) };
}
/** Mail, sitenin iletişim formundaki mevcut bildirim servisi üzerinden gider. */
function haberVer_(konu, metin) {
  if (!uyeSay_('haber', 21600, 15)) return;
  try { UrlFetchApp.fetch('https://script.google.com/macros/s/AKfycby41ajY3oNe6M3UHt1OnOxhSFEl42nQSyKEadg59xjb1Vq5CDAfax_nqraDhIDMNeCR/exec', { method: 'post', muteHttpExceptions: true, payload: { s: 'enflasyonmetre.online', name: konu, email: '', message: metin + '\n\nGörmek, onaylamak veya reddetmek için:\nhttps://enflasyonmetre.online/yonetim/#' + yonetimAnahtar_() + '\n\nBu bağlantı yalnızca sana özel, kimseyle paylaşma.' } }); } catch (e) { console.log('haber ' + e); }
}
