
// ======================================================================
// 23 Aralık 2026: kendi kendine büyüyen veri seti
//  gunlukEk   (11:00) → bölgesel fiyatlar (her gün 3 il/ilçe, sırayla)
//  gunlukEk2  (12:00) → yeni ürün keşfi + bozuk kaynak onarımı + aktüel katalog arşivi
// ======================================================================
const MF_ROT_PER_DAY = 3;
const MF_BOLGE = {
  // Marmara
  'Bursa': [40.1885, 29.0610], 'Kocaeli': [40.7654, 29.9408], 'Tekirdağ': [40.9780, 27.5110],
  // Ege
  'Manisa': [38.6191, 27.4289], 'Denizli': [37.7765, 29.0864], 'Aydın': [37.8450, 27.8396],
  // Akdeniz
  'Antalya': [36.8969, 30.7133], 'Adana': [37.0000, 35.3213], 'Mersin': [36.8121, 34.6415],
  // İç Anadolu
  'Konya': [37.8746, 32.4932], 'Kayseri': [38.7205, 35.4826], 'Eskişehir': [39.7767, 30.5206],
  // Karadeniz
  'Samsun': [41.2867, 36.3300], 'Trabzon': [41.0027, 39.7168], 'Ordu': [40.9839, 37.8764],
  // Doğu Anadolu
  'Erzurum': [39.9043, 41.2679], 'Malatya': [38.3552, 38.3095], 'Elazığ': [38.6810, 39.2264],
  // Güneydoğu Anadolu
  'Gaziantep': [37.0662, 37.3833], 'Diyarbakır': [37.9144, 40.2306], 'Şanlıurfa': [37.1591, 38.7969],
  // İstanbul ilçeleri (ana ölçüm Kadıköy)
  'İstanbul/Bakırköy': [40.9819, 28.8772], 'İstanbul/Esenyurt': [41.0343, 28.6801],
  'İstanbul/Ümraniye': [41.0256, 29.0963], 'İstanbul/Şişli': [41.0602, 28.9877], 'İstanbul/Beylikdüzü': [40.9822, 28.6400]
};
Object.keys(MF_BOLGE).forEach(k => { if (!MF_CITIES[k]) MF_CITIES[k] = MF_BOLGE[k]; });
const SH_BOLGE = 'Bolge_Fiyat', SH_AKTUEL = 'Aktuel_Katalog', SH_KESIF = 'Otomatik_Kesif';

function kurOtomatik() {   // bir kez elle çalıştırılır: 10:00 ana tarama + 11:00 / 12:00 ek işler
  installTrigger();
  ['gunlukEk', 'gunlukEk2'].forEach(f => ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === f).forEach(t => ScriptApp.deleteTrigger(t)));
  ScriptApp.newTrigger('gunlukEk').timeBased().everyDays(1).atHour(11).nearMinute(15).inTimezone('Europe/Istanbul').create();
  ScriptApp.newTrigger('gunlukEk2').timeBased().everyDays(1).atHour(12).nearMinute(15).inTimezone('Europe/Istanbul').create();
}

function mfKaynaklar_() {
  const sh = sheet_(SH.SOURCES), v = sh.getDataRange().getValues();
  return { sh: sh, v: v, rows: v.slice(1).map((r, i) => ({ row: i + 2, r: r })).filter(o => o.r[0] === true && o.r[1] === 'marketfiyati') };
}
function mfFiltre_(p, inc, exc) {
  const t = String(p.title || '').toLocaleLowerCase('tr');
  return (!inc.length || inc.some(w => t.includes(w))) && !exc.some(w => t.includes(w));
}
function mfEnUcuz_(p) {
  let m = 0; (p.productDepotInfoList || []).forEach(d => { if (d.price > 0 && (!m || d.price < m)) m = d.price; }); return m;
}
const medyan_ = a => { if (!a.length) return 0; const s = a.slice().sort((x, y) => x - y), h = s.length >> 1; return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2; };

/** Bölgesel fiyat: her gün sıradaki 3 il/ilçede her kalemin medyan birim fiyatı (Bolge_Fiyat sayfası). */
function gunlukEk() {
  const today = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd');
  ensureSheet_(SH_BOLGE, ['tarih', 'yer', 'grup', 'kalem', 'medyan_birim_fiyat', 'birim', 'urun_sayisi', 'en_dusuk', 'en_yuksek'], []);
  const locs = Object.keys(MF_BOLGE), props = PropertiesService.getScriptProperties();
  const bas = Number(props.getProperty('bolge_sira') || 0), sec = [];
  for (let i = 0; i < MF_ROT_PER_DAY; i++) sec.push(locs[(bas + i) % locs.length]);
  const K = mfKaynaklar_(), gor = {}, temel = K.rows.filter(o => { const k = o.r[3]; if (gor[k]) return false; gor[k] = 1; return true; });
  const out = [];
  sec.forEach(yer => {
    const c = MF_CITIES[yer], dep = mfDepots_(yer);
    const res = mfPost_('search', temel.map(o => ({ pages: 0, size: 12, keywords: String(o.r[4]), latitude: c[0], longitude: c[1], distance: 5, depots: dep })));
    temel.forEach((o, k) => {
      const r = res[k]; if (!r || !r.content) return;
      const inc = String(o.r[6] || '').toLocaleLowerCase('tr').split('|').filter(Boolean), exc = String(o.r[7] || '').toLocaleLowerCase('tr').split('|').filter(Boolean);
      const ups = []; let birim = '';
      r.content.filter(p => mfFiltre_(p, inc, exc)).slice(0, 6).forEach(p => {
        const fiyat = mfEnUcuz_(p); if (!fiyat) return;
        const sz = parseSize_(String(p.refinedVolumeOrWeight || p.title), o.r[3]);
        if (sz.qty > 0) { ups.push(fiyat / sz.qty); birim = sz.unit; } 
      });
      if (ups.length) out.push([today, yer, String(o.r[2]), o.r[3], Math.round(medyan_(ups) * 100) / 100, birim, ups.length,
        Math.round(Math.min.apply(null, ups) * 100) / 100, Math.round(Math.max.apply(null, ups) * 100) / 100]);
    });
  });
  if (out.length) appendRows_(SH_BOLGE, out);
  props.setProperty('bolge_sira', String((bas + MF_ROT_PER_DAY) % locs.length));
}

/** Yeni ürün keşfi + bozuk kaynak onarımı + aktüel katalog arşivi. */
function gunlukEk2() {
  const t0 = Date.now();
  try { otoKesif_(); } catch (e) { console.log('keşif: ' + e); }
  try { otoOnarim_(); } catch (e) { console.log('onarım: ' + e); }
  try { if (Date.now() - t0 < 200000) aktuelArsiv_(); } catch (e) { console.log('aktüel: ' + e); }
}

function otoKesif_() {
  ensureSheet_(SH_KESIF, ['tarih', 'islem', 'grup', 'kalem', 'sorgu', 'not'], []);
  const props = PropertiesService.getScriptProperties(), K = mfKaynaklar_(), today = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd');
  const var_ = {}; K.v.slice(1).forEach(r => var_[String(r[4]).toLocaleLowerCase('tr')] = 1);
  let sira = Number(props.getProperty('kesif_sira') || 0);
  const aday = [];
  while (aday.length < 12 && sira < MF_TOHUM.length) { const t = MF_TOHUM[sira++]; if (!var_[t[2].toLocaleLowerCase('tr')]) aday.push(t); }
  props.setProperty('kesif_sira', String(sira >= MF_TOHUM.length ? 0 : sira));
  if (!aday.length) return;
  const c = MF_CITIES['İstanbul'], dep = mfDepots_('İstanbul');
  const res = mfPost_('search', aday.map(t => ({ pages: 0, size: 12, keywords: t[2], latitude: c[0], longitude: c[1], distance: 5, depots: dep })));
  const ekle = [], log = [];
  aday.forEach((t, k) => {
    const r = res[k], inc = String(t[3]).split('|'), exc = String(t[4] || '').split('|').filter(Boolean);
    const n = r && r.content ? r.content.filter(p => mfFiltre_(p, inc, exc)).length : 0;
    if (n >= 2) { ekle.push([true, 'marketfiyati', t[0], t[1], t[2], 'İstanbul', t[3], t[4] || '', 8]); log.push([today, 'eklendi', t[0], t[1], t[2], n + ' ürün']); }
    else log.push([today, 'atlandı', t[0], t[1], t[2], 'sonuç yok']);
  });
  if (ekle.length) appendRows_(SH.SOURCES, ekle);
  if (log.length) appendRows_(SH_KESIF, log);
}

/** Her gün sıradaki 20 kaynağı dener; 3 gün üst üste boş gelirse sorguyu "1 kg"/kısa hâle çevirir, 6 günde pasifler. */
function otoOnarim_() {
  ensureSheet_(SH_KESIF, ['tarih', 'islem', 'grup', 'kalem', 'sorgu', 'not'], []);
  const props = PropertiesService.getScriptProperties(), K = mfKaynaklar_(), today = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd');
  if (!K.rows.length) return;
  const fail = JSON.parse(props.getProperty('mf_fail') || '{}');
  let sira = Number(props.getProperty('onarim_sira') || 0); if (sira >= K.rows.length) sira = 0;
  const parti = K.rows.slice(sira, sira + 20);
  props.setProperty('onarim_sira', String(sira + 20 >= K.rows.length ? 0 : sira + 20));
  const c = MF_CITIES['İstanbul'], dep = mfDepots_('İstanbul');
  const res = mfPost_('search', parti.map(o => ({ pages: 0, size: 12, keywords: String(o.r[4]), latitude: c[0], longitude: c[1], distance: 5, depots: dep })));
  const log = [];
  parti.forEach((o, k) => {
    const r = res[k], inc = String(o.r[6] || '').toLocaleLowerCase('tr').split('|').filter(Boolean), exc = String(o.r[7] || '').toLocaleLowerCase('tr').split('|').filter(Boolean);
    const n = r && r.content ? r.content.filter(p => mfFiltre_(p, inc, exc)).length : 0;
    const key = o.r[3] + '|' + o.r[4];
    if (n) { delete fail[key]; return; }
    fail[key] = (fail[key] || 0) + 1;
    if (fail[key] === 3) {
      const q = String(o.r[4]), yeni = /\d\s*(kg|gr|g|lt|l|ml)\b/i.test(q) ? q.split(' ').slice(0, 1).join(' ') : q + ' 1 kg';
      K.sh.getRange(o.row, 5).setValue(yeni); log.push([today, 'sorgu değişti', o.r[2], o.r[3], yeni, 'eski: ' + q]);
    } else if (fail[key] >= 6) {
      K.sh.getRange(o.row, 1).setValue(false); delete fail[key]; log.push([today, 'pasife alındı', o.r[2], o.r[3], o.r[4], '6 denemede sonuç yok']);
    }
  });
  props.setProperty('mf_fail', JSON.stringify(fail).slice(0, 8500));
  if (log.length) appendRows_(SH_KESIF, log);
}

/** Aktüel katalog / broşür sayfalarını günlük arşivler: değiştiyse HTML Drive'a, görseller ve fiyatlı satırlar sayfaya. */
const AKTUEL_KAYNAK = [
  ['BİM', 'https://www.bim.com.tr/Categories/100/aktuel-urunler.aspx'],
  ['A101', 'https://www.a101.com.tr/aldin-aldin'],
  ['A101', 'https://www.a101.com.tr/haftanin-yildizlari'],
  ['ŞOK', 'https://www.sokmarket.com.tr/haftanin-firsatlari'],
  ['Migros', 'https://www.migros.com.tr/kampanyalar'],
  ['CarrefourSA', 'https://www.carrefoursa.com/kampanyalar'],
  ['Hakmar', 'https://www.hakmarexpress.com.tr/kampanyalar'],
  ['Tarım Kredi', 'https://www.tarimkredikoop.com.tr/kampanyalar'],
  ['File', 'https://www.file.com.tr/kampanyalar'],
  ['Metro', 'https://www.metro-tr.com/kampanyalar'],
  ['Macrocenter', 'https://www.macrocenter.com.tr/kampanyalar'],
  ['Onur Market', 'https://www.onurmarket.com/kampanyalar'],
  ['Bizim Toptan', 'https://www.bizimtoptan.com.tr/kampanyalar'],
  ['Kataloglar (derleme)', 'https://www.aktuelkatalogu.com/'],
  ['Kataloglar (derleme)', 'https://www.brosurler.com/']
];
function aktuelArsiv_() {
  ensureSheet_(SH_AKTUEL, ['tarih', 'market', 'tur', 'baslik', 'fiyat', 'baglanti', 'kaynak'], []);
  const today = Utilities.formatDate(new Date(), 'Europe/Istanbul', 'yyyy-MM-dd'), props = PropertiesService.getScriptProperties();
  const it = DriveApp.getFoldersByName(CFG.DRIVE_FOLDER), kok = it.hasNext() ? it.next() : DriveApp.createFolder(CFG.DRIVE_FOLDER);
  const alt = (f, n) => { const i = f.getFoldersByName(n); return i.hasNext() ? i.next() : f.createFolder(n); };
  const klasor = alt(alt(kok, 'arsiv'), 'aktuel_katalog');
  const res = UrlFetchApp.fetchAll(AKTUEL_KAYNAK.map(a => ({ url: a[1], muteHttpExceptions: true, followRedirects: true, headers: { 'User-Agent': CFG.USER_AGENT, 'Accept-Language': 'tr-TR,tr' } })));
  const out = [];
  AKTUEL_KAYNAK.forEach((a, k) => {
    let html = ''; try { if (res[k].getResponseCode() === 200) html = res[k].getContentText(); } catch (e) {}
    if (!html) { out.push([today, a[0], 'okunamadı', '', '', a[1], a[1]]); return; }
    const hash = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, html.replace(/\s+/g, ' ').replace(/<script[\s\S]*?<\/script>/gi, ''))), hk = 'akt_' + a[1].length + '_' + a[0];
    if (props.getProperty(hk) === hash) return;           // değişmemiş, tekrar kaydetme
    props.setProperty(hk, hash);
    klasor.createFile(today + '_' + a[0].replace(/[^\wçğıöşüÇĞİÖŞÜ]+/g, '_') + '_' + k + '.html', html, MimeType.HTML);
    const gor = {}, img = /<img[^>]+(?:data-src|src)="([^"]+)"[^>]*?(?:alt="([^"]*)")?/gi; let m, ni = 0;
    while ((m = img.exec(html)) && ni < 150) {
      const u = m[1]; if (!/aktuel|katalog|brosur|broşür|kampanya|firsat|insert|banner|product|urun/i.test(u + ' ' + (m[2] || '')) || gor[u]) continue;
      gor[u] = 1; ni++; out.push([today, a[0], 'görsel', (m[2] || '').slice(0, 200), '', u.startsWith('http') ? u : a[1].replace(/(https?:\/\/[^/]+).*/, '$1') + (u.startsWith('/') ? '' : '/') + u, a[1]]);
    }
    const txt = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]+>/g, '\n').replace(/&nbsp;/g, ' ').replace(/[ \t]+/g, ' ');
    const sat = txt.split('\n').map(s => s.trim()).filter(Boolean), fy = /^(\d{1,3}(?:\.\d{3})*|\d+)(?:[,.](\d{1,2}))?\s*(?:TL|₺)?$/;
    let nf = 0;
    for (let i = 1; i < sat.length && nf < 300; i++) {
      const s = sat[i].replace(/₺|TL/g, '').trim();
      if (/(TL|₺)/.test(sat[i]) && fy.test(s) && sat[i - 1].length > 4 && sat[i - 1].length < 140 && !/(TL|₺)/.test(sat[i - 1])) {
        const mm = s.match(fy); out.push([today, a[0], 'ürün', sat[i - 1], Number(mm[1].replace(/\./g, '') + '.' + (mm[2] || '0')), '', a[1]]); nf++;
      }
    }
  });
  if (out.length) appendRows_(SH_AKTUEL, out);
}

/** Keşif tohumları: [grup, kalem, sorgu, içerir, hariç] — her gün 12 tanesi denenir, sonuç verenler kaynaklara eklenir. */
const MF_TOHUM = [
  ['01','Pirinç','basmati pirinç','pirinç',''],['01','Makarna','burgu makarna','makarna',''],['01','Makarna','erişte','erişte',''],
  ['01','Un','tam buğday unu','un','kurabiye|kek'],['01','Ekmek','tost ekmeği','ekmek',''],['01','Ekmek','lavaş','lavaş',''],
  ['01','Unlu mamul','galeta','galeta',''],['01','Unlu mamul','grissini','grissini',''],['01','Unlu mamul','kruvasan','kruvasan',''],
  ['01','Bisküvi','kraker','kraker',''],['01','Bisküvi','yulaflı bisküvi','bisküvi',''],['01','Gofret','gofret','gofret',''],
  ['01','Çikolata','bitter çikolata','çikolata',''],['01','Çikolata','sütlü çikolata','çikolata',''],['01','Şekerleme','sakız','sakız',''],
  ['01','Şekerleme','jelibon','jelibon|yumuşak şeker',''],['01','Dondurma','dondurma','dondurma',''],['01','Kek','paket kek','kek','kalıp|un'],
  ['01','Süt','laktozsuz süt','süt','çikolata'],['01','Süt','keçi sütü','süt',''],['01','Yoğurt','süzme yoğurt','yoğurt',''],
  ['01','Ayran','kefir','kefir',''],['01','Peynir','kaşar peyniri','kaşar',''],['01','Peynir','tulum peyniri','tulum',''],
  ['01','Peynir','labne','labne',''],['01','Peynir','lor peyniri','lor',''],['01','Peynir','krem peynir','krem peynir',''],
  ['01','Tereyağı','margarin','margarin',''],['01','Yumurta','yumurta 30lu','yumurta',''],['01','Et','kuzu eti','kuzu','çorba'],
  ['01','Et','dana kuşbaşı','kuşbaşı',''],['01','Et','köfte','köfte','harç|baharat'],['01','Tavuk','tavuk baget','baget',''],
  ['01','Tavuk','bütün tavuk','tavuk','çorba|bulyon'],['01','Tavuk','tavuk kanat','kanat',''],['01','Şarküteri','salam','salam',''],
  ['01','Şarküteri','sosis','sosis',''],['01','Şarküteri','pastırma','pastırma',''],['01','Balık','ton balığı','ton',''],
  ['01','Balık','somon','somon',''],['01','Balık','hamsi','hamsi',''],['01','Balık','levrek','levrek',''],['01','Balık','çipura','çipura',''],
  ['01','Bakliyat','yeşil mercimek','mercimek',''],['01','Bakliyat','barbunya','barbunya',''],['01','Bakliyat','pilavlık bulgur','bulgur',''],
  ['01','Yağ','zeytinyağı','zeytinyağ',''],['01','Yağ','fındık yağı','yağ',''],['01','Yağ','mısırözü yağı','yağ',''],
  ['01','Kahvaltılık','bal','bal','balık|balsam'],['01','Kahvaltılık','pekmez','pekmez',''],['01','Kahvaltılık','reçel','reçel',''],
  ['01','Kahvaltılık','fındık ezmesi','ezme|kakaolu',''],['01','Kahvaltılık','tahin','tahin','helva'],['01','Kahvaltılık','fıstık ezmesi','fıstık ezmesi',''],
  ['01','Kahvaltılık','yulaf ezmesi','yulaf',''],['01','Kahvaltılık','granola','granola',''],['01','Konserve','mısır konservesi','mısır',''],
  ['01','Konserve','bezelye konservesi','bezelye',''],['01','Konserve','nohut konservesi','nohut',''],['01','Konserve','közlenmiş patlıcan','patlıcan',''],
  ['01','Sos','ketçap','ketçap',''],['01','Sos','mayonez','mayonez',''],['01','Sos','hardal','hardal',''],['01','Sos','nar ekşisi','nar ekşi',''],
  ['01','Sos','soya sosu','soya',''],['01','Baharat','kimyon','kimyon',''],['01','Baharat','nane','nane','sakız|şeker'],
  ['01','Baharat','kekik','kekik',''],['01','Baharat','sumak','sumak',''],['01','Baharat','toz biber','biber',''],
  ['01','Tuz','tuz','tuz','tuzlu'],['01','Şeker','toz şeker','şeker','şekersiz|şekerleme'],['01','Şeker','küp şeker','şeker',''],
  ['01','Tatlandırıcı','tatlandırıcı','tatlandırıcı',''],['01','Hamur işi','yufka','yufka',''],['01','Hamur işi','milföy','milföy',''],
  ['01','Dondurulmuş','dondurulmuş pizza','pizza',''],['01','Dondurulmuş','dondurulmuş börek','börek',''],['01','Dondurulmuş','mantı','mantı',''],
  ['01','Hazır gıda','hazır çorba','çorba',''],['01','Hazır gıda','noodle','noodle',''],['01','Hazır gıda','hazır yemek','yemek',''],
  ['01','Tatlı','puding','puding',''],['01','Tatlı','krem şanti','şanti',''],['01','Tatlı','jöle','jöle',''],['01','Tatlı','irmik helvası','helva',''],
  ['01','Kuruyemiş','badem','badem',''],['01','Kuruyemiş','kaju','kaju',''],['01','Kuruyemiş','yer fıstığı','yer fıstığı',''],
  ['01','Kuruyemiş','kabak çekirdeği','kabak çekirdeğ',''],['01','Kuruyemiş','karışık kuruyemiş','kuruyemiş',''],
  ['01','Çay','yeşil çay','çay',''],['01','Çay','bitki çayı','çay',''],['01','Kahve','türk kahvesi','kahve',''],
  ['01','Kahve','hazır kahve','kahve',''],['01','Kahve','filtre kahve','kahve',''],['01','Kakao','sıcak çikolata','çikolata',''],
  ['01','Su','maden suyu','maden suyu|soda',''],['01','Su','pet su 5 lt','su','sabun|şampuan'],['01','İçecek','kola','kola',''],
  ['01','İçecek','gazoz','gazoz',''],['01','İçecek','soğuk çay','ice tea|soğuk çay',''],['01','İçecek','enerji içeceği','enerji',''],
  ['01','İçecek','şalgam suyu','şalgam',''],['01','İçecek','boza','boza',''],['01','İçecek','limonata','limonata',''],
  ['01','Bebek','bebek maması','mama','kedi|köpek'],['01','Bebek','devam sütü','devam sütü',''],['01','Bebek','bebek bisküvisi','bisküvi',''],
  ['05','Temizlik','çamaşır suyu','çamaşır suyu',''],['05','Temizlik','yüzey temizleyici','temizleyici',''],['05','Temizlik','cam sil','cam',''],
  ['05','Temizlik','yumuşatıcı','yumuşatıcı',''],['05','Temizlik','toz deterjan','deterjan',''],['05','Temizlik','sıvı deterjan','deterjan',''],
  ['05','Temizlik','bulaşık deterjanı','bulaşık',''],['05','Temizlik','bulaşık makinesi tableti','tablet',''],['05','Temizlik','kireç çözücü','kireç',''],
  ['05','Temizlik','arap sabunu','sabun',''],['05','Kâğıt','tuvalet kağıdı','tuvalet kağıd',''],['05','Kâğıt','kağıt havlu','havlu',''],
  ['05','Kâğıt','peçete','peçete',''],['05','Kâğıt','ıslak mendil','mendil',''],['05','Ev','çöp poşeti','çöp',''],
  ['05','Ev','streç film','streç',''],['05','Ev','alüminyum folyo','folyo',''],['05','Ev','buzdolabı poşeti','poşet',''],
  ['05','Ev','sünger','sünger',''],['05','Ev','pil','pil',''],['05','Ev','ampul','ampul',''],['05','Ev','çakmak','çakmak',''],
  ['05','Ev','kibrit','kibrit',''],['05','Ev','mum','mum',''],['05','Evcil hayvan','kedi maması','kedi',''],
  ['05','Evcil hayvan','köpek maması','köpek',''],['05','Evcil hayvan','kedi kumu','kum',''],
  ['12','Kişisel bakım','şampuan','şampuan',''],['12','Kişisel bakım','saç kremi','saç kremi',''],['12','Kişisel bakım','duş jeli','duş',''],
  ['12','Kişisel bakım','katı sabun','sabun','bulaşık|çamaşır'],['12','Kişisel bakım','tıraş bıçağı','tıraş',''],['12','Kişisel bakım','tıraş köpüğü','köpük',''],
  ['12','Kişisel bakım','kolonya','kolonya',''],['12','Kişisel bakım','el kremi','krem',''],['12','Kişisel bakım','güneş kremi','güneş',''],
  ['12','Kişisel bakım','pamuk','pamuk',''],['12','Kişisel bakım','kulak çubuğu','çubuk',''],['12','Kişisel bakım','hijyenik ped','ped',''],
  ['12','Kişisel bakım','bebek bezi','bebek bezi',''],['12','Kişisel bakım','yetişkin bezi','bez',''],['12','Kişisel bakım','diş ipi','diş ipi',''],
  ['12','Kişisel bakım','ağız çalkalama suyu','ağız',''],['12','Kişisel bakım','saç boyası','boya',''],['12','Kişisel bakım','jöle saç','jöle',''],
  ['12','Kişisel bakım','makyaj temizleme','makyaj',''],['12','Kişisel bakım','tırnak makası','makas','']
];
