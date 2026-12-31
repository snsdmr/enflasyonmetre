"""Tek tek yazılmış sayfalar: her biri ayrı bir soruya, ayrı bir hesapla cevap verir. Şablondan çoğaltılmaz.
Rakamların hepsi o günün fiyat dosyasından ve fiyat geçmişinden gelir."""
import datetime, html, json, re
from collections import defaultdict
E = html.escape
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
AR = '<form class="ara acik_" action="/fiyatlar/" role="search" autocomplete="off"><input name="q" type="search" aria-label="Ürün ara" placeholder="{}" required><button class="btn">Fiyat ara</button></form>'
JS0 = "var tl=function(x){return x.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})+' TL'},$=function(i){return document.getElementById(i)},es=function(x){return String(x).replace(/[&<>\"']/g,function(c){return '&#'+c.charCodeAt(0)+';'})};"

def uret(page, tr_date, LAST, fmt, tl_lower, FU, GEC, NT, NR, yabanci, ub, faq_ld, faq_html, LV):
    urls = []; P = [x for x in FU.values() if not yabanci(x["i"], x["n"])]; tam = lambda x: f"{x:,.0f}".replace(",", ".")
    ZN = [x["m"] for x in LV]; bugun = datetime.date.fromisoformat(LAST)
    def rafta(kalem, var, yok, lo, hi):
        """Boyu [lo, hi] aralığında olan ürünlerden her markette en ucuzu: {market: (fiyat, ad, kalem)}"""
        o = {}
        for x in P:
            a = tl_lower(x["n"])
            if x["i"] not in kalem or not re.search(var, a) or yok and re.search(yok, a): continue
            for m, p, u, _ in x["f"].values():
                if u and lo <= p / u <= hi and (m not in o or p < o[m][0]): o[m] = (p, x["n"], x["i"])
        return o
    def kalemler(T): return [(ad, r) for ad, *k in T for r in [rafta(*k)] if len(r) >= 2]
    en = lambda r: min(((p, m, n, i) for m, (p, n, i) in r.items()))
    def marketler(K):
        """Her market için aynı listenin tutarı. Markette olmayan ürün, en ucuz olduğu yerden sayılır."""
        o = []
        for m in ZN:
            v = sum(m in r for _, r in K)
            if v >= len(K) * .6: o.append((sum(r[m][0] if m in r else en(r)[0] for _, r in K), m, v))
        return sorted(o)
    OZEL = r"organik|glutensiz|laktozsuz|tam buğday|kepekli|bebek|esmer|siyez"

    # ---------------- Ramazan kolisi ----------------
    K = kalemler([("Pirinç, 1 kg", {"Pirinç"}, ".", OZEL + "|basmati|yasemin", .9, 1.1), ("Kırmızı mercimek, 1 kg", {"Bakliyat"}, "kırmızı mercimek", OZEL, .9, 1.1), ("Pilavlık bulgur, 1 kg", {"Bakliyat"}, "bulgur", OZEL + "|köftelik", .9, 1.1),
        ("Nohut, 1 kg", {"Bakliyat"}, "nohut", OZEL, .9, 1.1), ("Kuru fasulye, 1 kg", {"Bakliyat"}, "fasulye", OZEL, .9, 1.1), ("Makarna, 500 g", {"Makarna"}, ".", OZEL, .45, .55), ("Un, 2 kg", {"Un"}, ".", OZEL, 1.8, 2.2), ("Toz şeker, 1-3 kg", {"Şeker"}, "şeker", OZEL + "|küp|pudra", .9, 3.1),
        ("Ayçiçek yağı, 1 litre", {"Ayçiçek yağı"}, ".", OZEL, .9, 1.1), ("Domates salçası, 830 g", {"Domates salçası"}, ".", OZEL, .65, .9), ("Siyah çay, 500 g", {"Çay ve kahve"}, "çay", OZEL + "|yeşil|bitki|poşet|soğuk", .45, .55), ("Tuz, 750 g", {"Tuz"}, ".", OZEL + "|altın|himalaya|salamura", .7, 1.6), ("Hurma, 200-500 g", {"Hurma"}, "hurma", OZEL + "|fıstıklı|şeftali", .19, .55)])
    if len(K) >= 10:
        top = sum(en(r)[0] for _, r in K); ML = marketler(K); bas, bay = datetime.date(2027, 2, 8), datetime.date(2027, 3, 9); kal = (bas - bugun).days
        ne = f"Ramazan {tr_date(bas.isoformat())} günü başlıyor, {kal} gün kaldı." if kal > 0 else f"Ramazan Bayramı {tr_date(bay.isoformat())} günü başlıyor." if bugun < bay else "Bu liste Ramazan dışında da yardım kolisi ve erzak hesabı için kullanılabilir."
        qa = [("Ramazan kolisi 2027'de ne kadar?", f"{tr_date(LAST)} fiyatlarıyla, aşağıdaki {len(K)} üründen oluşan koliyi kendin kurarsan en az {fmt(top)} TL tutuyor. Alışverişin çoğunu tek markette yapmak istersen en uygunu {E(ML[0][1])}: rafında olan {ML[0][2]} ürün oradan, kalanı en ucuz yerinden alınınca {fmt(ML[0][0])} TL." if ML else f"{tr_date(LAST)} fiyatlarıyla en az {fmt(top)} TL."),
              ("Hazır koli mi, kendin yapmak mı?", "Hazır kolide önce gramajlara bak. Aynı sayıda ürün, daha küçük paketlerle daha ucuz görünebilir. Bu sayfadaki listeyi hazır kolinin içeriğiyle satır satır karşılaştır; ürün sayısı değil, toplam kilo ve litre önemlidir."),
              ("Koliye ne konmaz?", "Soğuk zincir isteyen süt ürünleri ve et koliye uygun değildir. Son kullanma tarihi yakın ürünlerden ve cam kavanozdan da kaçın; koli taşınırken kırılır.")]
        sat = "".join(f"<tr data-p='{en(r)[0]}'><td><label class='kt_'><input type='checkbox' checked> {E(ad)}</label></td><td><a {ub(en(r)[2], en(r)[3], en(r)[1])}>{E(en(r)[2])}</a></td><td>{E(en(r)[1])}</td><td>{fmt(en(r)[0])} TL</td></tr>" for ad, r in K)
        g = f"""<h1>Ramazan kolisi 2027: kendin kurarsan kaç lira?</h1><p class='lead'>{len(K)} temel ürünlük koli, bugünkü en düşük raf fiyatlarıyla <b>{fmt(top)} TL</b>. {ne}</p>
<div class='kutu'><div class='hf'><label>Kaç koli hazırlayacaksın?<input id='ka' type='number' min='1' max='5000' value='1' inputmode='numeric'></label></div><div class='snc' aria-live='polite'><div><b id='kt'>{fmt(top)} TL</b>toplam tutar</div><div><b id='kb'>{fmt(top)} TL</b>bir koli</div><div><b id='ks'>{len(K)}</b>ürün çeşidi</div></div></div>
<h2>Kolinin içi</h2><p>İstemediğin ürünün işaretini kaldır, tutar hemen değişir. Ürün adına basınca bütün marketlerdeki fiyatı açılır.</p><table id='kl'><tr><th>Ürün</th><th>En ucuz seçenek</th><th>Market</th><th>Fiyat</th></tr>{sat}</table>
<h2>Çoğunu tek marketten alırsan</h2><p>Market market gezmek istemeyenler için aynı liste. O zincirin rafında olanlar oradan, olmayanlar en ucuz bulunduğu yerden sayıldı.</p><table><tr><th>Market</th><th>Koli tutarı</th><th>Rafında olan ürün</th></tr>{"".join(f"<tr><td>{E(m)}</td><td>{fmt(t)} TL</td><td>{v} / {len(K)}</td></tr>" for t, m, v in ML)}</table>
<h2>Çok sayıda koli hazırlayanlara</h2><p>Dernek, apartman ya da iş yeri için onlarca koli hazırlanacaksa raf fiyatı üst sınırdır. Zincirler kampanyalı üründe kişi başı adet sınırı koyabilir, bu yüzden almadan önce şubeyle konuş. Un, şeker, pirinç ve yağda 5 kiloluk paketi bölmek ucuz görünür ama paketi açılmış gıda dağıtmak doğru değildir. Kapalı küçük paketle devam et.</p>
<p>Fiyatlar her gün yenilenir. Kampanyalar Ramazan'dan hemen önce sıklaşır; listedeki bir ürünün fiyatı gerçekten düştü mü, <a href='/fiyat-gecmisi/'>fiyat geçmişinden</a> bak.</p>{faq_html(qa)}
<script>(function(){{{JS0}var R=[].slice.call(document.querySelectorAll('#kl tr[data-p]')),h=function(){{var t=0,n=0;R.forEach(function(r){{if(r.querySelector('input').checked){{t+=+r.dataset.p;n++}}}});var a=Math.max(1,Math.min(5000,parseInt($('ka').value)||1));$('kb').textContent=tl(t);$('kt').textContent=tl(t*a);$('ks').textContent=n}};$('kl').onchange=h;$('ka').oninput=h}})()</script>"""
        urls.append(page("/ramazan-kolisi/", "Ramazan kolisi 2027 fiyatı: kendin kur, tutarını gör", f"{len(K)} ürünlük Ramazan kolisi bugün en az {fmt(top)} TL. Ürünleri seç, koli sayısını yaz, hangi marketten kaça geleceğini gör.", g, extra_ld=[faq_ld(qa)]))

    # ---------------- 1.000 TL ----------------
    B = kalemler([("Un", {"Un"}, ".", OZEL, 1.8, 2.2), ("Süt", {"Süt"}, ".", OZEL + "|kakao|çilek|muz|keçi", .9, 1.1), ("Yumurta", {"Yumurta"}, ".", OZEL + "|gezen|omega|köy", 14, 31), ("Makarna", {"Makarna"}, ".", OZEL, .45, .55), ("Pirinç", {"Pirinç"}, ".", OZEL, .9, 1.1), ("Kırmızı mercimek", {"Bakliyat"}, "kırmızı mercimek", OZEL, .9, 1.1),
        ("Kuru soğan", {"Taze sebze"}, "soğan", OZEL, .9, 1.1), ("Patates", {"Taze sebze"}, "patates", OZEL + "|tatlı", .9, 1.1), ("Yoğurt", {"Yoğurt"}, ".", OZEL + "|meyve|süzme|protein", .9, 2.1), ("Ayçiçek yağı", {"Ayçiçek yağı"}, ".", OZEL, .9, 1.1), ("Elma", {"Taze meyve"}, "elma", OZEL, .9, 1.1), ("Domates", {"Taze sebze"}, "domates", OZEL + "|kokteyl|cherry", .9, 1.1),
        ("Domates salçası", {"Domates salçası"}, ".", OZEL, .65, .9), ("Toz şeker", {"Şeker"}, "şeker", OZEL + "|küp|pudra", .9, 3.1), ("Beyaz peynir", {"Peynir"}, "beyaz peynir", OZEL + "|light", .45, 1.1), ("Zeytin", {"Zeytin"}, "siyah", OZEL, .45, 1.1), ("Bütün tavuk", {"Tavuk"}, "bütün", OZEL, .9, 1.8), ("Siyah çay", {"Çay ve kahve"}, "çay", OZEL + "|yeşil|bitki|poşet|soğuk", .45, 1.1), ("Tuvalet kağıdı", {"Tuvalet kağıdı"}, ".", OZEL, 7, 17), ("Dana kıyma", {"Kırmızı et"}, "dana.*kıyma", OZEL + "|soya", .35, .55)])
    if len(B) >= 14:
        def doldur(L, para):
            """Listeyi sırayla dolaş, paranın yettiğini al."""
            o = []; k = para
            for ad, f in L:
                if f[0] <= k + .001: o.append((ad, *f)); k -= f[0]
            return o, k
        ucuzL = [(ad, (en(r)[0], en(r)[1], en(r)[2], en(r)[3])) for ad, r in B]; al, kal_ = doldur(ucuzL, 1000)
        ort = lambda r: sorted(v[0] for v in r.values())[len(r) // 2]
        ML = marketler(B); toplam = sum(f[0] for _, f in ucuzL)
        satir = []
        for t, m, v in ML:
            o, _ = doldur([(ad, (r[m][0], m, r[m][1], r[m][2])) for ad, r in B if m in r], 1000); satir.append((len(o), m, v, 1000 - _))
        satir.sort(key=lambda x: (-x[0], x[3]))
        veri = [[ad, {m: [r[m][0], r[m][1], r[m][2]] for m in r}] for ad, r in B]
        qa = [("1.000 TL ile markette kaç ürün alınır?", f"{tr_date(LAST)} itibarıyla, temel ihtiyaçları önem sırasıyla ve en ucuz marketten alırsan 1.000 TL {len(al)} ürüne yetiyor: " + ", ".join(tl_lower(x[0]) for x in al) + "."),
              ("Aynı para her markette aynı şeyi mi alıyor?", f"Hayır. Tek markete bağlı kalınca 1.000 TL {E(satir[0][1])} rafında {satir[0][0]}, {E(satir[-1][1])} rafında {satir[-1][0]} temel ürüne yetiyor." if satir[0][0] > satir[-1][0] else f"Bugün ürün sayısı zincirler arasında aynı, {satir[0][0]}. Fark, para üstünde.")]
        g = f"""<h1>1.000 TL ile markette ne alınır?</h1><p class='lead'>Bugün en ucuz raflardan alırsan <b>{len(al)} temel ürün</b> ve {fmt(kal_)} TL para üstü. Kendi bütçeni yaz, sepet yeniden kurulsun.</p>
<div class='kutu'><div class='hf'><label>Bütçen (TL)<input id='bp' inputmode='numeric' autocomplete='off' value='1.000'></label><label>Nereden alacaksın?<select id='bm'><option value=''>En ucuz olan marketlerden</option>{"".join(f"<option>{E(m)}</option>" for _, m, _ in ML)}</select></label></div><div class='hzr' data-i='bp'><button type='button'>500</button><button type='button'>1.000</button><button type='button'>2.000</button><button type='button'>3.000</button></div>
<div class='snc' aria-live='polite'><div><b id='b1'>{len(al)} ürün</b>bütçene sığan</div><div><b id='b2'>{fmt(1000 - kal_)} TL</b>sepet tutarı</div><div><b id='b3'>{fmt(kal_)} TL</b>para üstü</div></div></div>
<h2>Sepete girenler</h2><table id='bl'><tr><th>Ürün</th><th>Seçilen</th><th>Market</th><th>Fiyat</th></tr>{"".join(f"<tr><td>{E(a)}</td><td><a {ub(n, i, m)}>{E(n)}</a></td><td>{E(m)}</td><td>{fmt(p)} TL</td></tr>" for a, p, m, n, i in al)}</table><p id='bk' class='kucuk'>{"Sığmayanlar: " + ", ".join(tl_lower(a) for a, _ in ucuzL if a not in {x[0] for x in al}) + "." if len(al) < len(B) else ""}</p>
<h2>Aynı 1.000 TL zincir zincir</h2><p>Bu kez bütün alışverişi tek marketten yaptık. Listeyi aynı sırayla dolaştık, paranın yettiğini aldık.</p><table><tr><th>Market</th><th>Alınan ürün</th><th>Harcanan</th><th>Rafında bulunan</th></tr>{"".join(f"<tr><td>{E(m)}</td><td>{n}</td><td>{fmt(h)} TL</td><td>{v} / {len(B)}</td></tr>" for n, m, v, h in satir)}</table>
<h2>Sırayı neye göre kurduk?</h2><p>Önce un, süt, yumurta, makarna, bakliyat gibi tok tutan ve ucuz ürünler geliyor; sonra sebze, yağ ve kahvaltılık; en sonda çay, temizlik ve kıyma. Sıradaki ürün kalan paraya sığmıyorsa atlayıp bir sonrakine bakıyoruz. Kıymanın listede en sonda olması önemsizliğinden değil, fiyatından: tek başına {tam(ort(dict(B)['Dana kıyma'])) + ' TL' if 'Dana kıyma' in dict(B) else 'en pahalı satır'}.</p>
<p>Listedeki {len(B)} ürünün hepsini en ucuz raflardan almak {fmt(toplam)} TL tutuyor. Bir aylık ihtiyaç için <a href='/mutfak-masrafi/'>aylık mutfak masrafı</a>, maaşının kaç saatlik karşılığı olduğu için <a href='/asgari-ucret/'>asgari ücret</a> sayfasına bak.</p>{faq_html(qa)}
<script>(function(){{{JS0}var V={J(veri)},c=function(){{var p=parseInt($('bp').value.replace(/[^0-9]/g,''))||0,m=$('bm').value,k=Math.min(p,1e6),A=[],Y=[],b=k;V.forEach(function(v){{var s=null,a;if(m)s=v[1][m]?[v[1][m][0],m,v[1][m][1],v[1][m][2]]:null;else for(a in v[1])if(!s||v[1][a][0]<s[0])s=[v[1][a][0],a,v[1][a][1],v[1][a][2]];if(!s)return;if(s[0]<=k+.001){{A.push([v[0]].concat(s));k-=s[0]}}else Y.push(v[0].toLocaleLowerCase('tr'))}});
$('b1').textContent=A.length+' ürün';$('b2').textContent=tl(b-k);$('b3').textContent=tl(k);$('bl').innerHTML='<tr><th>Ürün</th><th>Seçilen</th><th>Market</th><th>Fiyat</th></tr>'+A.map(function(x){{return '<tr><td>'+es(x[0])+'</td><td data-l="Seçilen"><a href="/fiyatlar/" data-u="'+es(x[3]+'|'+x[4])+'" data-m="'+es(x[2])+'">'+es(x[3])+'</a></td><td data-l="Market">'+es(x[2])+'</td><td data-l="Fiyat">'+tl(x[1])+'</td></tr>'}}).join('');$('bk').textContent=Y.length?'Sığmayanlar: '+Y.join(', ')+'.':A.length==V.length?'Listedeki her şey sığdı.':''}};$('bp').oninput=c;$('bm').onchange=c}})()</script>"""
        urls.append(page("/1000-tl-ile-ne-alinir/", f"1.000 TL ile markette ne alınır? {tr_date(LAST)}", f"1.000 TL bugün {len(al)} temel ürüne yetiyor. Kendi bütçeni yaz, markete göre hangi ürünlerin sığdığını ve para üstünü gör.", g, extra_ld=[faq_ld(qa)]))

    # ---------------- fiyat geçmişi ----------------
    GD = GEC["d"]; son = len(GD) - 1; ilk = tr_date(GD[0]); S = []
    for x in P:
        h = GEC["p"].get(f"{x['n']}|{x['i']}", {})
        for m in x["f"]:
            if h.get(m): S.append((x["n"], x["i"], m, h[m]))
    if son >= 5 and len(S) > 300:
        sabit = sum(len(s[3]) == 1 for s in S); gun = defaultdict(lambda: [0, 0, 0])
        for n, i, m, s in S:
            gun[m][0] += 1; gun[m][1] += len(s) > 1; gun[m][2] += len(s) - 1
        G = sorted(((v[1] / v[0] * 100, m, *v) for m, v in gun.items() if v[0] >= 50), reverse=True)
        ucret = [(z[-1] / z0 - 1, n, i, m, z0, z[-1], 0) for (n, i, m), (v, z) in NR.items() for z0 in [next((x for x in z if x), None)] if z[0] and abs(z[-1] / z0 - 1) >= .01 and abs(z[-1] / z0 - 1) < 1.5]
        ind = sum(v[-1] < z[-1] * .97 for v, z in NR.values())
        def tek(L):
            o, g_ = [], set()
            for x in L:
                if x[2] not in g_: g_.add(x[2]); o.append(x)
                if len(o) == 8: break
            return o
        art, dus = tek(sorted((x for x in ucret if x[0] > 0), reverse=True)), tek(sorted(x for x in ucret if x[0] < 0))
        oyn = sorted(((len(s) - 1, n, i, m, min(a[1] for a in s), max(a[1] for a in s)) for n, i, m, s in S), reverse=True)[:8]
        T = lambda L: "<table><tr><th>Ürün</th><th>Market</th><th>Dönem başı</th><th>Şimdi</th></tr>" + "".join(f"<tr><td><a {ub(n, i, m)}>{E(n)}</a></td><td>{E(m)}</td><td>{fmt(a)} TL</td><td>{fmt(b)} TL <span class='{'up' if c > 0 else 'down'}'>%{fmt(abs(c) * 100, 0)} {'arttı' if c > 0 else 'düştü'}</span></td></tr>" for c, n, i, m, a, b, _ in L) + "</table>"
        qa = [("Bir ürünün eski fiyatını nasıl görürüm?", "Yukarıdaki kutuya ürünün adını yaz ve listeden seç. Açılan pencerede her marketin bugünkü fiyatı, fiyatın değiştiği günler ve grafiği var."),
              ("Geçmiş ne zamana kadar gidiyor?", f"Kayıt {ilk} tarihinde başladı ve her gün uzuyor. Daha eski raf fiyatlarını yayımlamıyoruz, çünkü elimizde ölçülmüş veri yok."),
              ("İndirim gerçek mi, nasıl anlarım?", "Fiyatın indirimden önceki günlerine bak. Fiyat önce yükselip sonra eski yerine inmişse ortada indirim yoktur. Aynı ürünün öbür marketlerdeki fiyatı da aynı pencerede durur.")]
        g = f"""<h1>Market fiyat geçmişi: bu ürün daha önce kaçtı?</h1><p class='lead'>Ürünü yaz, {ilk} gününden bugüne fiyatının ne zaman, hangi markette değiştiğini gör.</p>{AR.format('Örneğin starking elma, kıyma, ayçiçek yağı')}
<h2>{ilk} gününden beri ne oldu?</h2><p>Bugün rafta olan <b>{tam(len(S))} market fiyatını</b> izliyoruz. Bunların <b>{tam(sabit)}</b> tanesi, yani %{fmt(sabit / len(S) * 100, 0)} kadarı ilk ölçümden beri hiç değişmedi. Fiyatların her gün oynadığı duygusu, az sayıda ürünün sık değişmesinden geliyor.</p>
<h2>Hangi market fiyatını daha sık değiştiriyor?</h2><p>İzlediğimiz ürünlerin yüzde kaçında en az bir kez fiyat değiştiğine baktık. Oranın yüksek olması pahalılık değil, sık kampanya demek: o markette alışveriş yapmadan önce geçmişe bakmak daha çok işe yarar.</p><table><tr><th>Market</th><th>Fiyatı değişen ürün</th><th>İzlenen ürün</th><th>Toplam değişim</th></tr>{"".join(f"<tr><td>{E(m)}</td><td>%{fmt(o, 0)}</td><td>{tam(a)}</td><td>{tam(c)}</td></tr>" for o, m, a, b, c in G)}</table>
<h2>Normal fiyatı en çok artanlar</h2><p>Burada kampanya fiyatlarını saymıyoruz. Bir fiyat ancak dönemin çoğunda geçerliyse normal fiyat olur. Şu an izlediğimiz fiyatlardan {tam(ind)} tanesi normalinin altında, yani indirimde. <a href='/metodoloji/#indirim'>Yöntem</a>.</p>{T(art)}<h2>Normal fiyatı en çok düşenler</h2>{T(dus)}
<h2>Fiyatı en çok oynayan ürünler</h2><p>Bu ürünlerde beklemek para kazandırabilir. En düşük ve en yüksek fiyat arasındaki farka bak.</p><table><tr><th>Ürün</th><th>Market</th><th>Değişim sayısı</th><th>En düşük, en yüksek</th></tr>{"".join(f"<tr><td><a {ub(n, i, m)}>{E(n)}</a></td><td>{E(m)}</td><td>{k}</td><td>{fmt(a)} TL, {fmt(b)} TL</td></tr>" for k, n, i, m, a, b in oyn)}</table>
<h2>Grafiği okurken</h2><p>Çizgi basamak gibidir, çünkü fiyat iki ölçüm arasında kayarak değil, bir günde değişir. İki basamak arasındaki düz bölüm, fiyatın o günlerde sabit kaldığını gösterir. Ölçümler İstanbul Kadıköy çevresindeki şubelerden, her gün bir kez alınır; gün içindeki değişim görünmez.</p>{faq_html(qa)}"""
        urls.append(page("/fiyat-gecmisi/", "Market fiyat geçmişi: ürün daha önce kaç liraydı?", f"Ürünü yaz, marketlerdeki eski fiyatını ve değiştiği günleri gör. {tam(len(S))} raf fiyatı {ilk} gününden beri her gün izleniyor.", g, extra_ld=[faq_ld(qa)]))

    # ---------------- birim fiyat ----------------
    sil = lambda n: re.sub(r"\s*\d+(?:[.,]\d+)?\s*(kg|gr|g|lt|l|ml|adet)$", "", tl_lower(n)).strip(); gr = defaultdict(list)
    for x in P:
        if re.search(r"\d\s*x\s*\d|&|\+", x["n"]): continue
        for m, p, u, b in x["f"].values():
            if u and b in ("kg", "l"): gr[(sil(x["n"]), x["i"], m)].append((p / u, p, u, x["n"], b))
    ters, duz = [], 0
    for (a, i, m), v in gr.items():
        v.sort()
        for k, b in zip(v, v[1:]):
            if b[0] < k[0] * 1.2: continue
            duz += 1
            if b[2] > k[2] * 1.03 and b[2] < k[2] * 2: ters.append((b[2] / k[2] - 1, k, b, i, m))
    ters.sort(key=lambda t: -t[0])
    if duz >= 20:
        bir = {"kg": "kg", "l": "litre"}
        qa = [("Birim fiyat nasıl hesaplanır?", "Fiyatı, paketin kilogram ya da litre cinsinden miktarına böl. 400 gramı 90 TL olan peynirin kilosu 90 / 0,4 = 225 TL eder."),
              ("Büyük paket her zaman daha mı ucuz?", f"Hayır. Bugün aynı ürünün iki boyunu yan yana koyabildiğimiz {duz} örneğin {len(ters)} tanesinde büyük paketin birim fiyatı daha yüksek."),
              ("Çayda ve deterjanda neye bakmalı?", "Çayda kilo fiyatına, bulaşık tabletinde tablet başına fiyata, çamaşır deterjanında yıkama sayısına bak. Aynı litredeki iki deterjanın yıkama sayısı farklı olabilir.")]
        kutu = lambda k, ad, p, q: f"<fieldset class='bf'><legend>{ad}</legend><label>Fiyat (TL)<input id='p{k}' inputmode='decimal' value='{p}'></label><label>Miktar<input id='q{k}' inputmode='decimal' value='{q}'></label><label>Birim<select id='u{k}'><option value='1000'>gram / ml</option><option value='1'>kg / litre</option><option value='a'>adet</option></select></label></fieldset>"
        g = f"""<h1>Birim fiyat hesaplama: hangi paket daha ucuz?</h1><p class='lead'>İki paketin fiyatını ve miktarını yaz. Kilo, litre ya da adet başına hangisinin ucuz olduğunu söyleyelim.</p>
<div class='kutu'><div class='bfs'>{kutu(1, "Birinci paket", "90", "400")}{kutu(2, "İkinci paket", "165", "700")}</div><div class='snc' aria-live='polite'><div><b id='r0'>Birinci paket ucuz</b><span id='r3'></span></div><div><b id='r1'></b>birinci paketin birim fiyatı</div><div><b id='r2'></b>ikinci paketin birim fiyatı</div></div></div>
<h2>Bugün büyük paketi daha pahalı olan ürünler</h2><p>{tr_date(LAST)} fiyatlarında, aynı markette aynı ürünün iki boyunu karşılaştırdık. {duz} örneğin {len(ters)} tanesinde büyük paket kiloda ya da litrede daha pahalı.</p>""" + (f"""<table><tr><th>Ürün</th><th>Market</th><th>Küçük paket</th><th>Büyük paket</th></tr>{"".join(f"<tr><td><a {ub(b[3], i, m)}>{E(b[3])}</a></td><td>{E(m)}</td><td>{fmt(k[1])} TL ({fmt(k[2])} TL/{bir[k[4]]})</td><td>{fmt(b[1])} TL ({fmt(b[2])} TL/{bir[b[4]]})</td></tr>" for _, k, b, i, m in ters[:12])}</table>""" if ters else "") + f"""
<h2>Rafta üç saniyede kontrol</h2><p>Raf etiketinde büyük yazan satış fiyatıdır; kilo, litre ya da adet fiyatı etikette daha küçük yazar. İki etiketi karşılaştırırken önce birimlerin aynı olduğuna bak: biri 100 gram, öteki kilo üzerinden yazılmış olabilir.</p>
<h2>Küçülen paketi yakala</h2><p>Fiyatı aynı kalan ama gramajı azalan ürün aslında zamlanmıştır. 500 gramı 80 TL olan bir ürün 450 grama inip 80 TL'de kalırsa kilosu 160 TL'den 177,78 TL'ye çıkar; zam %11,1 olur. Eski paketin gramajını hatırlıyorsan yukarıdaki hesaplayıcıya eskiyi birinci, yeniyi ikinci paket olarak yaz.</p>{faq_html(qa)}
<script>(function(){{{JS0}var s=function(i){{var v=$(i).value.trim();if(v.indexOf(',')>=0)v=v.replace(/\\./g,'').replace(',','.');else if(/^\\d{{1,3}}(\\.\\d{{3}})+$/.test(v))v=v.replace(/\\./g,'');return parseFloat(v)}},h=function(){{var b=[1,2].map(function(k){{var u=$('u'+k).value,q=s('q'+k),p=s('p'+k);return p>0&&q>0?p/q*(u=='1000'?1000:1):0}}),a=$('u1').value=='a',c=$('u2').value=='a',e=a?' / adet':'';$('r1').textContent=b[0]?tl(b[0])+(a?' / adet':''):'-';$('r2').textContent=b[1]?tl(b[1])+(c?' / adet':''):'-';if(!b[0]||!b[1]){{$('r0').textContent='Dört alanı da doldur';$('r3').textContent='';return}}if(a!=c){{$('r0').textContent='Birimler farklı';$('r3').textContent='İkisini de kilo, litre ya da adet olarak yaz.';return}}var f=Math.abs(b[0]-b[1])/Math.max(b[0],b[1])*100;$('r0').textContent=f<.05?'İkisi aynı':(b[0]<b[1]?'Birinci':'İkinci')+' paket ucuz';$('r3').textContent=f<.05?'':'birim fiyatı %'+f.toLocaleString('tr-TR',{{maximumFractionDigits:1}})+' daha düşük'}};['p1','q1','u1','p2','q2','u2'].forEach(function(i){{$(i).oninput=h;$(i).onchange=h}});h()}})()</script>"""
        urls.append(page("/birim-fiyat-hesaplama/", "Birim fiyat hesaplama: kilo ve litre fiyatı bul", f"İki paketin fiyatını ve gramajını yaz, hangisinin ucuz olduğunu gör. Bugün büyük paketi daha pahalı olan {len(ters)} örnek de listede.", g, extra_ld=[faq_ld(qa)]))
    return urls
