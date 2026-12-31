"""Ana sayfadaki kur/altın/trafik kutuları ve /doviz-altin/ sayfası."""
import datetime, html, json, os
E = html.escape
HARITA = "https://uym.ibb.gov.tr/yharita6/"
AD = {"USD": "Dolar", "EUR": "Euro", "GBP": "Sterlin", "CHF": "İsviçre frangı", "SAR": "Suudi riyali", "GRA": "Gram altın", "CEYREKALTIN": "Çeyrek altın", "YARIMALTIN": "Yarım altın", "TAMALTIN": "Tam altın", "CUMHURIYETALTINI": "Cumhuriyet altını", "YIA": "22 ayar bilezik (gram)", "GUMUS": "Gram gümüş"}
AGIR = {"CEYREKALTIN": 1.754, "YARIMALTIN": 3.508, "TAMALTIN": 7.016, "CUMHURIYETALTINI": 7.216}   # gram, 22 ayar
P = json.load(open("veri/piyasa.json", encoding="utf-8")) if os.path.exists("veri/piyasa.json") else None
JS = "<script src='/assets/piyasa.js?v=1' defer></script>"
def para(n, tam=False):
    o = 0 if tam and n >= 1000 else 2
    return f"{n:,.{o}f}".replace(",", "_").replace(".", ",").replace("_", ".")
def deg(c): return "değişmedi" if abs(c) < .005 else ("▲" if c > 0 else "▼") + " %" + para(abs(c))
def kutular():
    if not P: return []
    return [f"<a href='/doviz-altin/' data-k='{k}' data-tam='1'><span>{AD[k].replace(' altını', "<u class='gn_'> altını</u>")}</span><b class='sa_'>{para(P['s'][k][1], True)} TL</b><i class='dg_'>{deg(P['s'][k][2])}</i></a>" for k in ("USD", "EUR", "GBP", "GRA", "CEYREKALTIN", "CUMHURIYETALTINI") if k in P["s"]]
def trafik(): return f"<a href='{HARITA}' target='_blank' rel='noopener' data-trafik><span>İstanbul trafiği</span><b class='sa_'>–</b><i class='dg_'>yoğunluk</i></a>"
def kaynak(tr_date):
    if not P: return ""
    return f"<p class='pkn'>Kur ve altın satış fiyatı, saat <span class='psa'>{P['t'][11:16]}</span>. Kaynak: Trunçgil Finans, İBB.</p>" + JS
def uret(page, tr_date, faq_ld, faq_html):
    if not P: return []
    s = P["s"]; gun = tr_date(P["t"][:10])
    def tb(L): return "<table class='pyt'><tr><th></th><th>Alış</th><th>Satış</th><th>Bugün</th></tr>" + "".join(f"<tr data-k='{k}' data-tam='1'><td>{AD[k]}</td><td class='al_'>{para(s[k][0], True)} TL</td><td><b class='sa_'>{para(s[k][1], True)} TL</b></td><td><span data-r='1' class='dg_ {'up' if s[k][2] > .004 else 'down' if s[k][2] < -.004 else ''}'>{deg(s[k][2])}</span></td></tr>" for k in L if k in s) + "</table>"
    h = f"<h1>Dolar, euro ve altın fiyatları</h1><p class='lead'>Serbest piyasa alış ve satış fiyatları. {gun}, saat <span class='psa'>{P['t'][11:16]}</span>. Sayfa açıkken dakikada bir yenilenir.</p>"
    h += "<h2>Altın</h2>" + tb(["GRA", "CEYREKALTIN", "YARIMALTIN", "TAMALTIN", "CUMHURIYETALTINI", "YIA", "GUMUS"])
    h += "<h2>Döviz</h2>" + tb(["USD", "EUR", "GBP", "CHF", "SAR"])
    h += "<h2>Kaç lira eder?</h2><div class='kutu'><div class='hf'><label>Miktar<input id='pm' inputmode='decimal' value='1'></label><label>Birim<select id='pb'>" + "".join(f"<option value='{k}'{' selected' if k == 'CEYREKALTIN' else ''}>{AD[k]}</option>" for k in AD if k in s) + f"</select></label></div><div class='snc' aria-live='polite'><div><b id='p1_'>{para(s['CEYREKALTIN'][0])} TL</b>bozdurursan eline geçen</div><div><b id='p2_'>{para(s['CEYREKALTIN'][1])} TL</b>almak istersen ödeyeceğin</div></div></div><p class='kucuk'>Kuyumcu ve bankanın kendi fiyatı bundan farklı olabilir.</p>"
    g = s["GRA"][1]
    h += "<h2>Çeyreğin içinde kaç liralık altın var?</h2><p>Çeyrek, yarım, tam ve cumhuriyet altını 22 ayardır, yani 1000 gramında 916 gram saf altın bulunur. İçindeki altının değerini gram fiyatından hesapladık. Aradaki fark basım ve satış payıdır.</p><div class='kay_'><table><tr><th></th><th>Ağırlık</th><th>İçindeki altın</th><th>Satış</th><th>Fark</th></tr>" + "".join(f"<tr><td>{AD[k]}</td><td>{str(w).replace('.', ',')} g</td><td>{para(w * .916 * g, True)} TL</td><td>{para(s[k][1], True)} TL</td><td>%{f'{(s[k][1] / (w * .916 * g) - 1) * 100:.1f}'.replace('.', ',')}</td></tr>" for k, w in AGIR.items() if k in s) + f"</table></div><p class='kucuk'>Bu tablo günde bir kez hesaplanır: {gun}, {P['t'][11:16]}.</p>"
    G = sorted(P["g"].items())
    if len(G) >= 3:
        h += "<h2>Son günler</h2><table><tr><th>Gün</th><th>Dolar</th><th>Euro</th><th>Gram altın</th></tr>" + "".join(f"<tr><td>{tr_date(d)}</td>" + "".join(f"<td>{para(v[k]) if k in v else '-'}</td>" for k in ("USD", "EUR", "GRA")) + "</tr>" for d, v in G[-14:][::-1]) + "</table>"
    h += f"<h2>İstanbul'da trafik şu an ne kadar yoğun?</h2><div class='ptr' data-trafik><b class='sa_'>–</b><span class='dg_'>İBB'den alınıyor</span></div><p>İstanbul Büyükşehir Belediyesi'nin trafik yoğunluk oranı. %0 yollar boş, %100 tamamen kilitli demektir. <a href='{HARITA}' target='_blank' rel='noopener'>Canlı yol haritasını aç</a></p>"
    qa = [("Çeyrek altın kaç TL?", f"{gun} saat {P['t'][11:16]} kaydında çeyrek altının satış fiyatı {para(s['CEYREKALTIN'][1])} TL, alış fiyatı {para(s['CEYREKALTIN'][0])} TL. Güncel rakam sayfanın üstündeki tabloda."), ("Alış ve satış fiyatı ne demek?", "Alış, kuyumcunun ya da bankanın senden aldığı fiyattır, yani bozdurursan eline geçen. Satış ise onun sana sattığı fiyattır."), ("Bu fiyatlar resmi mi?", "Hayır, serbest piyasa fiyatlarıdır. Resmi döviz kurunu Merkez Bankası iş günlerinde ayrıca açıklar.")]
    h += faq_html(qa) + "<p class='kucuk'>Kaynak: <a href='https://finans.truncgil.com/' target='_blank' rel='noopener'>Trunçgil Finans</a> ve İBB. Yatırım tavsiyesi değildir.</p>" + JS
    h += "<script>(function(){var P=" + json.dumps({k: v[:2] for k, v in s.items()}) + ",$=function(i){return document.getElementById(i)},f=function(n){return n.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})+' TL'};function h(){var m=$('pm').value.trim();m=parseFloat(m.indexOf(',')>-1?m.replace(/\\./g,'').replace(',','.'):m)||0;var x=P[$('pb').value];$('p1_').textContent=f(m*x[0]);$('p2_').textContent=f(m*x[1])}$('pm').oninput=h;$('pb').onchange=h;document.addEventListener('piyasa',function(){for(var k in P){var y=window.PIYASA[k];if(y&&y.selling&&y.buying)P[k]=[y.buying,y.selling]}h()})})()</script>"
    return [page("/doviz-altin/", "Dolar, euro, gram ve çeyrek altın fiyatı", "Dolar, euro, sterlin kuru; gram, çeyrek, yarım ve cumhuriyet altını alış satış fiyatları. Çeyreğin içindeki altının değeri ve çevirici.", h, extra_ld=[faq_ld(qa)])]
