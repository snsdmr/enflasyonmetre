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
    var s = kayitSayfa_('trafik', ['dilim', 'indeks', 'ilce', 'yapi']); if (!s) return { hata: 'kurulum' };
    var n = s.getLastRow(); if (n > 1 && String(s.getRange(n, 1).getValue()).replace(/^'/, '') === dilim) { c.put(k, '1', 3600); return { tamam: 1, vardi: 1 }; }
    s.appendRow([dilim, q.i.join(' '), q.d.join(' '), q.y.join(' ')].map(function (x) { return "'" + x; }));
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
 *  c=yedek olanlar (telefon, televizyon) dilimin ilk 5 dakikasını bilgisayara ve modeme bırakır. */
function trafikBos_(yedek) {
  var d = new Date(), k = trafikDilim_(d); if (CacheService.getScriptCache().get('trf_' + k)) return 0;
  return yedek && (+Utilities.formatDate(d, 'Europe/Istanbul', 'm') - +k.slice(-2)) < 5 ? 0 : 1;
}
function trafikHam_(z) {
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
  return trafikYaz_({ i: [-1, -1, -1], d: d, y: y, h: S.map(function (s) { var x = D[s] || {}, k = ((x.C || 0) & 7) * 256 + Math.max(0, Math.min(255, x.V || 0)); return A[k >> 6] + A[k & 63]; }).join('') });
}
