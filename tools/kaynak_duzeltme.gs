/**
 * 22 Aralık 2026 sepet sağlık kontrolü düzeltmeleri.
 * Kullanım: Apps Script editöründe yeni bir dosyaya yapıştır, sepetDuzeltme22Aralik() fonksiyonunu
 * bir kez çalıştır. Değişiklikleri Log sayfasına yazar. Tekrar çalıştırmak zararsızdır.
 *
 * Kaynaklar sütunları: aktif | tur | grup | kalem | url | yedek_url | icerir | haric | max
 * Tarifeler sütunları: market = H (8), son_guncelleme = L (12)
 */
function sepetDuzeltme22Aralik() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var log = [];

  // [kalem, mevcut url (sorgu) | null = kalemin tüm satırları, yeni sorgu | null, yeni icerir | null, yeni haric]
  var K = [
    ['Badem',              null,        'çiğ badem',     'badem',     'dondurma|magnum|stick|cone|pint|draje|çikolata|kurabiye|ezme|süt|yağ|krema|ml'],
    ['Tava',               null,        'teflon tava',   'tava',      'yoğurt|yoğurdu|ayran|peynir|kaymak'],
    ['Limon',              null,        null,            'limon',     'suyu|sos|tuzu|kolonya|aromalı|limonata|kek|kurabiye|şeker|ml|lt'],
    ['Limon sosu',         null,        null,            'limon sosu','kek|kurabiye|bisküvi|kaplamalı|popkek|hanımeller'],
    ['Vitamin',            null,        null,            'vitamin',   'şampuan|krem|serum|tonik|temizleme|micellar|makyaj|güneş|koruyucu'],
    ['Taze meyve',         'muz',       null,            null,        'süt|cips|kurusu|aromalı|bebek|kek|popkek|kremalı|kefir|bar|yoğurt|protein'],
    ['Taze meyve',         'elma',      null,            null,        'suyu|cips|kurusu|sirke|aromalı|püre|kek|bar|kefir'],
    ['Taze sebze',         'kuru soğan',null,            null,        'cips|halka|toz|taze|kurutul'],
    ['Kibrit',             null,        null,            null,        'cips|cipso'],
    ['Damacana ve pet su', null,        null,            null,        'maden|meyve|soda|şalgam|limonata|gazoz'],
    ['Portakal',           null,        null,            null,        'suyu|fanta|gazoz|aromalı|reçel|ml|lt'],
    ['Mandalina',          null,        null,            null,        'fanta|crown|gazoz|aromalı|suyu|ml|lt'],
    ['Mum',                null,        'tealight mum',  null,        'pasta|oda kokusu|hediyeli|set'],
    ['Havuç',              null,        null,            null,        'suyu|yoğurtlu|tarator|kefir|salata'],
    ['Yoğurt',             null,        null,            null,        'meyveli|içme|dondurma|süzme yoğurt cips|mayası|maya|çilekli'],
    ['Galeta',             null,        null,            null,        'unu'],
    ['Sumak',              null,        null,            null,        'kaju|cips|çerez|kaplamalı'],
    ['Sarımsak',           null,        null,            null,        'toz|sos|turşu'],
    ['Ceviz',              null,        null,            null,        'şampuan|atıştırmalık|kurusu'],
    ['Kedi kumu',          null,        null,            null,        'kürek'],
    ['Bitki çayı',         null,        null,            null,        'pastil'],
    ['Parfüm',             null,        null,            null,        'kalem']
  ];

  var sh = ss.getSheetByName('Kaynaklar');
  var v = sh.getDataRange().getValues();
  K.forEach(function (k) {
    var hit = 0;
    for (var r = 1; r < v.length; r++) {
      if (v[r][1] !== 'marketfiyati' || v[r][3] !== k[0]) continue;
      if (k[1] !== null && String(v[r][4]).trim() !== k[1]) continue;
      if (k[2] !== null) sh.getRange(r + 1, 5).setValue(k[2]);
      if (k[3] !== null) sh.getRange(r + 1, 7).setValue(k[3]);
      sh.getRange(r + 1, 8).setValue(k[4]);
      hit++;
    }
    log.push(k[0] + (k[1] ? ' (' + k[1] + ')' : '') + ': ' + hit + ' satır');
  });

  // Tarifeler: su faturası market etiketleri ve okul/üniversite tarih alanı
  var t = ss.getSheetByName('Tarifeler');
  var tv = t.getDataRange().getValues();
  var su = { 'Ankara': 'ASKİ', 'İzmir': 'İZSU', 'Bursa': 'BUSKİ' };
  for (var i = 1; i < tv.length; i++) {
    if (tv[i][2] === 'Su' && su[tv[i][8]] && tv[i][7] === 'İSKİ') {
      t.getRange(i + 1, 8).setValue(su[tv[i][8]]);
      log.push('Tarife market: ' + tv[i][4] + ' → ' + su[tv[i][8]]);
    }
    if (String(tv[i][11]) === '2026-27') {
      t.getRange(i + 1, 12).setValue(new Date(2026, 8, 1)); // 1 Eylül 2026, 2026-27 dönemi başlangıcı
      log.push('Tarife tarihi: ' + tv[i][4] + ' → 2026-09-01');
    }
  }

  var lg = ss.getSheetByName('Log');
  if (lg) lg.appendRow([new Date(), 'Sepet düzeltmesi (22 Ara): ' + log.join(' | ')]);
  Logger.log(log.join('\n'));
}
