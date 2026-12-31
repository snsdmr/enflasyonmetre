"""Ayrı fiyat alanları: kozmetik, beyaz eşya, mobilya, sıfır araba, yerli markalar. Her sayfanın kendi hesabı ve kendi sorusu var."""
import datetime, glob, html, json, re, urllib.parse
from collections import defaultdict
import fiyat_gecmisi, zincir
E = html.escape

# ---------- kozmetik mağazaları: karşılaştırmaya girer, endekse ve market sıralamasına girmez ----------
def magazalar(LAST, U, EKU):
    """veri/kozmetik-*.json fiyatlarını aynı ürünün satırına ekler; eşi olmayanı geniş listeye yeni ürün olarak yazar. Mağaza adlarını döndürür."""
    g = datetime.date.fromisoformat; D = defaultdict(list); O = []
    for u in [*U, *EKU]:
        c = zincir.coz(u[0])
        if c and len(c[1]) >= 2: D[c].append(u)
    for y in sorted(glob.glob("veri/kozmetik-*.json") + glob.glob("veri/marka-*.json")):
        z = json.load(open(y, encoding="utf-8"))
        if abs((g(z["d"]) - g(LAST)).days) > 1: print("eski, atlandı:", y, z["d"]); continue
        A = defaultdict(list); n = 0; mrk = "marka-" in y
        for x in z["u"].values(): A[x[0].strip(" .") if not mrk or z["ad"] in x[0] else z["ad"] + " " + x[0].strip(" .")].append(x)
        for ad, xs in A.items():
            f = min(x[1] for x in xs); c = zincir.coz(ad); e = D.get(c) or []
            if len(e) == 1:
                u = e[0]; p = sorted(v[1] for v in u[3])
                if not .4 < f / p[len(p) // 2] < 2.5 or any(v[0] == z["ad"] for v in u[3]): continue
                b = next((v for v in u[3] if v[2]), None); u[3].append([z["ad"], f, round(f * b[2] / b[1], 2) if b else 0, b[3] if b else ""]); u[3].sort(key=lambda v: v[1]); n += 1
            elif not e:
                u = [ad, "Şarküteri", "et", [[z["ad"], f, 0, ""]], z["ad"]] if mrk else [ad, "Kozmetik", "makyaj", [[z["ad"], f, 0, ""]], ""]; EKU.append(u)
                if c and len(c[1]) >= 2: D[c].append(u)
        O.append(z["ad"]); print(z["ad"], len(z["u"]), "üründen", n, "eşleşti")
    for y in sorted(glob.glob("veri/beyaz-*.json") + glob.glob("veri/mobilya-*.json")):   # her model tek mağazada: eşleştirme yok
        z = json.load(open(y, encoding="utf-8")); alan = "beyaz" if "/beyaz-" in y else "mobilya"
        if abs((g(z["d"]) - g(LAST)).days) > 3: print("eski, atlandı:", y, z["d"]); continue
        T = defaultdict(dict)
        for ad, f, tur, *_ in z["u"].values():
            tur = gercek_tur(ad, tur)
            if tur: T[tur][ad] = min(f, T[tur].get(ad, f))
        for tur, L in T.items():
            for ad, f in L.items():
                u = [ad, tur, "beyaz" if alan == "beyaz" else "koltuk", [[z["ad"], f, 0, ""]], z["ad"]]; EKU.append(u); DAYANIKLI[alan].append(u)
        O.append(z["ad"]); print(z["ad"], len(z["u"]), "model")
    return O
PARCA = r"kolça[ğk]|\bped[i]?\b|evcil|oturma yeri|aya[ğk]ı|ek ünite|tablası|latası|perdesi|rafı\b|şiltesi|aynası|standı|kılıf|minder"
def gercek_tur(ad, tur):
    """Yedek parça ve aksesuar None; takım, çocuk ve bahçe ürünleri kendi türüne: 'en ucuz kanepe' bir kolçak çıkmasın"""
    a = ad.replace("I", "ı").replace("İ", "i").lower()
    if re.search(PARCA, a): return None
    if tur in ("Masa", "Sandalye", "Çalışma masası") and re.search(r"seti\b|takımı|\bve\b.*(sandalye|tabure)", a): return "Masa takımı"
    if tur in MOBILYA and re.search(r"bebek|çocuk|mama sandalye", a): return "Çocuk mobilyası"
    if tur in MOBILYA and "bahçe" in a: return "Bahçe mobilyası"
    if "oyuncu kolt" in a: return "Oyuncu koltuğu"
    return tur
MOBILYA = {"Kanepe", "Yatak", "Sehpa", "Masa", "Koltuk", "Çalışma masası", "Sandalye", "TV ünitesi", "Şifonyer", "Komodin", "Karyola", "Kitaplık", "Yataklı kanepe", "Gardırop"}
DAYANIKLI = {"beyaz": [], "mobilya": []}

def degisenler(L):
    """Kayıt başladığından beri fiyatı değişen modeller: (oran, ürün, ilk fiyat, son fiyat, ilk gün), en çok düşenden başlar."""
    H = fiyat_gecmisi.yukle(); O = []
    for u in L:
        k = H["p"].get(f"{u[0]}|{u[1]}", {}).get(u[3][0][0])
        if k and len(k) > 1 and k[0][1] and k[-1][1] != k[0][1]: O.append((k[-1][1] / k[0][1] - 1, u, k[0][1], k[-1][1], H["d"][k[0][0]]))
    return sorted(O, key=lambda x: x[0])

def uret(page, tr_date, LAST, fmt, tl_lower, D, U, EKU, NZ, ITEM_GROUP, ub, faq_ld, faq_html, FG, MAG, slug, ASGARI):
    urls = []; tam = lambda x: f"{x:,.0f}".replace(",", "."); q = lambda x: "/fiyatlar/?q=" + urllib.parse.quote(tl_lower(x))
    var = {i for i in ITEM_GROUP}
    def bag(u, m=""): return ub(u[0], u[1], m) if u[1] in var else f'href="{q(u[0])}" data-u="{E(u[0] + "|" + u[1])}"'
    ARA = lambda p: f'<form class="ara acik_" action="/fiyatlar/" role="search" autocomplete="off"><input name="q" type="search" aria-label="Ürün ara" placeholder="{p}" required><button class="btn">Fiyat ara</button></form>'

    # ---------- kozmetik ----------
    KG = ("Cilt bakımı", r"krem|losyon|serum|tonik|nemlendir|maske|micellar|temizleme suyu|peeling"), ("Şampuan ve saç", r"şampuan|saç|jöle"), ("Makyaj", r"ruj|oje|maskara|rimel|fondöten|allık|eyeliner|kapatıcı|pudra|makyaj|far\b"), ("Duş ve sabun", r"duş|sabun|banyo"), ("Ağız bakımı", r"diş|gargara"), ("Deodorant ve parfüm", r"deodorant|parfüm|roll|kolonya|edt|edp|deo\b"), ("Tıraş", r"tıraş|traş|jilet"), ("Ped ve hijyen", r"\bped\b|pamuk|mendil|kulak")
    K = [u for u in U if ITEM_GROUP.get(u[1]) == "12"] + [u for u in EKU if u[1] == "Kozmetik"]
    def grup(u):
        a = tl_lower(u[0] + " " + u[1])
        for g_, r_ in (KG[4], KG[1], KG[6], KG[5], KG[2], KG[3], KG[0], KG[7]):
            if re.search(r_, a): return g_
        return "Diğer"
    if len(K) > 100:
        C = [u for u in K if len(u[3]) > 1]; say = defaultdict(int); en = defaultdict(int); G = defaultdict(list)
        for u in K:
            G[grup(u)].append(u)
            for f in u[3]: say[f[0]] += 1
        for u in C:
            if u[3][-1][1] - u[3][0][1] > .01:
                for f in u[3]:
                    if f[1] - u[3][0][1] < .01: en[f[0]] += 1
        fark = sorted((u for u in C if u[3][-1][1] < 4 * u[3][0][1]), key=lambda u: u[3][0][1] / u[3][-1][1])[:15]
        ind = sorted(((f[1] / z - 1, u, f, z) for u in K for f in u[3] for z in [NZ.get(f"{u[0]}|{u[1]}", {}).get(f[0])] if z and f[1] < z), key=lambda x: x[0])[:10]
        yok = [m for m in ("Gratis", "Watsons", "Rossmann", "Eve", "T-Shop") if m not in MAG]
        qa = [("Kozmetik en ucuz nerede?", f"Tek bir yer yok. Birden çok yerde satılan {len(C)} üründe en düşük fiyat en çok {E(max(en, key=en.get))} rafında çıktı ({max(en.values())} ürün). Aynı ürünün yerden yere farkı büyük olduğu için ürüne göre bakmak daha çok kazandırıyor." if en else "Ürüne göre değişiyor, aşağıdaki listeye bak."),
              ("Hangi mağazaların fiyatları var?", ", ".join(f"{E(m)} ({tam(n)} ürün)" for m, n in sorted(say.items(), key=lambda x: -x[1])) + "."),
              ("Sepette indirim ve kart fiyatı dahil mi?", "Hayır. Herkesin gördüğü etiket fiyatını yazıyoruz. Kart indirimi, sepette ek indirim ve ikinci ürün kampanyası bu fiyatın altına inebilir.")]
        g = f"""<h1>Kozmetik ve kişisel bakım fiyatları</h1><p class='lead'>{tr_date(LAST)} itibarıyla {tam(len(K))} ürün. Şampuan, krem, makyaj ve ağız bakımında aynı ürünün nerede kaça satıldığını gör.</p>{ARA("Örneğin nivea krem, maskara, şampuan")}
<h2>Aynı üründe en büyük farklar</h2><p>Marka da gramaj da aynı, değişen yalnızca satıldığı yer. Satıra basınca bütün fiyatlar ve fiyat geçmişi açılır.</p><table><tr><th>Ürün</th><th>En ucuz</th><th>En pahalı</th><th>Fark</th></tr>{"".join(f"<tr><td><a {bag(u)}>{E(u[0])}</a></td><td>{fmt(u[3][0][1])} TL ({E(u[3][0][0])})</td><td>{fmt(u[3][-1][1])} TL ({E(u[3][-1][0])})</td><td>{fmt(u[3][-1][1] - u[3][0][1])} TL</td></tr>" for u in fark)}</table>"""
        if len(ind) > 2: g += f"<h2>Şu an normal fiyatının altında olanlar</h2><p>Kozmetikte etiket sürekli indirimli görünür. Burada etikete değil, ürünün son haftadaki <a href='/metodoloji/#indirim'>normal fiyatına</a> bakıyoruz.</p><table><tr><th>Ürün</th><th>Satıldığı yer</th><th>Normal fiyatı</th><th>Şimdi</th></tr>" + "".join(f"<tr><td><a {bag(u, f[0])}>{E(u[0])}</a></td><td>{E(f[0])}</td><td>{fmt(z)} TL</td><td>{fmt(f[1])} TL <span class='down'>%{fmt(-c * 100, 0)} düştü</span></td></tr>" for c, u, f, z in ind) + "</table>"
        g += "<h2>Türüne göre bak</h2><p>Her türden, en çok yerde satılan ürünler.</p>"
        for g_, _ in KG:
            L = sorted(G[g_], key=lambda u: (-len(u[3]), u[3][0][1]))[:8]
            if len(L) > 3: g += f"<details class='dgr kz'><summary>{g_} ({tam(len(G[g_]))} ürün)</summary><div class='kart'>" + "".join(f"<a class='kr' {bag(u)}><span class='im'></span><span class='pn'><b>{E(u[0])}</b><small>{f'{len(u[3])} yerde, en ucuz ' if len(u[3]) > 1 else ''}{E(u[3][0][0])}</small></span><span class='pf_'><b>{fmt(u[3][0][1])} TL</b></span></a>" for u in L).replace("<span class='im'></span>", "") + "</div></details>"
        g += "<h2>Kozmetik alırken neye bakmalı?</h2><p>Şampuan ve duş jelinde şişe boyları birbirine çok yakındır: 350, 400 ve 500 ml yan yana durur. Karşılaştırmayı şişeye değil <a href='/birim-fiyat-hesaplama/'>litre fiyatına</a> göre yap. Ruj ve ojede her renk ayrı ürün sayılır, indirim çoğu zaman yalnızca birkaç renktedir. Güneş kremini yaz başında değil mevsim sonunda almak ucuzdur, ama son kullanma tarihine bak.</p>" + (f"<p class='kucuk'>{', '.join(yok[:-1]) + (" ve " if len(yok) > 1 else "") + yok[-1]} fiyatları henüz bu listede yok.</p>" if yok else "") + faq_html(qa)
        urls.append(page("/kozmetik/", "Kozmetik fiyatları: aynı ürün nerede daha ucuz?", f"{tam(len(K))} kozmetik ve kişisel bakım ürününün güncel fiyatı. Krem, şampuan, makyaj ve deodorantta en ucuz yeri ve gerçek indirimi gör.", g, extra_ld=[faq_ld(qa)]))

    # ---------- beyaz eşya ----------
    orta = lambda v: sorted(v)[len(v) // 2]
    def turler(L):
        T = defaultdict(list)
        for u in L: T[u[1]].append(u)
        return {t: sorted(v, key=lambda u: u[3][0][1]) for t, v in T.items() if len(v) >= 3}
    satir = lambda u: f"<a class='kr' {bag(u)}><span class='pn'><b>{E(u[0])}</b><small>{E(u[3][0][0])}</small></span><span class='pf_'><b>{fmt(u[3][0][1])} TL</b></span></a>"
    def oynayan(L, bas, met):
        O = degisenler(L)
        if len(O) < 3: return ""
        O = O if len(O) <= 14 else O[:7] + O[-7:]
        return f"<h2>{bas}</h2><p>{met}</p><table><tr><th>Model</th><th>Önceki</th><th>Şimdi</th><th>Değişim</th></tr>" + "".join(f"<tr><td><a {bag(u)}>{E(u[0])}</a><br><small>{tr_date(t)} gününden beri</small></td><td>{fmt(a)} TL</td><td>{fmt(b)} TL</td><td><span class='{'down' if o < 0 else 'up'}'>%{fmt(abs(o) * 100, 0)} {'düştü' if o < 0 else 'arttı'}</span></td></tr>" for o, u, a, b, t in O) + "</table>"
    T = turler(DAYANIKLI["beyaz"])
    if len(T) >= 5:
        L = DAYANIKLI["beyaz"]; ML = sorted({u[3][0][0] for u in L}); SET = [t for t in ("Buzdolabı", "Çamaşır makinesi", "Bulaşık makinesi", "Fırın", "Ocak", "Davlumbaz", "Kurutma makinesi", "Televizyon", "Elektrikli süpürge", "Klima", "Derin dondurucu") if t in T]; ILK = SET[:4]
        uc = {t: T[t][0][3][0][1] for t in SET}; od = {t: orta([u[3][0][1] for u in T[t]]) for t in SET}; bz = T.get("Buzdolabı"); cm = T.get("Çamaşır makinesi")
        qa = [*([("En ucuz buzdolabı kaç TL?", f"{tr_date(LAST)} itibarıyla izlediğimiz {len(bz)} model içinde en ucuzu {E(bz[0][0])}, {fmt(bz[0][3][0][1])} TL ({E(bz[0][3][0][0])}).")] if bz else []), *([("En ucuz çamaşır makinesi kaç TL?", f"{E(cm[0][0])}, {fmt(cm[0][3][0][1])} TL ({E(cm[0][3][0][0])}). {len(cm)} modelin ortasındaki fiyat {fmt(orta([u[3][0][1] for u in cm]))} TL.")] if cm else []),
              ("Bu fiyatlar bayide de geçerli mi?", f"Buradaki fiyatlar {' ve '.join(map(E, ML))} internet mağazasındaki etiket fiyatlarıdır. Bayi, takas indirimi ya da toplu alımda başka fiyat verebilir. Gitmeden önce bu fiyatı göster.")]
        g = f"""<h1>Beyaz eşya fiyatları</h1><p class='lead'>{tr_date(LAST)} itibarıyla {' ve '.join(map(E, ML))} mağazasından {tam(len(L))} model. Her türün en ucuzunu ve ortadaki fiyatını gör, evine göre toplamı hesapla.</p>{ARA("Örneğin no frost buzdolabı, 9 kg çamaşır makinesi")}
<h2>Hangi eşya kaç lira?</h2><p>Ortadaki fiyat, modellerin yarısının altında, yarısının üstünde kalan fiyattır. En ucuz model küçük ya da az özellikli olabilir; bütçeni ortadaki fiyata göre yapmak daha güvenlidir.</p><table><tr><th>Eşya</th><th>En ucuz</th><th>Ortadaki fiyat</th><th>Model</th></tr>{"".join(f"<tr><td><a href='#{slug(t)}'>{E(t)}</a></td><td>{fmt(v[0][3][0][1])} TL</td><td>{fmt(orta([u[3][0][1] for u in v]))} TL</td><td>{len(v)}</td></tr>" for t, v in sorted(T.items(), key=lambda x: (SET.index(x[0]) if x[0] in SET else 99)))}</table>
<h2>Yeni ev kuruyorsan toplam ne tutar?</h2><p>Alacaklarını işaretle.</p><div class='kutu'><div class='sec_' id='bs'>{"".join(f"<label><input type='checkbox' data-a='{uc[t]}' data-b='{od[t]}'{' checked' if t in ILK else ''}> {E(t)}</label>" for t in SET)}</div><div class='snc' aria-live='polite'><div><b id='b1'>{fmt(sum(uc[t] for t in ILK))} TL</b>en ucuz modellerle</div><div><b id='b2'>{fmt(sum(od[t] for t in ILK))} TL</b>ortadaki fiyatlarla</div></div></div>
{oynayan(L, "Etiketi değişen modeller", "Kaydımız başladığından beri fiyatı oynayanlar. Büyük indirim yazısına değil, modelin kendi eski fiyatına bak.")}
<h2>Türüne göre en ucuz modeller</h2>{"".join(f"<details class='dgr kz' id='{slug(t)}'{' open' if t == SET[0] else ''}><summary>{E(t)} ({len(v)} model)</summary><div class='kart'>{''.join(map(satir, v[:8]))}</div></details>" for t, v in sorted(T.items(), key=lambda x: (SET.index(x[0]) if x[0] in SET else 99)))}
<h2>Etiket fiyatı tek masraf değil</h2><p>Buzdolabı günün 24 saati çalışır. Enerji etiketinde yılda kaç kilovatsaat harcadığı yazar. İki model arasındaki farkı faturandaki birim fiyatla çarp, sonra kullanmayı düşündüğün yıl sayısıyla çarp. Çıkan tutar iki modelin fiyat farkından büyükse pahalı olan aslında daha ucuzdur. Çamaşır ve bulaşık makinesinde etiketteki tüketim 100 yıkama içindir, kendi yıkama sayına göre oranla.</p><p>Teslimat, montaj ve eski eşyanın alınması fiyata dahil mi diye sor. Ankastre ürünlerde dolap ölçüsünü, klimada boru ve montaj ücretini de hesaba kat.</p>{faq_html(qa)}
<script>(function(){{var k=document.querySelectorAll('#bs input'),y=function(x){{return x.toLocaleString('tr-TR',{{minimumFractionDigits:2,maximumFractionDigits:2}})+' TL'}},h=function(){{var a=0,b=0;k.forEach(function(i){{if(i.checked){{a+=+i.dataset.a;b+=+i.dataset.b}}}});document.getElementById('b1').textContent=y(a);document.getElementById('b2').textContent=y(b)}};k.forEach(function(i){{i.onchange=h}});h();var ac=function(){{var d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName=='DETAILS')d.open=true}};addEventListener('hashchange',ac);ac()}})()</script>"""
        urls.append(page("/beyaz-esya-fiyatlari/", f"Beyaz eşya fiyatları {LAST[:4]}: buzdolabı, çamaşır makinesi", f"{tam(len(L))} {' ve '.join(ML)} modelinin güncel fiyatı. En ucuz buzdolabı, çamaşır ve bulaşık makinesi; yeni ev için toplam tutar hesabı.", g, extra_ld=[faq_ld(qa)]))

    # ---------- mobilya ----------
    T = turler(DAYANIKLI["mobilya"])
    ODA = [(a, [t for t in ts if t in T]) for a, ts in (("Oturma odası", ("Kanepe", "Koltuk", "Sehpa", "TV ünitesi", "Kitaplık")), ("Yatak odası", ("Karyola", "Yatak", "Gardırop", "Komodin", "Şifonyer")), ("Yemek köşesi", ("Masa", "Sandalye")), ("Çalışma köşesi", ("Çalışma masası", "Kitaplık")))]; ODA = [(a, ts) for a, ts in ODA if ts]
    if len(T) >= 5 and len(ODA) > 1:
        L = DAYANIKLI["mobilya"]; ML = sorted({u[3][0][0] for u in L}); AD = {"Sandalye": 4}; p0 = lambda t: T[t][0][3][0][1]; p1 = lambda t: orta([u[3][0][1] for u in T[t]])
        top_ = [(a, ts, sum(p0(t) * (AD.get(t, 1)) for t in ts), sum(p1(t) * (AD.get(t, 1)) for t in ts)) for a, ts in ODA]
        qa = [*([(f"{a.replace(' odası', ' odasını').replace(' köşesi', ' köşesini')} döşemek kaça mal olur?", f"Bir {', bir '.join(tl_lower(t).replace('tv ', 'TV ') for t in ts)} alırsan en ucuz modellerle {fmt(x)} TL, ortadaki fiyatlarla {fmt(z)} TL.") for a, ts, x, z in top_[:2]]),
              ("Neden başka mobilya markaları yok?", f"Şu an yalnızca {', '.join(map(E, ML))} fiyatlarını okuyoruz. Bu yüzden bu sayfa markaları kıyaslamaz, bir odanın bugün kaça döşendiğini ve fiyatların nasıl değiştiğini gösterir.")]
        g = f"""<h1>Mobilya fiyatları: bir oda kaça döşenir?</h1><p class='lead'>{', '.join(map(E, ML))} mağazasındaki {tam(len(L))} mobilyanın {tr_date(LAST)} fiyatıyla, odana göre hesap.</p>
<div class='oda_'>{"".join(f"<section><h2>{a}</h2><table><tr><th>Eşya</th><th>En ucuz</th><th>Ortadaki fiyat</th></tr>" + "".join(f"<tr><td><a {bag(T[t][0])}>{(str(AD[t]) + ' ' + tl_lower(t)) if t in AD else E(t)}</a></td><td>{fmt(p0(t) * AD.get(t, 1))} TL</td><td>{fmt(p1(t) * AD.get(t, 1))} TL</td></tr>" for t in ts) + f"<tr><td><b>Toplam</b></td><td><b>{fmt(x)} TL</b></td><td><b>{fmt(z)} TL</b></td></tr></table></section>" for a, ts, x, z in top_)}</div>
<h2>Bütçene ne sığar?</h2><p>Tutarı yaz, bu parayla alınabilecek en pahalı modeli her eşya için gösterelim.</p><div class='kutu'><div class='hf'><label>Bütçen (TL)<input id='mb' inputmode='numeric' value='15.000'></label></div><div id='ms' aria-live='polite' style='margin-top:16px'></div></div>
{oynayan(L, "Fiyatı değişen mobilyalar", "Mobilyada etiket uzun süre aynı kalır, sonra birden değişir. Kaydımızdan bu yana değişenler bunlar.")}
<h2>En ucuz parçalar</h2>{"".join(f"<details class='dgr kz'><summary>{E(t)} ({len(v)} model)</summary><div class='kart'>{''.join(map(satir, v[:6]))}</div></details>" for t, v in sorted(T.items(), key=lambda x: -len(x[1])))}
<h2>Mobilya alırken gizli kalemler</h2><p>Karyola fiyatına çoğu zaman yatak ve lata dahil değildir. Gardıropta gövde, kapak ve iç düzen ayrı satılabilir, fiyatın hangisini kapsadığına bak. Evine taşıma ve kurulum ayrıca ücretlidir. Küçük parçaları kendin taşıyıp kurmak toplamı düşürür.</p>{faq_html(qa)}
<script>(function(){{var V={json.dumps({t: [[u[0], u[3][0][1]] for u in v] for t, v in T.items()}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")},i=document.getElementById('mb'),s=document.getElementById('ms'),h=function(){{var b=parseFloat(i.value.replace(/\\./g,'').replace(',','.'))||0,t=document.createElement('table');for(var k in V){{var e=V[k].filter(function(x){{return x[1]<=b}}).pop();if(!e)continue;var r=t.insertRow();r.insertCell().textContent=k;r.insertCell().textContent=e[0];r.insertCell().textContent=e[1].toLocaleString('tr-TR',{{minimumFractionDigits:2}})+' TL'}}s.textContent='';if(t.rows.length)s.appendChild(t);else s.textContent='Bu bütçeye uyan model yok, tutarı artır.'}};i.oninput=h;h()}})()</script>"""
        urls.append(page("/mobilya-fiyatlari/", f"Mobilya fiyatları {LAST[:4]}: bir oda kaça döşenir?", f"{tam(len(L))} mobilyanın güncel fiyatı: kanepe, karyola, gardırop, masa. Oturma ve yatak odası için toplam tutar ve bütçene uyan modeller.", g, extra_ld=[faq_ld(qa)]))

    # ---------- sıfır araba ----------
    MD = ("Corolla", "Egea", "Clio", "Megane", "Sandero", "Logan", "Picanto", "Corsa", "i20", "Togg"); TAMAD = {"Corolla": "Toyota Corolla", "Egea": "Fiat Egea Sedan", "Clio": "Renault Clio", "Megane": "Renault Megane Sedan", "Sandero": "Dacia Sandero", "Logan": "Dacia Logan", "Picanto": "Kia Picanto", "Corsa": "Opel Corsa", "i20": "Hyundai i20", "Togg": "Togg T10X"}
    A = {}
    for p in D["products"]:
        if ITEM_GROUP.get(p["i"]) != "07" or not p.get("p") or p["p"] < 500000: continue
        m = next((m for m in MD if m.lower() in (p["n"] + " " + p["i"]).lower()), None)
        if not m: continue
        ls = re.search(r"[Ll]iste fiyatı:?\s*([\d.]{7,})", p.get("note") or ""); ls = int(ls[1].replace(".", "")) if ls else 0
        e = A.get(m)
        # aynı sürüm iki kaynaktan birkaç yüz lira farklı gelebilir: öyleyse yüksek olan, değilse ucuz sürüm
        if e and not (p["p"] > e[0] if abs(p["p"] / e[0] - 1) < .001 else p["p"] < e[0]): e[3] = e[3] or (ls if abs(p["p"] / e[0] - 1) < .001 else 0); continue
        A[m] = [p["p"], re.sub(r"^(Yeni )?(" + "|".join(MD) + r"|Dacia|Fiat|Kia|Opel|Hyundai|Renault|Togg|Toyota)\s*", "", re.sub(r"\s*\((kampanyalı.*?|en ucuz versiyon)\)", "", p["n"])).strip(), p.get("fd") or "", ls or (e[3] if e and abs(p["p"] / e[0] - 1) < .001 else 0)]
    B = (FG.get("p") or {}).get("İstanbul Avrupa", {}).get("b"); ben = B[-1][1] if B else 0
    if len(A) >= 6 and ben:
        L = sorted((v[0], TAMAD[m], *v[1:]) for m, v in A.items()); y = max(ASGARI); net = ASGARI[y][0]; kmp = [x for x in L if x[4] and x[4] > x[0] * 1.02]
        def surum(a, ad):
            for w in ad.split(): a = re.sub(rf"^{re.escape(w)}\s*", "", a)
            return a or "Başlangıç sürümü"
        yk = 15000 / 12 / 100 * 6 * ben
        qa = [("En ucuz sıfır araba hangisi?", f"İzlediğimiz {len(L)} model içinde {E(L[0][1])}, {tam(L[0][0])} TL ({tr_date(L[0][3])} fiyatı)."),
              ("Asgari ücretle sıfır araba almak kaç ay sürer?", f"{y} net asgari ücreti {fmt(net)} TL. Hiç harcamadan biriktirsen {E(L[0][1])} için {tam(L[0][0] / net)} ay gerekir."),
              ("Bu fiyata ne dahil?", "Anahtar teslim başlangıç fiyatıdır: vergiler dahil, trafik sigortası, kasko ve isteğe bağlı donanım hariç. Kampanyalı fiyat stokla sınırlıdır, bayiden teyit et.")]
        g = f"""<h1>Sıfır araba fiyatları {LAST[:4]}: en ucuzdan pahalıya</h1><p class='lead'>{len(L)} modelin en ucuz sürümü. En düşük fiyat <b>{tam(L[0][0])} TL</b> ile {E(L[0][1])}.</p>
<table><tr><th>Model</th><th>Fiyat</th><th>Sürüm</th><th>Fiyatın tarihi</th></tr>{"".join(f"<tr><td>{E(ad)}</td><td><b>{tam(p)} TL</b></td><td>{E(surum(v, ad))}</td><td>{tr_date(t) if re.fullmatch(r'\d{4}-\d\d-\d\d', t) else E(t)}</td></tr>" for p, ad, v, t, ls in L)}</table><p class='kucuk'>Araba fiyatları markalar liste yayımladıkça değişir, her gün oynamaz. Yanındaki tarih, fiyatın geçerli olduğu listenin tarihidir. Yeni liste çıktıkça güncellenir.</p>"""
        if kmp: g += "<h2>Liste fiyatı ile kampanya farkı</h2>" + "".join(f"<p>{E(ad)} için liste fiyatı {tam(ls)} TL, kampanyalı fiyat {tam(p)} TL. Aradaki {tam(ls - p)} TL, yani liste fiyatının %{fmt((1 - p / ls) * 100, 0)} kadarı kampanyadan geliyor. Kampanya bitince araba zamlanmış görünür, oysa liste fiyatı aynı kalmış olabilir.</p>" for p, ad, _, _, ls in kmp)
        g += f"""<h2>Araba sana ayda kaça mal olur?</h2><p>Satın alma fiyatı işin bir kısmı. Birikimini, kilometreni ve arabanın tüketimini yaz.</p>
<div class='kutu'><div class='hf'><label>Model<select id='am'>{"".join(f"<option value='{p}'>{E(ad)}, {tam(p)} TL</option>" for p, ad, *_ in L)}</select></label><label>Birikimin (TL)<input id='ab' inputmode='numeric' value='500.000'></label><label>Ayda biriktirebileceğin (TL)<input id='ay' inputmode='numeric' value='40.000'></label><label>Yılda kaç km?<input id='ak' inputmode='numeric' value='15.000'></label><label>100 km'de kaç litre?<input id='al' inputmode='decimal' value='6'></label></div>
<div class='snc' aria-live='polite'><div><b id='a1'>{tam(-(-(L[0][0] - 500000) // 40000))} ay</b>almak için biriktirme süresi</div><div><b id='a2'>{fmt(yk)} TL</b>aylık yakıt</div><div><b id='a3'>{fmt(yk * 12)} TL</b>yıllık yakıt</div></div></div>
<p class='kucuk'>Yakıt hesabı İstanbul Avrupa yakasında bugünkü benzin fiyatıyla yapılır: {fmt(ben)} TL. Biriktirme süresi arabanın fiyatı sabit kalırsa geçerlidir. Vergi, sigorta ve bakım dahil değildir.</p>
<h2>Kaç asgari ücret ediyor?</h2><table><tr><th>Model</th><th>Net asgari ücret karşılığı</th></tr>{"".join(f"<tr><td>{E(ad)}</td><td>{fmt(p / net, 1)} aylık ücret</td></tr>" for p, ad, *_ in L)}</table><p>İlindeki yakıt için <a href='/akaryakit/'>benzin ve motorin fiyatlarına</a> bak.</p>{faq_html(qa)}
<script>(function(){{var $=function(i){{return document.getElementById(i)}},n=function(i){{var v=$(i).value.trim();if(v.indexOf(',')>=0)v=v.replace(/\\./g,'').replace(',','.');else if(/^\\d{{1,3}}(\\.\\d{{3}})+$/.test(v))v=v.replace(/\\./g,'');return parseFloat(v)||0}},tl=function(x){{return x.toLocaleString('tr-TR',{{minimumFractionDigits:2,maximumFractionDigits:2}})+' TL'}},h=function(){{var k=Math.max(0,+$('am').value-n('ab')),a=n('ay'),y=n('ak')/100*n('al')*{ben};$('a1').textContent=!k?'Yetiyor':a>0?Math.ceil(k/a).toLocaleString('tr-TR')+' ay':'-';$('a2').textContent=tl(y/12);$('a3').textContent=tl(y)}};['am','ab','ay','ak','al'].forEach(function(i){{$(i).oninput=h;$(i).onchange=h}})}})()</script>"""
        urls.append(page("/araba-fiyatlari/", f"Sıfır araba fiyatları {LAST[:4]}: en ucuz {len(L)} model", f"En ucuz sıfır araba {L[0][1]}, {tam(L[0][0])} TL. Corolla, Egea, Clio, Togg ve diğerleri; birikimine göre süre ve aylık yakıt hesabı.", g, extra_ld=[faq_ld(qa)]))

    # ---------- yerli markalar ----------
    YM = (("Kurukahveci Mehmet Efendi", r"mehmet efendi", "Türk kahvesi, filtre kahve ve kakao", "Büyük paketin kilosu her zaman daha ucuz değil, 100 ve 500 gramı kilo fiyatıyla karşılaştır. Öğütülmüş kahve açılınca çabuk bayatlar, az içiyorsan küçük paket al."),
          ("Vefa Bozacısı", r"\bvefa\b", "Boza", "Boza kış içeceğidir, market rafında bütün yıl bulunmayabilir. Kısa ömürlüdür, soğukta durur; ucuza çok almak yerine tarihine bak."),
          ("Koska", r"\bkoska\b", "Helva, tahin, pekmez, reçel ve lokum", "Helvada tahin oranı ve fıstık miktarı fiyatı belirler. Sade ile fıstıklıyı değil, aynı çeşidi karşılaştır."),
          ("Seyidoğlu", r"\bseyidoğlu\b", "Reçel, helva, tahin ve baklava", "Reçelde meyve oranı etikette yazar; \"geleneksel\" ve \"ekstra geleneksel\" ayrı ürünlerdir."),
          ("Abdurrahman Tatlıcı", r"abdurrahman tatlıcı", "Tahin helvası ve lokum", "Zincir marketlerde az bulunur, bu yüzden burada görünen çeşit sınırlıdır."),
          ("Kahve Dünyası", r"kahve dünyası", "Kahve ve çikolata", "Kapsül, çekirdek ve öğütülmüş kahvenin fiyatını gram üzerinden karşılaştır."),
          ("Marmarabirlik", r"marmarabirlik", "Zeytin ve zeytinyağı", "Gemlik tipi siyah zeytinde kalibre küçüldükçe sayı büyür: 3XS, 2XS'ten küçük tanedir."),
          ("Tariş", r"\btariş\b", "Zeytinyağı, üzüm ve incir", "Üretici kooperatifi birliğidir. Sızma, natürel birinci ve riviera zeytinyağı aynı ürün değildir."),
          ("Apikoğlu", r"apikoğlu", "Sucuk, pastırma, kavurma ve füme et", "Fermente sucuk ile ısıl işlem görmüş sucuk ayrı üründür, etikette yazar. Pastırmada dilimli küçük paketin kilosu parçaya göre pahalıdır."),
          ("Kemal Kükrer", r"kemal kükrer", "Sirke, turşu ve sos", "Sirkede üzüm ve elma ayrı fiyatlanır; litreye bak."),
          ("Eyüp Sabri Tuncer", r"eyüp sabri", "Kolonya ve sabun", "Kolonyada 80 derece ve şişe boyu fiyatı değiştirir."), ("Rebul", r"\brebul\b", "Kolonya", "Lavanta kolonyasında cam ve plastik şişenin fiyatı farklıdır."), ("Hacı Şakir", r"hacı şakir", "Sabun ve duş jeli", "Kalıp sabunda paketteki toplam gramı karşılaştır, kalıp sayısını değil."))
    T = [*U, *EKU]; Y = []
    for ad, r, ne, oku in YM:
        S = sorted((u for u in T if re.search(r, tl_lower(u[0]))), key=lambda u: (-len(u[3]), u[1] == "Kozmetik", u[3][0][1]))
        if len(S) > 0: Y.append((ad, ne, oku, S))
    if len(Y) >= 6:
        top = sum(len(S) for *_, S in Y); v = next((S[0] for a, _, _, S in Y if a.startswith("Vefa")), None); kf = next((S[0] for a, _, _, S in Y if a.startswith("Kuru")), None)
        qa = [*([("Vefa boza kaç TL?", f"{tr_date(LAST)} itibarıyla {E(v[0])} en ucuz {E(v[3][0][0])} rafında {fmt(v[3][0][1])} TL.")] if v else []), *([("Kurukahveci Mehmet Efendi Türk kahvesi kaç TL?", f"{E(kf[0])} en ucuz {E(kf[3][0][0])} rafında {fmt(kf[3][0][1])} TL.")] if kf else []),
              ("Fiyatlar markanın kendi dükkânından mı?", ("Apikoğlu fiyatlarının bir kısmı markanın kendi internet mağazasından, ötekiler zincir marketlerin raflarından. " if "Apikoğlu" in MAG else "Hayır. Bu fiyatlar zincir marketlerin raflarından. ") + "Markanın kendi dükkânında açık satılan kahve, helva ya da bozanın fiyatı farklı olabilir.")]
        g = f"""<h1>Köklü yerli markaların fiyatları</h1><p class='lead'>Mehmet Efendi, Vefa, Koska, Marmarabirlik ve diğerleri: {len(Y)} markanın {tam(top)} ürünü bugün market raflarında kaça satılıyor?</p>{ARA("Örneğin koska tahin, vefa boza")}<div class='cip' style='margin-top:18px'>{"".join(f"<a href='#{slug(a)}'>{E(a)}</a>" for a, *_ in Y)}</div>"""
        for ad, ne, oku, S in Y:
            g += f"<h2 id='{slug(ad)}'>{E(ad)}</h2><p class='alt_'>{E(ne)}. {E(oku)}</p><div class='kart'>" + "".join(f"<a class='kr' {bag(u)}><span class='pn'><b>{E(u[0])}</b><small>{f'{len(u[3])} markette, en ucuz ' if len(u[3]) > 1 else ''}{E(u[3][0][0])}</small></span><span class='pf_'><b>{fmt(u[3][0][1])} TL</b></span></a>" for u in S[:6]) + "</div>" + (f"<a class='hep' href='{q(re.sub('Kurukahveci |Bozacısı| Tuncer', '', ad).strip())}'>{tam(len(S))} ürünün hepsi</a>" if len(S) > 6 else "")
        g += "<h2>Bir marka daha eklensin ister misin?</h2><p>Market rafında satılan yerli bir markayı burada görmek istiyorsan <a href='/iletisim/'>bize yaz</a>. Üreticiysen fiyat listeni gönderebilirsin, kendi satış fiyatını da kaynağıyla ekleriz.</p>" + faq_html(qa)
        urls.append(page("/yerli-markalar/", "Mehmet Efendi, Vefa, Koska fiyatları: yerli markalar", f"Köklü {len(Y)} yerli markanın {tam(top)} ürününün bugünkü market fiyatı: Mehmet Efendi kahve, Vefa boza, Koska helva, Marmarabirlik zeytin.", g, extra_ld=[faq_ld(qa)]))
    return urls
