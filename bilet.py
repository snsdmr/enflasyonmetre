"""İstanbul'dan bilet fiyatları: YHT tarifesi, otobüs ve iç hat tavan fiyatı; hepsi elle güncellenir."""
import html, json, math, os
E = html.escape
# hat: [(yürürlük, tek yön ekonomi TL), ...]  kaynak: TCDD Taşımacılık tarife duyuruları (basından)
YHT_GUN = "2026-08-17"
YHT = {"Ankara": [("2026-01-15", 930), (YHT_GUN, 990)], "Eskişehir": [("2026-01-15", 600), (YHT_GUN, 639)], "Konya": [("2026-01-15", 1355), (YHT_GUN, 1442)]}
# iç hat ekonomi tek yön üst sınırı: Ulaştırma ve Altyapı Bakanlığı (basından)
TAVAN = [("2026-01-01", 6100), ("2026-04-07", 6990)]
# şehirlerarası otobüs, İstanbul çıkışlı tek yön: basında yayımlanan gözlem
OTO_GUN = "2026-11-13"
OTO = {"Ankara": 560, "Bursa": 450, "İzmir": 1100}
# Ramazan Bayramı 2026'nın ilk günü için basında yayımlanan tek yön fiyatlar
BAYRAM = {"İzmir": 1370, "Ankara": 949, "Eskişehir": 870, "Antalya": 1250, "Bursa": 599}
def otobus():
    """(hatlar, endeks): endeks = ilk gün 100, hatların ortanca bilet oranlarının geometrik ortalaması"""
    if not os.path.exists("veri/otobus.json"): return {}, []
    H = json.load(open("veri/otobus.json", encoding="utf-8"))["h"]; G = sorted({k[0] for v in H.values() for k in v}); I = []
    for g in G:
        o = [k[2] / v[0][2] for v in H.values() for k in v if k[0] == g]
        if len(o) >= 5: I.append((g, 100 * math.exp(sum(map(math.log, o)) / len(o))))
    return H, I
def endeks_svg(I):
    if len(I) < 3: return ""
    a, b = min(v for _, v in I) - 2, max(v for _, v in I) + 2; x = lambda i: 44 + i / (len(I) - 1) * 640; y = lambda v: 12 + (b - v) / (b - a) * 170
    return "<div class='trg'><svg viewBox='0 0 700 200' role='img' aria-label='Otobüs bileti endeksi'>" + "".join(f"<path d='M44 {y(v):.0f}H684' stroke='#e4e4e7'/><text x='38' y='{y(v) + 4:.0f}' text-anchor='end'>{v:.0f}</text>" for v in (a, (a + b) / 2, b)) + f"<path d='M{' L'.join(f'{x(i):.1f} {y(v):.1f}' for i, (_, v) in enumerate(I))}' fill='none' stroke='#dc0005' stroke-width='2.4'/></svg></div>"
def uret(page, tr_date, LAST, fmt, faq_ld, faq_html):
    tam = lambda x: f"{x:,.0f}".replace(",", ".")
    g = f"<h1>İstanbul'dan bilet fiyatları</h1><p class='lead'>Tren, otobüs ve uçak kaç lira? Dört kişilik bir aile için gidiş dönüş tutarını da hesapla.</p>"; qa = []
    son = {s: v[-1][1] for s, v in YHT.items()}
    g += f"<h2>Hızlı tren (YHT) bileti</h2><p>TCDD Taşımacılık'ın {tr_date(YHT_GUN)} tarihli zammından sonraki tek yön ekonomi fiyatları. Tarife sabittir, uçak gibi günden güne oynamaz.</p><table><tr><th>İstanbul'dan</th><th>Ocak 2026</th><th>Şimdiki</th><th>Artış</th></tr>" + "".join(f"<tr><td>{s}</td><td>{tam(v[0][1])} TL</td><td><b>{tam(v[-1][1])} TL</b></td><td>%{fmt((v[-1][1] / v[0][1] - 1) * 100, 1)}</td></tr>" for s, v in YHT.items()) + "</table>"
    HO, IE = otobus()
    if HO:
        gun = IE[-1][0] if IE else max(v[-1][0] for v in HO.values()); ilk = IE[0][0] if IE else gun
        L = sorted(((k, v) for k, v in HO.items() if v[-1][0] == gun), key=lambda t: t[1][-1][2])
        g += f"<h2>Otobüs bileti</h2><p>{tr_date(gun)} günü satışta görünen seferlerden. Ortanca, seferlerin yarısının altında, yarısının üstünde kaldığı fiyattır.</p><table><tr><th>İstanbul'dan</th><th>En ucuz</th><th>Ortanca</th>" + ("<th>İlk kayda göre</th>" if ilk != gun else "<th>Bakılan sefer</th>") + "</tr>" + "".join(f"<tr><td>{E(k)}</td><td>{tam(v[-1][1])} TL</td><td><b>{tam(v[-1][2])} TL</b></td><td>" + ((lambda c: f"<span class='{'up' if c > .05 else 'down' if c < -.05 else ''}'>{'değişmedi' if abs(c) < .05 else '%' + fmt(abs(c), 1) + (' arttı' if c > 0 else ' düştü')}</span>")((v[-1][2] / v[0][2] - 1) * 100) if ilk != gun else str(v[-1][3])) + "</td></tr>" for k, v in L) + "</table>"
        if IE: g += f"<h2>Otobüs bileti endeksi: {fmt(IE[-1][1], 1)}</h2><p>{tr_date(ilk)} = 100. {len(L)} hattın ortanca bilet fiyatından her gün hesaplanır." + (f" O günden beri otobüs biletleri ortalama %{fmt(abs(IE[-1][1] - 100), 1)} {'arttı' if IE[-1][1] > 100 else 'düştü'}." if abs(IE[-1][1] - 100) >= .05 else " Grafik, yeni günler eklendikçe burada görünecek." if len(IE) < 3 else "") + "</p>" + endeks_svg(IE)
        ob = [(k, v, HO[k][-1]) for k, v in BAYRAM.items() if k in HO]
        if ob: g += "<h2>Bayramda ne kadardı?</h2><p>Ramazan Bayramı'nın ilk günü (Mart 2026) için haberlerde yer alan fiyatlar ile bugünkü ortanca bilet.</p><table><tr><th>İstanbul'dan</th><th>Bayram</th><th>Şimdi</th></tr>" + "".join(f"<tr><td>{E(k)}</td><td>{tam(v)} TL</td><td>{tam(n[2])} TL</td></tr>" for k, v, n in ob) + "</table>"
        OTO_ = {k: v[-1][2] for k, v in L}; OG = gun
    else:
        OTO_, OG = OTO, OTO_GUN
        g += f"<h2>Otobüs bileti</h2><p>{tr_date(OG)} civarında haberlerde yer alan tek yön fiyatlar. Firmaya, güne ve bayrama göre değişir.</p><table><tr><th>İstanbul'dan</th><th>Tek yön</th><th>Hızlı trenle</th></tr>" + "".join(f"<tr><td>{s}</td><td><b>{tam(p)} TL</b></td><td>{tam(son[s]) + ' TL' if s in son else 'hat yok'}</td></tr>" for s, p in OTO_.items()) + "</table>"
    g += f"<h2>Uçak bileti en fazla kaç lira olabilir?</h2><p>İç hatta ekonomi sınıfı, tek yön ve aktarmasız uçuşta devletin koyduğu bir üst sınır var. Nisan 2026'da {tam(TAVAN[0][1])} TL'den <b>{tam(TAVAN[-1][1])} TL</b>'ye çıktı, artış %{fmt((TAVAN[-1][1] / TAVAN[0][1] - 1) * 100, 1)}. Bundan pahalı bir ekonomi bileti görürsen aktarmalı uçuş, ek hizmet ya da başka sınıf olup olmadığına bak. Bu bir ortalama değil üst sınırdır, erken alınan bilet genellikle bunun çok altındadır.</p>"
    sec = [(f"YHT, {s}", p) for s, p in son.items()] + [(f"Otobüs, {s}", p) for s, p in OTO_.items()]
    g += "<h2>Yolculuk toplam kaça gelir?</h2><div class='kutu'><div class='hf'><label>Güzergâh<select id='bg'>" + "".join(f"<option value='{p}'>{E(a)}: {tam(p)} TL</option>" for a, p in sec) + f"</select></label><label>Kaç kişi?<input id='bk' inputmode='numeric' value='4'></label><label>Yön<select id='by'><option value='2'>Gidiş dönüş</option><option value='1'>Tek yön</option></select></label></div><div class='snc' aria-live='polite'><div><b id='bt'>{tam(sec[0][1] * 8)} TL</b>toplam bilet</div></div></div><p class='kucuk'>Herkes tam bilet alır diye hesaplar. Trende çocuk, öğrenci ve 65 yaş indirimi, uçakta bagaj ücreti sonucu değiştirir.</p>"
    qa += [("İstanbul Ankara hızlı tren bileti kaç TL?", f"Tek yön ekonomi {tam(son['Ankara'])} TL. Bu fiyat {tr_date(YHT_GUN)} tarihli tarifeye aittir, yolculuktan önce TCDD'den teyit et."), ("İç hat uçak bileti tavan fiyatı kaç TL?", f"Nisan 2026 düzenlemesine göre ekonomi sınıfı, tek yön ve aktarmasız uçuşta {tam(TAVAN[-1][1])} TL."), ("İstanbul Ankara otobüs mü tren mi ucuz?", f"Elimizdeki son fiyatlarda otobüs {tam(OTO_['Ankara'])} TL, hızlı tren {tam(son['Ankara'])} TL. Otobüs fiyatı {tr_date(OG)}, tren tarifesi {tr_date(YHT_GUN)} tarihlidir."), ("Kaç kişiyle araba trenden ucuza gelir?", "Yakıt ve geçiş ücreti araçtaki kişi sayısına bölünür, tren bileti bölünmez. Yolun yakıtını akaryakıt sayfamızdaki fiyatla hesaplayıp yukarıdaki toplamla karşılaştır.")]
    g += faq_html(qa) + "<script>(function(){var $=function(i){return document.getElementById(i)},h=function(){var n=Math.max(1,parseInt($('bk').value)||1);$('bt').textContent=(+$('bg').value*n*+$('by').value).toLocaleString('tr-TR',{maximumFractionDigits:0})+' TL'};['bg','bk','by'].forEach(function(i){$(i).oninput=h;$(i).onchange=h});h()})()</script>"
    return [page("/bilet-fiyatlari/", "İstanbul'dan bilet fiyatları: " + "tren, otobüs, uçak", "İstanbul'dan hızlı tren ve otobüs bileti kaç TL, iç hat uçakta tavan fiyat ne kadar? Aile için gidiş dönüş toplamını hesapla.", g, extra_ld=[faq_ld(qa)])]
