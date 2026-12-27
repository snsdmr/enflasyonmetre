// --- Ziyaret bildirimi ---
// Sayfa üç işaret yollar: gir (ilk gerçek hareket), dev (başka sayfaya geçti ya da geri döndü), cik (sayfadan ayrıldı).
// Site sahibinin cihazları ve otomatik tarayıcılar zaten hiç işaret yollamaz.
// TG_TOKEN ve TG_CHAT betik özelliği varsa: Telegram'a girişte mesaj, çıkışta aynı mesaja süre yazılır.
// (Dikkat: 'c' ve 'sid' parametre adları Apps Script'e ayrılmıştır, kullanılırsa istek 405 ile reddedilir.)
// Yoksa: ziyaret bitince tek e-posta; süre başlıkta yazar.
var ZIYARET_ON = true;
var GUNLUK_TEK = 40;   // günde bu kadar ziyaretten sonra onar onar özetlenir (e-posta kotası dolmasın)

function ziyaret_(p) {
  var id = String(p.id || '').replace(/[^a-z0-9]/gi, '').slice(0, 24);
  if (!ZIYARET_ON || id.length < 8) return;
  var temiz = function (x, n) { return String(x || '').replace(/[^\w\-.\/ığüşöçİĞÜŞÖÇ ]/g, '').slice(0, n); };
  var onbellek = CacheService.getScriptCache(), P = PropertiesService.getScriptProperties(), k = 'z_' + id;
  var kilit = LockService.getScriptLock(); kilit.waitLock(15000);
  var z;
  try {
    z = JSON.parse(onbellek.get(k) || 'null');
    if (!z) {
      var gun = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd');
      var s = JSON.parse(P.getProperty('SAYAC') || '{}');
      if (s.g !== gun) s = { g: gun, n: 0 };
      s.n++; P.setProperty('SAYAC', JSON.stringify(s));
      z = { no: s.n, g: gun, saat: Utilities.formatDate(new Date(), 'Europe/Istanbul', 'HH:mm'), ilk: temiz(p.p, 120) || '/', r: temiz(p.r, 80), c: p.cz === 'm' ? 'telefon' : 'bilgisayar', sn: 0, n: 1, v: 0 };
    }
    z.sn = Math.max(z.sn, Math.min(parseInt(p.sn, 10) || 0, 14400));
    z.n = Math.max(z.n, Math.min(parseInt(p.n, 10) || 1, 200));
    z.son = temiz(p.p, 120) || z.ilk; z.v++;
    onbellek.put(k, JSON.stringify(z), 21600);
  } finally { kilit.releaseLock(); }
  if (P.getProperty('TG_TOKEN') && P.getProperty('TG_CHAT')) return telegram_(z, k, p.t, onbellek, P);
  if (p.t !== 'cik') return;
  // Başka sayfaya mı geçti, gerçekten mi çıktı? 25 saniye bekle, bu arada yeni işaret geldiyse vazgeç.
  var v = z.v; Utilities.sleep(25000);
  kilit.waitLock(15000);
  try {
    z = JSON.parse(onbellek.get(k) || 'null');
    if (!z || z.v !== v || z.m) return;
    z.m = 1; onbellek.put(k, JSON.stringify(z), 21600);
  } finally { kilit.releaseLock(); }
  eposta_(z, P);
}

function sure_(sn) { var d = Math.floor(sn / 60); return d ? d + ' dakika ' + (sn % 60) + ' saniye' : sn + ' saniye'; }
function metin_(z, bitti) {
  return z.no + '. ziyaretçi ' + (bitti ? sure_(z.sn) + ' kaldı, ' + z.n + ' sayfa gezdi.' : 'şu an sitede.') +
    '\nGeldiği yer: ' + (z.r || 'doğrudan (adresi yazmış ya da uygulamadan açmış)') +
    '\nİlk sayfa: ' + z.ilk + (z.son !== z.ilk ? '\nSon sayfa: ' + z.son : '') +
    '\nCihaz: ' + z.c + '\nGiriş saati: ' + z.saat;
}

function eposta_(z, P) {
  var g = z.g.split('-'), konu = 'enflasyonmetre.online ziyaretçileri, ' + g[2] + '.' + g[1] + '.' + g[0], alt = '\n\nBugünkü sayı sana ait cihazları ve botları içermez.';
  if (MailApp.getRemainingDailyQuota() < 20) return;
  if (z.no <= GUNLUK_TEK) return MailApp.sendEmail(MAIL_TO, z.no + '. ziyaretçi ' + sure_(z.sn) + ' kaldı', metin_(z, true) + alt, { name: 'Enflasyonmetre' });
  var kilit = LockService.getScriptLock(); kilit.waitLock(15000);
  var b;
  try {
    b = JSON.parse(P.getProperty('BIRIKEN') || '[]');
    b.push(z.no + '. ' + z.saat + ', ' + sure_(z.sn) + ', ' + z.n + ' sayfa, ' + z.ilk + (z.r ? ', ' + z.r : ''));
    P.setProperty('BIRIKEN', JSON.stringify(b.length >= 10 ? [] : b));
  } finally { kilit.releaseLock(); }
  if (b.length >= 10) MailApp.sendEmail(MAIL_TO, konu, 'Son ' + b.length + ' ziyaretçi:\n' + b.join('\n') + alt, { name: 'Enflasyonmetre' });
}

function telegram_(z, k, t, onbellek, P) {
  var url = 'https://api.telegram.org/bot' + P.getProperty('TG_TOKEN') + '/';
  var yolla = function (m, v) { v.chat_id = P.getProperty('TG_CHAT'); return JSON.parse(UrlFetchApp.fetch(url + m, { method: 'post', contentType: 'application/json', payload: JSON.stringify(v), muteHttpExceptions: true }).getContentText() || '{}'); };
  var mid = onbellek.get(k + '_t');
  if (!mid) { var c = yolla('sendMessage', { text: metin_(z, t === 'cik') }); if (c.ok) onbellek.put(k + '_t', String(c.result.message_id), 21600); }
  else if (t === 'cik') yolla('editMessageText', { message_id: Number(mid), text: metin_(z, true) });
}

// TG_TOKEN betik özelliği eklendikten ve bota bir mesaj yazıldıktan sonra bir kez çalıştırılır.
function telegramKur() {
  var P = PropertiesService.getScriptProperties(), u = 'https://api.telegram.org/bot' + P.getProperty('TG_TOKEN') + '/';
  var r = JSON.parse(UrlFetchApp.fetch(u + 'getUpdates', { muteHttpExceptions: true }).getContentText()).result || [];
  if (!r.length) throw new Error('Önce Telegram\'da bota bir mesaj yaz, sonra tekrar çalıştır.');
  P.setProperty('TG_CHAT', String(r[r.length - 1].message.chat.id));
  UrlFetchApp.fetch(u + 'sendMessage', { method: 'post', contentType: 'application/json', payload: JSON.stringify({ chat_id: P.getProperty('TG_CHAT'), text: 'Bağlandı. Ziyaretçiler buraya düşecek.' }) });
}
