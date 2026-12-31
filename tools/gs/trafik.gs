/** İstanbul trafik arşivi. Kayıt, Türkiye'deki bir tarayıcıdan ya da toplayıcıdan gelir (İBB yurt dışına kapalı).
 *  06.00-22.00 arası 15 dakikada, diğer saatlerde 30 dakikada tek kayıt tutulur. Kişisel veri yoktur. */
function trafikDilim_(d) {
  var s = +Utilities.formatDate(d, 'Europe/Istanbul', 'H'), dk = +Utilities.formatDate(d, 'Europe/Istanbul', 'm'), a = s >= 6 && s < 22 ? 15 : 30;
  return Utilities.formatDate(d, 'Europe/Istanbul', 'yyyy-MM-dd HH:') + ('0' + Math.floor(dk / a) * a).slice(-2);
}
function trafikDizi_(x, n, ust) { return Array.isArray(x) && x.length === n && x.every(function (v) { return typeof v === 'number' && v >= -1 && v <= ust && v === Math.round(v); }); }
function trafikYaz_(q) {
  if (q.sor) return { bos: CacheService.getScriptCache().get('trf_' + trafikDilim_(new Date())) ? 0 : 1 };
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
