// ==================== SepetDuzelt.gs ====================
/**
 * 28 Aralık 2026 sepet sağlık kontrolünde bulunan yanlış eşleşmeler için tek seferlik düzeltme.
 * Kaynaklar sayfasındaki (SH.SOURCES) marketfiyati satırlarının "içerir" (G) ve "hariç" (H) sütunlarını günceller.
 *  - hariç: mevcut kelimelere eklenir (hiçbiri silinmez)
 *  - içerir: yalnızca aşağıda verilmişse değiştirilir
 *  - pasif: true ise satır pasife alınır (A sütunu = false)
 *  - sorgu: verilmişse arama sorgusu (E) değiştirilir (sorgu yalnızca yanlış ürün getiriyorsa)
 * Apps Script düzenleyicisinde bir kez sepetDuzelt() çalıştır; değişiklikler Otomatik_Kesif sayfasına da yazılır.
 * Önce denemek için sepetDuzeltDene() çalıştır: hiçbir şey yazmadan ne değişeceğini günlüğe döker.
 */
const SEPET_DUZELT = [
  // kalem, eklenecek hariç, yeni içerir (boşsa dokunma), pasif, yeni sorgu (isteğe bağlı)
  ['Puro ve sarma tütün', 'diş|macun|colgate', '', true],          // markette yok; Colgate "tütün kullananlar" geliyordu
  ['Hafıza kartı', 'money|istanbul|ançuez|tarama|fiziki', 'hafıza kartı|micro sd|microsd|sd kart', false, 'micro sd hafıza kartı'],
  ['Viski', 'bardak|bardağ|kadeh', '', false],
  ['Şarap', 'kadeh|bardak|leke|sirke', '', false],
  ['Et', 'kedi|köpek|mama|konserve|pate|puppy|ödül', '', false],
  ['Badem', 'dondurma|magnum|draje|stick|cone', 'badem içi|çiğ badem|kavrulmuş badem|naturel badem', false, 'badem içi'],
  ['Tatlı', 'sert jöle|saç|egos|hobby', '', false],
  ['Damacana ve pet su', 'şalgam', '', false],
  ['Kalem', 'leke', '', false],
  ['Mum', 'oda kokusu|kokusu', '', false],
  ['Vitamin', 'serum|tonik|koruyu|makyaj|revitalift|garnier', '', false],
  ['Yapıştırıcı', 'protez|kirpik|corega', '', false],
  ['Kibrit', 'cips', '', false],
  ['Dereotu', 'cips|aromalı', '', false],
  ['Mantar', 'cips|çerez|aromalı', '', false],
  ['Greyfurt', 'temizleyici|frosch|aromalı|çay', '', false],
  ['Limon', 'deterjan|bulaşık|ice tea', '', false],
  ['Nar', 'maske|garnier|sirke', '', false],
  ['Bebek çorabı', 'kadın|külotlu', 'bebek|çocuk', false],
  ['Balon', 'lego|sakız|baloncuk|sıcak hava', '', false, 'parti balonu'],
  ['Kuş yemi', 'kraker', '', false],
  ['Ananas', 'sirke|tea|golf|dondurul|limonata', '', false],
  ['Mandalina', 'maden suyu|mendil|aromalı', '', false],
  ['Kivi', 'içecek|limonata|kuru', '', false],
  ['Süt', 'sabun|bebek sütü', '', false],
  ['Sütlü tatlı', 'füme', '', false],
  ['Taze meyve', 'kefir|popkek|bar', '', false],
  ['Krema', 'fındık kreması|fıstığı kreması', '', false],
  ['Havuç', 'kefir|püre|tarator|sizzle', '', false],
  ['Ispanak', 'içecek|patlağı|pirinç p', '', false],
  ['Portakal', 'fanta', '', false]
];

function sepetDuzeltDene() { sepetDuzelt_(false); }
function sepetDuzelt() { sepetDuzelt_(true); }

function sepetDuzelt_(yaz) {
  const sh = sheet_(SH.SOURCES), v = sh.getDataRange().getValues();
  const today = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd');
  const kural = {}; SEPET_DUZELT.forEach(r => kural[r[0]] = r);
  const birlestir = (a, b) => {
    const s = [];
    String(a || '').toLocaleLowerCase('tr').split('|').concat(String(b || '').toLocaleLowerCase('tr').split('|'))
      .map(w => w.trim()).filter(Boolean).forEach(w => { if (s.indexOf(w) < 0) s.push(w); });
    return s.join('|');
  };
  const log = [], bulunan = {};
  for (let i = 1; i < v.length; i++) {
    const r = v[i], k = kural[r[3]];
    if (!k || r[1] !== 'marketfiyati') continue;
    bulunan[r[3]] = 1;
    const row = i + 1, eskiInc = String(r[6] || ''), eskiExc = String(r[7] || '');
    const yeniExc = birlestir(eskiExc, k[1]), yeniInc = k[2] ? k[2] : eskiInc, eskiQ = String(r[4] || ''), yeniQ = k[4] || eskiQ;
    const notlar = [];
    if (yeniExc !== eskiExc) notlar.push('hariç: ' + (eskiExc || '-') + ' → ' + yeniExc);
    if (yeniInc !== eskiInc) notlar.push('içerir: ' + (eskiInc || '-') + ' → ' + yeniInc);
    if (yeniQ !== eskiQ) notlar.push('sorgu: ' + eskiQ + ' → ' + yeniQ);
    if (k[3] && r[0] === true) notlar.push('pasife alındı');
    if (!notlar.length) continue;
    if (yaz) {
      sh.getRange(row, 7, 1, 2).setValues([[yeniInc, yeniExc]]);
      if (yeniQ !== eskiQ) sh.getRange(row, 5).setValue(yeniQ);
      if (k[3]) sh.getRange(row, 1).setValue(false);
    }
    log.push([today, 'sepet düzeltme', r[2], r[3], r[4], notlar.join('; ')]);
  }
  SEPET_DUZELT.forEach(k => { if (!bulunan[k[0]]) log.push([today, 'sepet düzeltme', '', k[0], '', 'kaynak satırı bulunamadı (marketfiyati dışı olabilir)']); });
  log.forEach(l => console.log(l.join(' | ')));
  if (yaz && log.length) {
    ensureSheet_(SH_KESIF, ['tarih', 'islem', 'grup', 'kalem', 'sorgu', 'not'], []);
    appendRows_(SH_KESIF, log);
  }
  return log.length;
}
