/** İstanbul trafik arşivi. Kayıt, Türkiye'deki bir tarayıcıdan ya da toplayıcıdan gelir (İBB yurt dışına kapalı).
 *  06.00-22.00 arası 15 dakikada, diğer saatlerde 30 dakikada tek kayıt tutulur. Kişisel veri yoktur. */
function trafikDilim_(d) {
  var s = +Utilities.formatDate(d, 'Europe/Istanbul', 'H'), dk = +Utilities.formatDate(d, 'Europe/Istanbul', 'm'), a = s >= 6 && s < 22 ? 15 : 30;
  return Utilities.formatDate(d, 'Europe/Istanbul', 'yyyy-MM-dd HH:') + ('0' + Math.floor(dk / a) * a).slice(-2);
}
function trafikDizi_(x, n, ust) { return Array.isArray(x) && x.length === n && x.every(function (v) { return typeof v === 'number' && v >= -1 && v <= ust && v === Math.round(v); }); }
function trafikYaz_(q) {
  if (q.sor) return { bos: trafikBos_(0) };
  if (!trafikDizi_(q.i, 3, 100) || !trafikDizi_(q.d, 74, 200) || !trafikDizi_(q.y, 110, 200)) return { hata: 'istek' };
  var ham = String(q.h || ''); if (ham && !/^[0-9A-Za-z+\/]{3000,6000}$/.test(ham)) return { hata: 'istek' };
  var c = CacheService.getScriptCache(), dilim = trafikDilim_(new Date()), k = 'trf_' + dilim;
  if (c.get(k)) return { tamam: 1, vardi: 1 };
  return kilitli_(function () {
    if (c.get(k)) return { tamam: 1, vardi: 1 };
    var s = kayitSayfa_('trafik', ['dilim', 'indeks', 'ilce', 'yapi', 'cihaz']); if (!s) return { hata: 'kurulum' };
    var n = s.getLastRow(); if (n > 1 && String(s.getRange(n, 1).getValue()).replace(/^'/, '') === dilim) { c.put(k, '1', 3600); return { tamam: 1, vardi: 1 }; }
    s.appendRow([dilim, q.i.join(' '), q.d.join(' '), q.y.join(' '), trafikAd_(q.ad) || 'Site'].map(function (x) { return "'" + x; }));
    if (ham) kayitSayfa_('trafik_ham_' + dilim.slice(0, 7), ['dilim', 'ham']).appendRow(["'" + dilim, ham]);
    c.put(k, '1', 3600); c.remove('trf_liste'); return { tamam: 1 };
  });
}
function trafikVer_() {
  var c = CacheService.getScriptCache(), o = c.get('trf_liste');
  if (!o) {
    var s = kayitSayfa_('trafik', ['dilim', 'indeks', 'ilce', 'yapi']), n = s ? s.getLastRow() : 1, a = Math.max(2, n - 559);
    o = JSON.stringify(n < 2 ? [] : s.getRange(a, 1, n - a + 1, 4).getValues().map(function (r) { return [String(r[0]).replace(/^'/, ''), String(r[1]), String(r[2]), String(r[3])]; }));
    try { c.put('trf_liste', o, 600); } catch (e) {}
  }
  return ContentService.createTextOutput(o).setMimeType(ContentService.MimeType.JSON);
}
/** Kendi cihazlarımız: önce sorar (?f=trafiksor), dilim boşsa İBB'nin yol verisini olduğu gibi yollar; hesabı burası yapar.
 *  y=1 olanlar (telefon, televizyon) açık bir bilgisayar ya da modem varsa dilimin ilk 5 dakikasını ona bırakır. */
function trafikBos_(yedek) {
  var d = new Date(), k = trafikDilim_(d); if (CacheService.getScriptCache().get('trf_' + k)) return 0;
  if (!yedek || (+Utilities.formatDate(d, 'Europe/Istanbul', 'm') - +k.slice(-2)) >= 5) return 1;
  var K = JSON.parse(PropertiesService.getScriptProperties().getProperty('TRF_CIHAZ') || '{}');   // öncelik yalnızca son 20 dakikada görülen bilgisayar ya da modem varsa
  return Object.keys(K).some(function (x) { return /bilgisayar|modem/.test(K[x].t) && d.getTime() - K[x].g < 12e5; }) ? 0 : 1;
}
function trafikHam_(z, ad) {
  if (!Array.isArray(z.Data) || z.Data.length < 5000 || z.Data.length > 20000) return { hata: 'istek' };
  if (Math.abs(Date.now() - new Date(z.Date).getTime()) > 12e5) return { hata: 'eski' };
  if (!trafikBos_(0)) return { tamam: 1, vardi: 1 };
  var c = CacheService.getScriptCache(), h = c.get('trf_harita');
  if (!h) { h = UrlFetchApp.fetch('https://enflasyonmetre.online/assets/trafik-harita.txt').getContentText('UTF-8'); c.put('trf_harita', h, 21600); }
  var D = {}, S = [], b = h.trim().split('\n#\n'), n = function (s) { return parseInt(s, 36); }; z.Data.forEach(function (x) { D[x.S] = x; });
  var hesap = function (L) { var t = 0, y = 0, v = 0, w = 0; L.forEach(function (p) { var x = D[p[0]]; if (!x || !x.C) return; t += p[1]; if (x.C >= 4) y += p[1]; if (x.V > 0) { v += x.V * p[1]; w += p[1]; } }); return t ? [Math.round(y / t * 100), w ? Math.round(v / w) : -1] : [-1, -1]; };
  var d = [], y = [];
  b[0].split('\n').forEach(function (l) { var L = []; l.slice(l.indexOf(':') + 1).split(' ').forEach(function (p) { var m = /^(\w+)\.(\w+)(\+?)$/.exec(p); L.push([n(m[1]), n(m[2])]); if (m[3]) L.push([n(m[1]) + 10000, n(m[2])]); }); L.forEach(function (p) { S.push(p[0]); }); d = d.concat(hesap(L)); });
  b[1].split('\n').forEach(function (l) { y = y.concat(hesap(l.split(';')[2].split(' ').map(function (p) { var m = /^(\w+)[<>](\w+)$/.exec(p); return [n(m[1]), n(m[2])]; }))); });
  var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  return trafikYaz_({ ad: ad, i: [-1, -1, -1], d: d, y: y, h: S.map(function (s) { var x = D[s] || {}, k = ((x.C || 0) & 7) * 256 + Math.max(0, Math.min(255, x.V || 0)); return A[k >> 6] + A[k & 63]; }).join('') });
}
/** Cihaz defteri: ad, tür, son soru, son kayıt. Yalnızca site sahibinin ekranında görünür. */
function trafikAd_(x) { return String(x || '').replace(/[^\w ığüşöçİĞÜŞÖÇ.\-]/g, '').trim().slice(0, 28); }
function trafikCihaz_(ad, tur, kayit) {
  ad = trafikAd_(ad); if (!ad) return;
  try { kilitli_(function () {
    var P = PropertiesService.getScriptProperties(), K = JSON.parse(P.getProperty('TRF_CIHAZ') || '{}'), o = K[ad];
    if (!o) { if (Object.keys(K).length >= 20) return; if (!Object.keys(K).length) P.setProperty('TRF_BAS', String(Date.now())); o = K[ad] = {}; }
    o.t = /^(bilgisayar|telefon|televizyon|modem|iphone)$/.test(tur) ? tur : 'cihaz'; o.g = Date.now(); if (kayit) o.k = o.g;
    P.setProperty('TRF_CIHAZ', JSON.stringify(K));
  }); } catch (e) { console.log('cihaz ' + e); }
}
/** iPhone (i=1) için cevap bir adrestir: dilim boşsa İBB'nin adresi, doluysa birkaç harflik boş sayfa. Kestirme o adresi açıp gelen dosyayı yollar. */
function trafikGet_(p) { if (p.ad) trafikCihaz_(p.ad, p.t, 0); var b = trafikBos_(p.y === '1'); return ContentService.createTextOutput(p.i === '1' ? (b ? 'https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData' : 'https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec?f=dolu') : b ? 'BOS' : 'DOLU'); }
function trafikPost_(q, p) { var r = trafikHam_(q, p.ad); if (p.ad) trafikCihaz_(p.ad, p.t, r.tamam && !r.vardi); return r; }
function trafikEkran_(q) {
  var P = PropertiesService.getScriptProperties(), K = JSON.parse(P.getProperty('TRF_CIHAZ') || '{}');
  if (q.sil) kilitli_(function () { K = JSON.parse(P.getProperty('TRF_CIHAZ') || '{}'); delete K[q.sil]; P.setProperty('TRF_CIHAZ', JSON.stringify(K)); });
  var s = kayitSayfa_('trafik', ['dilim', 'indeks', 'ilce', 'yapi', 'cihaz']), n = s.getLastRow(), a = Math.max(2, n - 179), al = JSON.parse(P.getProperty('TRF_ALARM') || 'null');
  var L = n < 2 ? [] : s.getRange(a, 1, n - a + 1, 5).getValues().map(function (r) { return [String(r[0]).replace(/^'/, ''), String(r[4]).replace(/^'/, '') || 'Site']; });
  return { simdi: Date.now(), cihazlar: K, kayitlar: L, alarm: al, dilim: trafikDilim_(new Date()) };
}
/** Zamanlayıcı 15 dakikada bir çalıştırır: biten dilimde hiç kayıt yoksa site sahibine haber verir; düzelince bir kez daha. */
function trafikBekci() {
  var P = PropertiesService.getScriptProperties(); if ((P.getProperty('TRF_CIHAZ') || '{}') === '{}' || Date.now() - P.getProperty('TRF_BAS') < 36e5) return;
  var d = new Date(), k = trafikDilim_(d), on = trafikDilim_(new Date(d.getTime() - (+Utilities.formatDate(d, 'Europe/Istanbul', 'm') - +k.slice(-2) + 1) * 6e4)), C = CacheService.getScriptCache();
  var var_ = function (x) { if (C.get('trf_' + x)) return true; var s = kayitSayfa_('trafik', ['dilim', 'indeks', 'ilce', 'yapi', 'cihaz']), n = s.getLastRow(), a = Math.max(2, n - 3); return n > 1 && s.getRange(a, 1, n - a + 1, 1).getValues().some(function (r) { return String(r[0]).replace(/^'/, '') === x; }); };
  var al = JSON.parse(P.getProperty('TRF_ALARM') || 'null'), S = function (x) { return x.slice(11).replace(':', '.'); };
  if (!var_(on)) {
    if (!al) { P.setProperty('TRF_ALARM', JSON.stringify({ bas: on, son: Date.now() })); trafikHaber_('Trafik kaydı gelmiyor', 'Saat ' + S(on) + ' diliminde hiçbir cihazdan trafik verisi gelmedi. Bilgisayar açık mı, internet var mı bir bak.\n\nDüzelince bir kez daha haber vereceğim, arada mesaj atmayacağım.'); }
    else if (Date.now() - al.son > 12 * 36e5) { al.son = Date.now(); P.setProperty('TRF_ALARM', JSON.stringify(al)); trafikHaber_('Trafik kaydı hâlâ gelmiyor', al.bas.slice(8, 10) + '.' + al.bas.slice(5, 7) + ' saat ' + S(al.bas) + "'den beri hiçbir cihazdan veri gelmedi."); }
  } else if (al) { P.deleteProperty('TRF_ALARM'); trafikHaber_('Trafik kaydı yeniden başladı', 'Boşluk saat ' + S(al.bas) + ' diliminde başlamıştı, saat ' + S(on) + ' kaydı geldi.'); }
}
function trafikHaber_(konu, metin) {
  metin += '\n\nHangi cihaz ne zaman kaydetti:\nhttps://enflasyonmetre.online/cihaz/';
  var P = PropertiesService.getScriptProperties(), tk = P.getProperty('TG_TOKEN'), ch = P.getProperty('TG_CHAT');
  try { if (tk && ch) UrlFetchApp.fetch('https://api.telegram.org/bot' + tk + '/sendMessage', { method: 'post', contentType: 'application/json', payload: JSON.stringify({ chat_id: ch, text: konu + '\n\n' + metin }), muteHttpExceptions: true }); } catch (e) { console.log('tg ' + e); }
  trafikPosta_(konu, metin);
}
/** Alıcı adresi burada seçilemez: servis yalnızca site sahibinin kendi adresine yollar. */
function trafikPosta_(konu, metin) {
  try { return UrlFetchApp.fetch('https://script.google.com/macros/s/AKfycby41ajY3oNe6M3UHt1OnOxhSFEl42nQSyKEadg59xjb1Vq5CDAfax_nqraDhIDMNeCR/exec', { method: 'post', muteHttpExceptions: true, payload: { s: 'enflasyonmetre.online', name: konu, email: '', message: metin } }).getResponseCode() < 400; } catch (e) { console.log('posta ' + e); return false; }
}
/** Kayıt ekranına giriş: önce şifre, sonra maile giden tek kullanımlık kod. Şifre ilk girişte belirlenir ve yalnızca özeti saklanır. */
function cihazApi_(q) {
  var P = PropertiesService.getScriptProperties(), C = CacheService.getScriptCache(), S = JSON.parse(P.getProperty('CIHAZ_SIFRE') || 'null');
  var oturumlar = function () { return JSON.parse(P.getProperty('CIHAZ_OTURUM') || '[]').filter(function (x) { return x[1] > Date.now(); }); };
  if (q.is === 'durum') return { kurulu: S ? 1 : 0 };
  if (q.is === 'kod') {
    var s = String(q.sifre || ''), y = +(C.get('chz_yanlis') || 0); if (s.length < 8 || s.length > 64) return { hata: 'kisa' };
    if (y >= 8) return { hata: 'kilit' };
    if (S && uyeSifre_(s, S.t) !== S.h) { C.put('chz_yanlis', String(y + 1), 900); return { hata: 'sifre' }; }
    if (!uyeSay_('chz_kod', 1800, 6)) return { hata: 'cok' };
    var id = Utilities.getUuid(), kod = ('00000' + parseInt(Utilities.getUuid().replace(/-/g, '').slice(0, 8), 16) % 1000000).slice(-6), t = Utilities.getUuid();
    C.put('chz_' + id, JSON.stringify({ k: uyeOzet_(kod + id), n: 0, y: S ? null : { t: t, h: uyeSifre_(s, t) } }), 600);
    if (!trafikPosta_('Giriş kodun: ' + kod, 'Trafik cihazları ekranı için giriş kodun: ' + kod + '\n\n10 dakika geçerli, bir kez kullanılır.' + (S ? '' : '\n\nBu kodu yazınca az önce seçtiğin şifre geçerli olacak.') + '\n\nBu kodu sen istemediysen kimseye verme' + (S ? ', şifreni bilen biri var demektir.' : '.'))) return { hata: 'posta' };
    return { id: id };
  }
  if (q.is === 'gir') return kilitli_(function () {
    if (!KIMLIK.test(String(q.id || ''))) return { hata: 'istek' };
    var a = 'chz_' + q.id, z = JSON.parse(C.get(a) || 'null'); if (!z || z.n >= 5) return { hata: 'sure' };
    if (uyeOzet_(String(q.kod || '').replace(/\D/g, '') + q.id) !== z.k) { z.n++; C.put(a, JSON.stringify(z), 600); return { hata: 'kod' }; }
    C.remove(a);
    if (z.y) { if (P.getProperty('CIHAZ_SIFRE')) return { hata: 'sure' }; P.setProperty('CIHAZ_SIFRE', JSON.stringify(z.y)); }
    var j = Utilities.getUuid() + Utilities.getUuid(), L = oturumlar().slice(-5); L.push([uyeOzet_(j), Date.now() + 30 * 864e5]); P.setProperty('CIHAZ_OTURUM', JSON.stringify(L)); return { oturum: j };
  });
  var o = uyeOzet_(String(q.oturum || '')), L = oturumlar(); if (!L.some(function (x) { return x[0] === o; })) return { hata: 'yetki' };
  if (q.is === 'cikis') { P.setProperty('CIHAZ_OTURUM', JSON.stringify(L.filter(function (x) { return x[0] !== o; }))); return { tamam: 1 }; }
  return q.is === 'ekran' ? trafikEkran_(q) : { hata: 'istek' };
}
/** Şifre unutulursa editörden elle çalıştırılır: şifre ve açık oturumlar silinir, ilk girişte yenisi belirlenir. */
function cihazSifreSil() { var P = PropertiesService.getScriptProperties(); P.deleteProperty('CIHAZ_SIFRE'); P.deleteProperty('CIHAZ_OTURUM'); }
