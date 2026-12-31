/** Üyelik ve fiş kaydı. Veriler hesabınızdaki özel "Enflasyonmetre üyeler" tablosunda durur. */
var UYE_SINIR = 5000, FIS_SINIR = 500, OTURUM_GUN = 60;
function api_(q) {
  if (q.s !== 'enflasyonmetre.online' || q.hp) return fisJson_({ hata: 'istek' });
  if (q.action === 'fis') return fisIstek_(q);
  if (q.action === 'fisSonuc') return fisSonuc_(q);
  if (q.action === 'fisUnut') return fisUnut_(q);
  if (q.action === 'soru' || q.action === 'soruIz') { try { return fisJson_(q.action === 'soru' ? soru_(q) : soruIz_(q)); } catch (e) { console.log('soru ' + e); return fisJson_({ hata: 'sunucu' }); } }
  var Y = { yayinla: yayinla_, yayinKaldir: yayinKaldir_, yorum: yorumYaz_, yonetim: yonetim_, cihaz: cihazApi_ };
  if (Object.prototype.hasOwnProperty.call(Y, q.action)) { try { return fisJson_(Y[q.action](q)); } catch (e) { console.log('yayin ' + e); return fisJson_({ hata: 'sunucu' }); } }
  var F = { kayit: uyeKayit_, giris: uyeGiris_, cikis: uyeCikis_, fisKaydet: uyeFis_, fislerim: uyeFisler_, fisSil: uyeFisSil_, uyari: uyeUyari_, hesapSil: uyeSil_ };
  if (!Object.prototype.hasOwnProperty.call(F, q.action)) return fisJson_({ hata: 'istek' });
  if (!PropertiesService.getScriptProperties().getProperty('UYE_TABLO')) return fisJson_({ hata: 'kapali' });
  var k = LockService.getScriptLock();
  try { k.waitLock(20000); } catch (e) { return fisJson_({ hata: 'yogun' }); }
  try { return fisJson_(F[q.action](q)); } catch (e) { console.log('uye ' + q.action + ' ' + e); return fisJson_({ hata: 'sunucu' }); } finally { k.releaseLock(); }
}
/** BİR KEZ elle çalıştırılır: tabloyu ve gizli anahtarı oluşturur, izin ister. */
function uyeKur() {
  var P = PropertiesService.getScriptProperties();
  if (P.getProperty('UYE_TABLO')) return;
  var t = SpreadsheetApp.create('Enflasyonmetre üyeler');
  t.getSheets()[0].setName('uye').appendRow(['id', 'mail', 'ad', 'soyad', 'sehir', 'tel', 'tuz', 'ozet', 'kayit', 'oturum']);
  t.insertSheet('fis').appendRow(['id', 'uye', 'tarih', 'market', 'toplam', 'uyari', 'urunler', 'kayit']);
  P.setProperty('UYE_BIBER', Utilities.getUuid() + Utilities.getUuid());
  P.setProperty('UYE_TABLO', t.getId());
}
function uyeTablo_(ad) { return SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('UYE_TABLO')).getSheetByName(ad); }
function uyeSatir_(s) { return s.getDataRange().getValues().slice(1); }
// Hücreye yazılan metin formül olarak çalışmasın
function uyeMetin_(x, n) { x = String(x == null ? '' : x).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n); return /^[=+\-@]/.test(x) ? "'" + x : x; }
function uyeOku_(x) { return String(x).replace(/^'(?=[=+\-@])/, ''); }
function uyeOzet_(s) { return Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8)); }
function uyeSifre_(sifre, tuz) {
  var b = PropertiesService.getScriptProperties().getProperty('UYE_BIBER'), h = sifre;
  for (var i = 0; i < 600; i++) h = Utilities.base64Encode(Utilities.computeHmacSha256Signature(h + tuz, b, Utilities.Charset.UTF_8));
  return h;
}
function uyeSay_(ad, sn, sinir) { var c = CacheService.getScriptCache(), n = +(c.get(ad) || 0); if (n >= sinir) return false; c.put(ad, String(n + 1), sn); return true; }
function uyeJeton_(eski) {
  var j = Utilities.getUuid() + Utilities.getUuid(), son = Date.now() + OTURUM_GUN * 864e5, L = [];
  try { L = JSON.parse(eski || '[]'); } catch (e) {}
  L = L.filter(function (x) { return x[1] > Date.now(); }).slice(-4); L.push([uyeOzet_(j), son]);
  return { j: j, o: JSON.stringify(L) };
}
function uyeKayit_(q) {
  var mail = String(q.mail || '').trim().toLowerCase(), sifre = String(q.sifre || '');
  if (!/^[a-z0-9_][^\s@'"<>=]{0,63}@[a-z0-9.-]+\.[a-z]{2,}$/.test(mail)) return { hata: 'eksik' };
  var ad = uyeMetin_(q.ad, 40), soyad = uyeMetin_(q.soyad, 40), sehir = uyeMetin_(q.sehir, 40), tel = String(q.tel || '').replace(/[^\d ]/g, '').trim().slice(0, 20);
  if (mail.length > 120 || !ad || !soyad || !sehir || !q.onay || sifre.length < 8 || sifre.length > 100) return { hata: 'eksik' };
  if (!uyeSay_('kayit', 3600, 60)) return { hata: 'cok' };
  var s = uyeTablo_('uye'), R = uyeSatir_(s);
  if (R.some(function (r) { return r[1] === mail; })) return { hata: 'var' };
  if (R.length >= UYE_SINIR) return { hata: 'sinir' };
  var tuz = Utilities.getUuid(), t = uyeJeton_('');
  s.appendRow([Utilities.getUuid(), mail, ad, soyad, sehir, tel ? "'" + tel : '', tuz, uyeSifre_(sifre, tuz), new Date(), t.o]);
  return { jeton: t.j, ad: uyeOku_(ad) };
}
function uyeGiris_(q) {
  var mail = String(q.mail || '').trim().toLowerCase().slice(0, 120), sifre = String(q.sifre || '').slice(0, 100);
  if (!uyeSay_('g' + uyeOzet_(mail), 900, 8) || !uyeSay_('giris', 60, 60)) return { hata: 'cok' };
  var s = uyeTablo_('uye'), R = uyeSatir_(s), i = R.map(function (r) { return r[1]; }).indexOf(mail);
  var oz = uyeSifre_(sifre, i < 0 ? 'yok' : R[i][6]);
  if (i < 0 || oz !== R[i][7]) return { hata: 'giris' };
  var t = uyeJeton_(R[i][9]); s.getRange(i + 2, 10).setValue(t.o);
  CacheService.getScriptCache().remove('g' + uyeOzet_(mail));
  return { jeton: t.j, ad: uyeOku_(R[i][2]) };
}
function uyeKim_(q) {
  var j = String(q.jeton || ''); if (j.length < 60) return null;
  var o = uyeOzet_(j), s = uyeTablo_('uye'), R = uyeSatir_(s);
  for (var i = 0; i < R.length; i++) {
    if (String(R[i][9]).indexOf(o) < 0) continue;
    if (JSON.parse(R[i][9]).some(function (x) { return x[0] === o && x[1] > Date.now(); })) return { id: R[i][0], ad: uyeOku_(R[i][2]), s: s, n: i + 2, ot: R[i][9], o: o };
  }
  return null;
}
function uyeCikis_(q) { var k = uyeKim_(q); if (k) k.s.getRange(k.n, 10).setValue(JSON.stringify(JSON.parse(k.ot).filter(function (x) { return x[0] !== k.o; }))); return { tamam: 1 }; }
function uyeFis_(q) {
  var k = uyeKim_(q); if (!k) return { hata: 'oturum' };
  var f = q.fis || {}, say = function (x) { x = +x; return isFinite(x) && x > 0 && x < 1e7 ? Math.round(x * 1000) / 1000 : 0; };
  var u = (Array.isArray(f.u) ? f.u : []).slice(0, 120).filter(Array.isArray).map(function (x) { return [String(x[0] || '').slice(0, 120), say(x[1]) || 1, x[2] ? 1 : 0, say(x[3]), String(x[4] || '').slice(0, 140), String(x[5] || '').slice(0, 60)]; }).filter(function (x) { return x[0]; });
  if (!/^20\d\d-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(String(f.tarih)) || !say(f.toplam)) return { hata: 'eksik' };
  var s = uyeTablo_('fis'), n = uyeSatir_(s).filter(function (r) { return r[1] === k.id; }).length, j = JSON.stringify(u);
  if (n >= FIS_SINIR || j.length > 45000) return { hata: 'sinir' };
  s.appendRow([Utilities.getUuid(), k.id, "'" + f.tarih, uyeMetin_(f.market, 60) || 'Market', say(f.toplam), 1, j, new Date()]);
  return { tamam: 1 };
}
function uyeFisler_(q) {
  var k = uyeKim_(q); if (!k) return { hata: 'oturum' };
  return { ad: k.ad, fisler: uyeSatir_(uyeTablo_('fis')).filter(function (r) { return r[1] === k.id; }).map(function (r) {
    var t = r[2] instanceof Date ? Utilities.formatDate(r[2], 'Europe/Istanbul', 'yyyy-MM-dd') : uyeOku_(r[2]).replace(/^'/, '');
    return { id: r[0], tarih: t, market: uyeOku_(r[3]), toplam: +r[4], uyari: +r[5] === 1, u: JSON.parse(r[6]) }; }) };
}
function uyeBul_(q, k) { var s = uyeTablo_('fis'), R = uyeSatir_(s); for (var i = 0; i < R.length; i++) if (R[i][0] === q.id && R[i][1] === k.id) return { s: s, n: i + 2 }; return null; }
function uyeFisSil_(q) { var k = uyeKim_(q); if (!k) return { hata: 'oturum' }; var f = uyeBul_(q, k); if (f) f.s.deleteRow(f.n); return { tamam: 1 }; }
function uyeUyari_(q) { var k = uyeKim_(q); if (!k) return { hata: 'oturum' }; var f = uyeBul_(q, k); if (!f) return { hata: 'istek' }; f.s.getRange(f.n, 6).setValue(q.ac ? 1 : 0); return { tamam: 1 }; }
function uyeSil_(q) {
  var k = uyeKim_(q); if (!k) return { hata: 'oturum' };
  var s = uyeTablo_('fis'), R = uyeSatir_(s); for (var i = R.length - 1; i >= 0; i--) if (R[i][1] === k.id) s.deleteRow(i + 2);
  k.s.deleteRow(k.n); return { tamam: 1 };
}
