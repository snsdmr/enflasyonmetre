/** Fiş sonucunu bekletme ve anonim fiyat kaydı. Kayıtlar üye bilgisiyle eşleştirilmez. */
var KIMLIK = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
/** Ziyaretçi sayfadan çıksa da sonuç 6 saat bekler; tahmin edilemeyen numarayla geri alınır. */
function fisIstek_(q) {
  if (!KIMLIK.test(String(q.id || ''))) return fisOku_(q);
  var c = CacheService.getScriptCache(), k = 'fis_' + q.id;
  if (c.get(k)) return fisJson_({ hata: 'istek' });
  c.put(k, '{"bekle":1}', 600);
  var o = fisOku_(q);
  c.put(k, o.getContent(), 21600);
  return o;
}
function fisSonuc_(q) {
  var v = KIMLIK.test(String(q.id || '')) && CacheService.getScriptCache().get('fis_' + q.id);
  return ContentService.createTextOutput(v || '{"hata":"yok"}').setMimeType(ContentService.MimeType.JSON);
}
function kayitSayfa_(ad, bas) {
  var id = PropertiesService.getScriptProperties().getProperty('UYE_TABLO'); if (!id) return null;
  var t = SpreadsheetApp.openById(id), s = t.getSheetByName(ad);
  if (!s) { s = t.insertSheet(ad); s.appendRow(bas); }
  return s;
}
function fisSakla_(q, v, sapma) {
  if (!KIMLIK.test(String(q.id || '')) || q.deneme) return;
  var a = kayitSayfa_('okunan', ['id', 'kayit', 'tarih', 'market', 'toplam', 'sapma', 'resim']), b = kayitSayfa_('fiyat', ['fis', 'tarih', 'market', 'urun', 'adet', 'tartili', 'tutar', 'birim', 'tur', 'sehir']);
  if (!a || !b) return;
  var resim = q.resim === true ? resimYaz_(q.id, q.img) : '', tarih = /^20\d\d-\d\d-\d\d$/.test(v.tarih) ? "'" + v.tarih : '', market = uyeMetin_(v.market, 60), sehir = ILLER.indexOf(q.sehir) < 0 ? '' : q.sehir;
  var L = v.urunler.map(function (u) { return [q.id, tarih, market, uyeMetin_(u.ad, 120), u.adet, u.tartili ? 1 : 0, u.tutar, Math.round(u.tutar / u.adet * 100) / 100, uyeMetin_(u.tur, 60), sehir]; });
  var k = LockService.getScriptLock(); k.waitLock(15000);
  try {
    a.appendRow([q.id, new Date(), tarih, market, v.toplam, Math.round(sapma * 1000) / 1000, resim]);
    b.getRange(b.getLastRow() + 1, 1, L.length, 10).setValues(L);
  } finally { k.releaseLock(); }
}
/** Kişi fişini silerse anonim kaydı ve varsa resmi de kalkar. */
function fisUnut_(q) {
  if (!KIMLIK.test(String(q.id || ''))) return fisJson_({ hata: 'istek' });
  CacheService.getScriptCache().remove('fis_' + q.id);
  yayinKaldir_(q);
  var k = LockService.getScriptLock(); k.waitLock(15000);
  try {
    [['okunan', 7], ['fiyat', 0]].forEach(function (x) {
      var s = kayitSayfa_(x[0], ['id']); if (!s) return;
      var R = s.getDataRange().getValues();
      for (var i = R.length - 1; i > 0; i--) if (R[i][0] === q.id) { if (x[1] && R[i][6]) resimSil_(R[i][6]); s.deleteRow(i + 1); }
    });
  } finally { k.releaseLock(); }
  return fisJson_({ tamam: 1 });
}
// Resimler Drive'da yalnızca bu uygulamanın gördüğü özel bir klasörde durur (drive.file izni)
function drive_(yol, o) {
  o = o || {}; o.headers = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }; o.muteHttpExceptions = true;
  var r = UrlFetchApp.fetch('https://www.googleapis.com/' + yol, o);
  if (r.getResponseCode() >= 300) throw new Error('drive ' + r.getResponseCode());
  return r.getContentText() ? JSON.parse(r.getContentText()) : {};
}
function resimYaz_(id, img) {
  try {
    var P = PropertiesService.getScriptProperties(), k = P.getProperty('FIS_KLASOR');
    if (!k) return '';
    var s = 'fis' + id, g = '--' + s + '\r\nContent-Type: application/json\r\n\r\n' + JSON.stringify({ name: id + '.jpg', parents: [k] }) + '\r\n--' + s + '\r\nContent-Type: image/jpeg\r\nContent-Transfer-Encoding: base64\r\n\r\n' + img + '\r\n--' + s + '--';
    return drive_('upload/drive/v3/files?uploadType=multipart&fields=id', { method: 'post', contentType: 'multipart/related; boundary=' + s, payload: g }).id;
  } catch (e) { console.log('resim ' + e); return ''; }
}
function resimSil_(id) { try { drive_('drive/v3/files/' + encodeURIComponent(id), { method: 'delete' }); } catch (e) { console.log('resim sil ' + e); } }
/** BİR KEZ elle çalıştırılır: resim klasörünü açar, izin ister. */
function resimKur() {
  var P = PropertiesService.getScriptProperties(); if (P.getProperty('FIS_KLASOR')) return;
  P.setProperty('FIS_KLASOR', drive_('drive/v3/files?fields=id', { method: 'post', contentType: 'application/json', payload: JSON.stringify({ name: 'Enflasyonmetre fiş resimleri', mimeType: 'application/vnd.google-apps.folder' }) }).id);
}
/** Siteye verilen anonim fiyatlar: son 45 gün, toplamı tutan fişler. Fiş numarası, saat ve toplam verilmez. */
function fiyatVer_() {
  var a = kayitSayfa_('okunan', ['id']), b = kayitSayfa_('fiyat', ['fis']), G = {}, O = [], bugun = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd'), eski = Utilities.formatDate(new Date(Date.now() - 45 * 864e5), 'Europe/Istanbul', 'yyyy-MM-dd');
  if (!a || !b) return fisJson_([]);
  var gun = function (x) { return x instanceof Date ? Utilities.formatDate(x, 'Europe/Istanbul', 'yyyy-MM-dd') : String(x).replace(/^'/, ''); };
  a.getDataRange().getValues().slice(1).forEach(function (r) { if (+r[5] <= 0.01 && r[5] !== '') G[r[0]] = 1; });
  b.getDataRange().getValues().slice(1).forEach(function (r) { var t = gun(r[1]); if (G[r[0]] && t >= eski && t <= bugun) O.push([uyeOku_(r[3]), String(r[2]), t, +r[7], +r[5], uyeOku_(r[8] || ''), String(r[9] || '')]); });
  return fisJson_(O.slice(-20000));
}
