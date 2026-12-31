"""İstanbul'dan bilet fiyatları: YHT tarifesi, otobüs ve iç hat tavan fiyatı; hepsi elle güncellenir."""
import html
E = html.escape
# hat: [(yürürlük, tek yön ekonomi TL), ...]  kaynak: TCDD Taşımacılık tarife duyuruları (basından)
YHT_GUN = "2026-08-17"
YHT = {"Ankara": [("2026-01-15", 930), (YHT_GUN, 990)], "Eskişehir": [("2026-01-15", 600), (YHT_GUN, 639)], "Konya": [("2026-01-15", 1355), (YHT_GUN, 1442)]}
# iç hat ekonomi tek yön üst sınırı: Ulaştırma ve Altyapı Bakanlığı (basından)
TAVAN = [("2026-01-01", 6100), ("2026-04-07", 6990)]
# şehirlerarası otobüs, İstanbul çıkışlı tek yön: basında yayımlanan gözlem
OTO_GUN = "2026-11-13"
OTO = {"Ankara": 560, "Bursa": 450, "İzmir": 1100}
def uret(page, tr_date, LAST, fmt, faq_ld, faq_html):
    tam = lambda x: f"{x:,.0f}".replace(",", ".")
    g = f"<h1>İstanbul'dan bilet fiyatları</h1><p class='lead'>Tren, otobüs ve uçak kaç lira? Dört kişilik bir aile için gidiş dönüş tutarını da hesapla.</p>"; qa = []
    son = {s: v[-1][1] for s, v in YHT.items()}
    g += f"<h2>Hızlı tren (YHT) bileti</h2><p>TCDD Taşımacılık'ın {tr_date(YHT_GUN)} tarihli zammından sonraki tek yön ekonomi fiyatları. Tarife sabittir, uçak gibi günden güne oynamaz.</p><table><tr><th>İstanbul'dan</th><th>Ocak 2026</th><th>Şimdiki</th><th>Artış</th></tr>" + "".join(f"<tr><td>{s}</td><td>{tam(v[0][1])} TL</td><td><b>{tam(v[-1][1])} TL</b></td><td>%{fmt((v[-1][1] / v[0][1] - 1) * 100, 1)}</td></tr>" for s, v in YHT.items()) + "</table>"
    g += f"<h2>Otobüs bileti</h2><p>{tr_date(OTO_GUN)} civarında haberlerde yer alan tek yön fiyatlar. Firmaya, güne ve bayrama göre değişir.</p><table><tr><th>İstanbul'dan</th><th>Tek yön</th><th>Hızlı trenle</th></tr>" + "".join(f"<tr><td>{s}</td><td><b>{tam(p)} TL</b></td><td>{tam(son[s]) + ' TL' if s in son else 'hat yok'}</td></tr>" for s, p in OTO.items()) + "</table>"
    g += f"<h2>Uçak bileti en fazla kaç lira olabilir?</h2><p>İç hatta ekonomi sınıfı, tek yön ve aktarmasız uçuşta devletin koyduğu bir üst sınır var. Nisan 2026'da {tam(TAVAN[0][1])} TL'den <b>{tam(TAVAN[-1][1])} TL</b>'ye çıktı, artış %{fmt((TAVAN[-1][1] / TAVAN[0][1] - 1) * 100, 1)}. Bundan pahalı bir ekonomi bileti görürsen aktarmalı uçuş, ek hizmet ya da başka sınıf olup olmadığına bak. Bu bir ortalama değil üst sınırdır, erken alınan bilet genellikle bunun çok altındadır.</p>"
    sec = [(f"YHT, {s}", p) for s, p in son.items()] + [(f"Otobüs, {s}", p) for s, p in OTO.items()]
    g += "<h2>Yolculuk toplam kaça gelir?</h2><div class='kutu'><div class='hf'><label>Güzergâh<select id='bg'>" + "".join(f"<option value='{p}'>{E(a)}: {tam(p)} TL</option>" for a, p in sec) + f"</select></label><label>Kaç kişi?<input id='bk' inputmode='numeric' value='4'></label><label>Yön<select id='by'><option value='2'>Gidiş dönüş</option><option value='1'>Tek yön</option></select></label></div><div class='snc' aria-live='polite'><div><b id='bt'>{tam(sec[0][1] * 8)} TL</b>toplam bilet</div></div></div><p class='kucuk'>Herkes tam bilet alır diye hesaplar. Trende çocuk, öğrenci ve 65 yaş indirimi, uçakta bagaj ücreti sonucu değiştirir.</p>"
    qa += [("İstanbul Ankara hızlı tren bileti kaç TL?", f"Tek yön ekonomi {tam(son['Ankara'])} TL. Bu fiyat {tr_date(YHT_GUN)} tarihli tarifeye aittir, yolculuktan önce TCDD'den teyit et."), ("İç hat uçak bileti tavan fiyatı kaç TL?", f"Nisan 2026 düzenlemesine göre ekonomi sınıfı, tek yön ve aktarmasız uçuşta {tam(TAVAN[-1][1])} TL."), ("İstanbul Ankara otobüs mü tren mi ucuz?", f"Elimizdeki son fiyatlarda otobüs {tam(OTO['Ankara'])} TL, hızlı tren {tam(son['Ankara'])} TL. Otobüs fiyatı {tr_date(OTO_GUN)}, tren tarifesi {tr_date(YHT_GUN)} tarihlidir."), ("Kaç kişiyle araba trenden ucuza gelir?", "Yakıt ve geçiş ücreti araçtaki kişi sayısına bölünür, tren bileti bölünmez. Yolun yakıtını akaryakıt sayfamızdaki fiyatla hesaplayıp yukarıdaki toplamla karşılaştır.")]
    g += faq_html(qa) + "<script>(function(){var $=function(i){return document.getElementById(i)},h=function(){var n=Math.max(1,parseInt($('bk').value)||1);$('bt').textContent=(+$('bg').value*n*+$('by').value).toLocaleString('tr-TR',{maximumFractionDigits:0})+' TL'};['bg','bk','by'].forEach(function(i){$(i).oninput=h;$(i).onchange=h});h()})()</script>"
    return [page("/bilet-fiyatlari/", "İstanbul'dan bilet fiyatları: " + "tren, otobüs, uçak", "İstanbul'dan hızlı tren ve otobüs bileti kaç TL, iç hat uçakta tavan fiyat ne kadar? Aile için gidiş dönüş toplamını hesapla.", g, extra_ld=[faq_ld(qa)])]
