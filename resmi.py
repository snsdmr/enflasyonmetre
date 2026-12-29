"""Resmi TÜFE verisiyle çalışan sayfalar: enflasyon hesaplama, emekli ve memur zammı, kira artış oranı, enflasyon oranı.
Veri tufe.json'dan gelir (tufe_cek.py her gün Merkez Bankası tablosundan tazeler). Sayfalar yeni ay açıklanınca kendiliğinden değişir."""
import datetime, html, json, math, os
E = html.escape
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
T = json.load(open("tufe.json", encoding="utf-8")); K = sorted(T); SON = K[-1]
# Memur toplu sözleşme zamları: 2025 Hakem Kurulu kararı (8. Dönem). Yeni sözleşme imzalanınca eklenir.
TOPLU = {(2026, 1): 11, (2026, 2): 7, (2027, 1): 5, (2027, 2): 4}
# TÜİK dışındaki kurumların açıkladığı oranlar: ay -> kurum -> [aylık, yıllık]
DIGER = json.load(open("diger_enflasyon.json", encoding="utf-8")) if os.path.exists("diger_enflasyon.json") else {}

def kay(k, n):
    """k ayından n ay sonrası (n eksi olabilir)."""
    t = int(k[:4]) * 12 + int(k[5:]) - 1 + n
    return f"{t // 12}-{t % 12 + 1:02d}"
def ad(k): return f"{AY[int(k[5:]) - 1]} {k[:4]}"
def ayad(k): return AY[int(k[5:]) - 1]
AYDA = "Ocak'ta Şubat'ta Mart'ta Nisan'da Mayıs'ta Haziran'da Temmuz'da Ağustos'ta Eylül'de Ekim'de Kasım'da Aralık'ta".split()
def adda(k): return f"{ad(k)}'{dict(zip('0123456789', ('da','de','de','te','te','te','da','de','de','da')))[k[3]]}"
def gunde(d): return f"{d.day} {AYDA[d.month - 1]}"

# Endeks: 12 ay önceki değer × yıllık değişim. Aylık yuvarlama hataları birikmez.
IX = {"2004-12": 1.0}
for k in K: IX[k] = IX[kay(k, -12)] * (1 + T[k][0] / 100) if kay(k, -12) in IX else IX[kay(k, -1)] * (1 + T[k][1] / 100)

# En düşük SSK ve Bağ-Kur aylığı: 5510 sayılı Kanun ek 19. madde. Kanun değişince buraya yazılır: (tutar, dayanak)
EN_DUSUK = (23552, "31 Temmuz 2026 tarihli Resmî Gazete, 7590 sayılı Kanun")
# Asgari ücret: yıl -> (net, brüt, dayanak)
ASGARI = {2026: (28075.50, 33030.00, ""), 2027: (36521.10, 42966.00, "25 Aralık 2026 tarihli ve 33471 sayılı Resmî Gazete")}
KIRA_RESMI = {"2026-10": 31.23}   # TÜİK bülteniyle hesabımız arasında yuvarlamadan 0,01 fark çıkan aylar
def kira(k, ix=IX):
    """k ayı verisine göre 12 aylık ortalama değişim: bir sonraki ay yenilenen kiranın tavanı."""
    if ix is IX and k in KIRA_RESMI: return KIRA_RESMI[k]
    return (sum(ix[kay(k, -i)] for i in range(12)) / sum(ix[kay(k, -i)] for i in range(12, 24)) - 1) * 100
def kira_tahmin(a):
    """Sıradaki ay enflasyonu %a olursa kira tavanı."""
    n = kay(SON, 1); return kira(n, {**IX, n: IX[SON] * (1 + a / 100)})

def aciklama(k):
    """k ayı verisinin açıklanacağı gün: izleyen ayın 3'ü, hafta sonuysa ilk iş günü."""
    n = kay(k, 1); d = datetime.date(int(n[:4]), int(n[5:]), 3)
    while d.weekday() > 4: d += datetime.timedelta(1)
    return d
GUN = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
def gunyaz(d): return f"{d.day} {AY[d.month - 1]} {d.year} {GUN[d.weekday()]}"

def donem():
    """Zam dönemi: (başlangıç ayı, bitiş ayı, zammın uygulanacağı ay, biriken aylar, kesin mi)."""
    y, m = int(SON[:4]), int(SON[5:])
    bas = f"{y}-{'01' if m <= 6 else '07'}"; bit = f"{y}-{'06' if m <= 6 else '12'}"
    aylar = [k for k in K if bas <= k <= SON]
    return bas, bit, kay(bit, 1), aylar, SON == bit

SAYI_JS = """function oku(s){s=String(s).replace(/[^0-9.,]/g,'');if(s.indexOf(',')>-1)s=s.replace(/\\./g,'').replace(',','.');else if(/^\\d{1,3}(\\.\\d{3})+$/.test(s))s=s.replace(/\\./g,'');return parseFloat(s)||0}
function yaz(x,d){return x.toLocaleString('tr-TR',{minimumFractionDigits:d==null?2:d,maximumFractionDigits:d==null?2:d})}"""

def uret(page, tr_date, LAST, fmt, faq_ld, faq_html, market=()):
    """market: [(ad, birim fiyat, birim)], bugünün en düşük raf fiyatları."""
    urls = []; tam = lambda x: fmt(x, 0); yuz = lambda x, d=2: ("-" if x < 0 else "") + "%" + fmt(abs(x), d)
    tb = lambda bas, sat: "<table><tr>" + "".join(f"<th>{h}</th>" for h in bas) + "</tr>" + "".join("<tr>" + "".join(f"<td>{h}</td>" for h in s) + "</tr>" for s in sat) + "</table>"
    yil, ay = T[SON]; sira = kay(SON, 1); acik = gunyaz(aciklama(sira))
    kaynak = f"<p>Kaynak: TÜİK Tüketici Fiyat Endeksi, <a href='https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Istatistikler/Enflasyon+Verileri/Tuketici+Fiyatlari' rel='nofollow'>Merkez Bankası tablosu</a>. Son veri: {ad(SON)}.</p>"
    L = {"hesap": ("/enflasyon-hesaplama/", "Enflasyon hesaplama"), "zam": ("/emekli-zammi/", "Emekli ve memur zammı hesaplama"), "asg": ("/asgari-ucret/", f"Asgari ücret {max(ASGARI)}"), "kira": ("/kira-artis-orani/", "Kira artış oranı hesaplama"), "oran": ("/enflasyon-orani/", "Enflasyon oranı: TÜİK, ENAG, İTO")}
    diger = lambda ben: "<h2>Diğer hesaplamalar</h2><p class='pop'>" + "".join(f"<a href='{u}'>{t}</a>" for k, (u, t) in L.items() if k != ben) + "<a href='/gida-enflasyonu/'>Gıda enflasyonu</a><a href='/mutfak-masrafi/'>Aylık mutfak masrafı</a></p>"
    bilgi = "<p class='foot'>Bu sayfa bilgi amaçlıdır, resmi bir belge ya da hukuki görüş değildir.</p>"

    # --- 1. enflasyon hesaplama ---
    b0 = "2020-01"; kat = IX[SON] / IX[b0]
    yillar = [f"{y}-{SON[5:]}" for y in range(2005, int(SON[:4])) if f"{y}-{SON[5:]}" in IX]
    sec = lambda i, s: f"<select id='{i}a' aria-label='Ay'>" + "".join(f"<option value='{n:02d}'{' selected' if s[5:] == f'{n:02d}' else ''}>{a}</option>" for n, a in enumerate(AY, 1)) + "</select>" + f"<select id='{i}y' aria-label='Yıl'>" + "".join(f"<option{' selected' if s[:4] == str(y) else ''}>{y}</option>" for y in range(int(SON[:4]), 2004, -1)) + "</select>"
    alinan = lambda t: tb(["Ürün", "En ucuz raf fiyatı", f"{tam(t)} TL ile"], [(E(a), f"{fmt(f)} TL/{E(u)}", f"{fmt(t / f, 0 if u == 'adet' else 1)} {E(u)}") for a, f, u in market])
    qa = [("2020'deki 1.000 TL bugün kaç TL?", f"Ocak 2020'deki 1.000 TL, {ad(SON)} fiyatlarıyla {fmt(1000 * kat)} TL'ye karşılık gelir. Aradaki toplam enflasyon {yuz((kat - 1) * 100)}."),
          ("Enflasyon hesaplama formülü nedir?", "Tutar × (bitiş ayının endeksi ÷ başlangıç ayının endeksi). Aylık oranlar toplanmaz, üst üste çarpılır. İki ay üst üste %3 artış %6 değil, %6,09 eder."),
          ("Maaşım enflasyon karşısında eridi mi?", "Eski maaşını, o maaşı aldığın ayı ve bugünkü maaşını yukarıdaki ikinci hesaba yaz. Sonuç eksi çıkarsa alım gücün o kadar azalmış demektir."),
          ("Hesap hangi verilerle yapılıyor?", f"TÜİK'in tüketici fiyat endeksiyle, Ocak 2005 ile {ad(SON)} arası. Yayımlanan oranlar iki hane yuvarlandığı için uzun dönemlerde binde birkaçlık fark olabilir.")]
    g = f"""<h1>Enflasyon hesaplama</h1><p class='lead'>Geçmişteki paranın bugünkü değerini gör. Örnek: Ocak 2020'deki 1.000 TL, {ad(SON)} itibarıyla <b>{fmt(1000 * kat)} TL</b> eder.</p>
<div class='kutu'><div class='hf'><label>Tutar (TL)<input id='tu' inputmode='decimal' value='1.000'></label><label>Başlangıç<span class='ik2'>{sec('b', b0)}</span></label><label>Bitiş<span class='ik2'>{sec('s', SON)}</span></label></div>
<div class='snc' aria-live='polite'><div><b id='o1'>{fmt(1000 * kat)} TL</b>bitiş ayındaki karşılığı</div><div><b id='o2'>{yuz((kat - 1) * 100)}</b>toplam enflasyon</div><div><b id='o3'>{yuz((kat ** (12 / ((int(SON[:4]) - 2020) * 12 + int(SON[5:]) - 1)) - 1) * 100)}</b>yıllık ortalama</div></div><p id='uy' style='margin:12px 0 0'></p><div class='ey'><button class='btn ac_ wa' type='button'>WhatsApp'ta paylaş</button><a class='btn ac_' href='#maas'>Maaşın yetişti mi?</a></div></div>
<h2 id='maas'>Maaşın enflasyona yetişti mi?</h2><div class='kutu'><div class='hf'><label>Eski maaş (TL)<input id='em' inputmode='decimal' value='28.000'></label><label>O maaşı aldığın ay<span class='ik2'>{sec('m', kay(SON, -10))}</span></label><label>Bugünkü maaş (TL)<input id='ym' inputmode='decimal' value='35.000'></label></div><p id='ms' aria-live='polite' style='margin:14px 0 0;font-size:18px'></p></div>
"""
    if market: g += f"<h2>1.000 TL bugün markette ne alıyor?</h2><p>Endeks soyut kalıyorsa raftan bak. {tr_date(LAST)} itibarıyla izlediğimiz zincirlerdeki en düşük fiyatlarla:</p>" + alinan(1000)
    g += f"<h2>Yıl yıl enflasyon</h2><p>Aralık ayı itibarıyla yıllık oran ve bugünkü karşılık. Son satır {ad(SON)} verisidir.</p>" + tb(["Yıl", "Yıllık enflasyon", f"Yıl sonundaki 1.000 TL, {ad(SON)}"], [(str(y), yuz(T[f'{y}-12'][0]), f"{fmt(1000 * IX[SON] / IX[f'{y}-12'])} TL") for y in range(2005, int(SON[:4]) + 1) if f"{y}-12" in T] + ([(ad(SON), yuz(yil), "1.000,00 TL")] if SON[5:] != "12" else []))
    g += kaynak + faq_html(qa) + diger("hesap") + bilgi
    g += "<script>(function(){var I=" + json.dumps({k: round(IX[k], 5) for k in sorted(IX)}, separators=(",", ":")) + ",S='" + SON + "',$=function(i){return document.getElementById(i)};" + SAYI_JS + """
function ay(i){return $(i+'y').value+'-'+$(i+'a').value}function fark(a,b){return (b.slice(0,4)-a.slice(0,4))*12+(b.slice(5)-a.slice(5))}
function h(){var a=ay('b'),b=ay('s'),t=oku($('tu').value),u='';if(b>S){b=S;u='Bitiş için son açıklanan ay kullanıldı: '+S.slice(5)+'.'+S.slice(0,4)+'.'}if(a>S){a=S}
var k=I[b]/I[a],n=fark(a,b);$('o1').textContent=yaz(t*k)+' TL';$('o2').textContent=(k<1?'-':'')+'%'+yaz(Math.abs(k-1)*100);$('o3').textContent=n>11?'%'+yaz((Math.pow(k,12/n)-1)*100):'-';$('uy').textContent=u}
function m(){var a=ay('m');if(a>S)a=S;var e=oku($('em').value),y=oku($('ym').value),g=e*I[S]/I[a];if(!e||!y){$('ms').textContent='';return}var r=(y/g-1)*100;
$('ms').innerHTML='Aynı alım gücü için bugün <b>'+yaz(g,0)+' TL</b> alman gerekirdi. Alım gücün <b class="'+(r<0?'up':'down')+'">%'+yaz(Math.abs(r),1)+' '+(r<0?'azaldı':'arttı')+'</b>.'}
['tu','ba','by','sa','sy'].forEach(function(i){$(i).addEventListener('input',h)});['em','ma','my','ym'].forEach(function(i){$(i).addEventListener('input',m)});m()})()</script>"""
    urls.append(page(L["hesap"][0], f"Enflasyon hesaplama {LAST[:4]}: paranın bugünkü değeri | Enflasyonmetre", f"Geçmişteki paranın bugünkü değerini ve maaşının alım gücünü hesapla. 2005 ile {ad(SON)} arası TÜİK verileri. Ocak 2020'deki 1.000 TL bugün {tam(1000 * kat)} TL.", g, extra_ld=[faq_ld(qa)]))

    # --- 2. emekli ve memur zammı ---
    bas, bit, uyg, aylar, kesin = donem(); bir = 1.0
    for k in aylar: bir *= 1 + T[k][1] / 100
    ys = lambda k: (int(k[:4]), 1 if int(k[5:]) <= 6 else 2)
    eski, yeni = TOPLU.get(ys(bas)), TOPLU.get(ys(uyg))
    memur = (lambda b: ((1 + yeni / 100) * max(1, b / (1 + eski / 100)) - 1) * 100) if eski is not None and yeni is not None else None
    emz = round((bir - 1) * 100, 2); mez = round(memur(bir), 2) if memur else None   # tutarlar ekranda yazan iki haneli oranla hesaplanır
    ze = 1 + emz / 100
    eksik = 6 - len(aylar); son_acik = gunyaz(aciklama(bit))
    sayi = {1: "Bir", 2: "İki", 3: "Üç", 4: "Dört", 5: "Beş", 6: "Altı"}[len(aylar)]
    if kesin: lead = f"{ad(uyg)} zammı belli oldu: SSK ve Bağ-Kur emeklisine <b>{yuz(emz)}</b>" + (f", memur ve memur emeklisine <b>{yuz(mez)}</b>" if memur else "") + "."
    else: lead = f"{sayi} aylık enflasyona göre {ad(uyg)} zammı şimdilik SSK ve Bağ-Kur emeklisi için <b>{yuz(emz)}</b>" + (f", memur ve memur emeklisi için <b>{yuz(mez)}</b>" if memur else "") + f". Kesin oran {son_acik} günü {ayad(bit)} verisiyle belli olacak."
    maas = [20000, 23552, 25000, 27500, 30000, 35000, 40000, 45000, 50000, 60000, 75000, 100000] if uyg == "2027-01" else [20000, 25000, 30000, 35000, 40000, 45000, 50000, 60000, 75000, 100000]
    qa = [(f"{ad(uyg)} emekli zammı ne kadar?", (f"SSK ve Bağ-Kur emeklileri için kesin oran {yuz(emz)}." if kesin else f"{ad(SON)} sonuna kadar biriken oran {yuz(emz)}. {('Kalan ' + str(eksik) + ' ayın') if eksik > 1 else ayad(bit) + ' ayının'} enflasyonu eklenince kesinleşecek.")),
          ("Emekli zammı ne zaman açıklanacak?", f"TÜİK {ad(bit)} enflasyonunu {son_acik} günü saat 10.00'da açıkla{'dı' if kesin else 'yacak'}. Oran o anda kesinleş{'ti' if kesin else 'ir'}.")]
    if memur: qa.append(("Memur zammı nasıl hesaplanıyor?", f"Önce enflasyon farkı bulunur: altı aylık dönemin birikimli enflasyonunun, geçen dönem verilen %{eski} toplu sözleşme zammını aşan kısmı. Sonra yeni dönemin %{yeni} zammıyla çarpılır. {ad(SON)} sonuna kadarki {len(aylar)} ayın verisiyle hesap: 1,{yeni:02d} × ({fmt(bir, 4)} ÷ 1,{eski:02d}) = {fmt(1 + mez / 100, 4)}."))
    qa.append(("En düşük emekli aylığı da bu oranda mı artıyor?", "En düşük aylık kanunla ayrıca belirlenir. Bu yüzden enflasyon oranından farklı artabilir."))
    g = f"""<h1>{ad(uyg)} emekli ve memur zammı hesaplama</h1><p class='lead'>{lead}</p>
<div class='kutu'><div class='hf'><label>Şu anki maaş ya da aylık (TL)<input id='zm' autocomplete='off' inputmode='decimal' value='25.000'></label><label>Kimsin?<select id='zk'><option value='e'>SSK ya da Bağ-Kur emeklisi</option>{"<option value='m'>Memur ya da memur emeklisi</option>" if memur else ""}</select></label></div><div class='hzr' data-i='zm'><button type='button'>20.000 TL</button><button type='button'>25.000 TL</button><button type='button'>30.000 TL</button><button type='button'>40.000 TL</button></div>
<div class='snc' aria-live='polite'><div><b id='z1'>{fmt(25000 * ze)} TL</b>yeni aylığın</div><div><b id='z2'>{fmt(250 * emz)} TL</b>aylık artış</div><div><b id='z3'>{yuz(emz)}</b>zam oranı</div></div>
{"" if kesin else f"<label class='tah'>{(ayad(bit) + ' enflasyonu') if eksik == 1 else 'Kalan aylarda toplam enflasyon'} tahminin (%)<input id='zt' inputmode='decimal' placeholder='boş bırakabilirsin'></label>"}<div class='ey'><button class='btn ac_ wa' type='button'>WhatsApp'ta paylaş</button></div></div>"""
    if uyg == "2027-01":
        g += f"<h2>En düşük emekli aylığı ne kadar olur?</h2><p>Bugün geçerli en düşük aylık {tam(EN_DUSUK[0])} TL ({EN_DUSUK[1]}). {'Kesinleşen' if kesin else 'Şu ana kadar biriken'} {yuz(emz)} oranı aynen uygulansaydı {tam(EN_DUSUK[0] * ze)} TL ederdi. En düşük aylık ayrıca yasayla belirlenir, bu yalnızca bir hesaptır.</p><p>Zam önce kök aylığa, yani devlet desteği eklenmeden önceki kendi aylığına uygulanır. Kök aylığın zamdan sonra da en düşük tutarın altında kalıyorsa eline geçen para ancak en düşük aylık yükselirse artar.</p>"
    if not kesin and eksik == 1:
        sen = [.25, .5, .75, 1, 1.25, 1.5]
        g += f"<h2>{ayad(bit)} enflasyonuna göre zam ne olur?</h2>" + tb([f"{ayad(bit)} enflasyonu", "SSK ve Bağ-Kur"] + (["Memur ve memur emeklisi"] if memur else []), [[yuz(s), yuz((bir * (1 + s / 100) - 1) * 100)] + ([yuz(memur(bir * (1 + s / 100)))] if memur else []) for s in sen])
    g += f"<h2>Maaşa göre {'zamlı tutar' if kesin else 'şu ana kadarki zam'}</h2>" + tb(["Şu anki tutar", "SSK ve Bağ-Kur"] + (["Memur ve memur emeklisi"] if memur else []), [[f"{tam(m)} TL", f"{tam(m * ze)} TL"] + ([f"{tam(m * (1 + mez / 100))} TL"] if memur else []) for m in maas])
    g += f"<h2>Oran nereden geliyor?</h2><p>SSK ve Bağ-Kur emeklisinin zammı, {ad(bas)} ile {ad(bit)} arasındaki altı aylık enflasyonun birikimli toplamıdır.{'' if kesin else f' Şu an ilk {len(aylar)} ayın verisi belli, aşağıdaki {yuz(emz)} bu aylara ait. {ayad(bit)} verisi {son_acik} günü eklenecek.'}</p>" + tb(["Ay", "Aylık enflasyon", "Birikimli"], [[ad(k), yuz(T[k][1]), yuz((math.prod(1 + T[j][1] / 100 for j in aylar[:i + 1]) - 1) * 100)] for i, k in enumerate(aylar)])
    g += f"<h2>Zam mutfağa yetiyor mu?</h2><p>Zam oranı genel enflasyona göre hesaplanır, emeklinin harcamasında ise gıdanın payı daha yüksektir. <a href='/yazilar/emekli-zammi-mutfak/'>Zammı gıda fiyatlarıyla karşılaştırdık</a>, <a href='/sosyal/emekli/'>emekli enflasyonunu</a> da her gün ayrı hesaplıyoruz. Aylığını en çok uzatan şey markette: <a href='/market/'>bugün en ucuz market hangisi</a>, buradan bak.</p>"
    g += kaynak + faq_html(qa) + diger("zam") + bilgi
    g += f"<script>(function(){{var B={bir:.8f},E={eski or 0},Y={yeni or 0},$=function(i){{return document.getElementById(i)}};" + SAYI_JS + """
function h(){var m=oku($('zm').value),t=$('zt')?oku($('zt').value):0,b=B*(1+t/100),o=1+Math.round((($('zk').value=='m'?(1+Y/100)*Math.max(1,b/(1+E/100)):b)-1)*1e4)/1e4;
$('z1').textContent=yaz(m*o)+' TL';$('z2').textContent=yaz(m*(o-1))+' TL';$('z3').textContent='%'+yaz((o-1)*100)}
['zm','zk','zt'].forEach(function(i){$(i)&&$(i).addEventListener('input',h)})})()</script>"""
    urls.append(page(L["zam"][0], (f"{ad(uyg)} emekli zammı {yuz(emz)}: SSK, Bağ-Kur, memur" if kesin else f"Emekli zammı hesaplama {ad(uyg)}: SSK, Bağ-Kur, memur") + " | Enflasyonmetre",
                     f"{ad(uyg)} zammı {'kesinleşti' if kesin else 'şimdilik'}: SSK ve Bağ-Kur {yuz(emz)}" + (f", memur {yuz(mez)}" if memur else "") + (". Maaşını yaz, zamlı tutarı gör." if kesin else f". Kesin oran {gunde(aciklama(bit))}. Maaşını yaz, zamlı tutarı gör."), g, extra_ld=[faq_ld(qa)]))

    # --- 3. kira artış oranı ---
    kr = round(kira(SON), 2); bu, sonraki = sira, kay(sira, 1)
    qa = [(f"{ad(bu)} kira artış oranı ne kadar?", f"{adda(bu)} yenilenen konut ve çatılı işyeri kiralarında artış tavanı {yuz(kr)}. Oran, {ad(SON)} verisindeki 12 aylık ortalamadır."),
          (f"{ad(sonraki)} kira artış oranı ne zaman açıklanacak?", f"TÜİK {ad(bu)} enflasyonunu {acik} günü saat 10.00'da açıklayacak. {ad(sonraki)} oranı o gün belli olur."),
          ("Kira artışı yıllık enflasyona göre mi yapılır?", f"Hayır. Haberlerde geçen yıllık enflasyon ({ad(SON)} için {yuz(yil)}) değil, 12 aylık ortalamalara göre değişim ({yuz(kr)}) kullanılır."),
          ("Ev sahibi bu orandan az ya da çok isteyebilir mi?", "Bu oran üst sınırdır. Sözleşmede daha düşük bir oran yazıyorsa o geçerlidir. Beş yılı dolan sözleşmelerde kira bedeli mahkeme yoluyla yeniden belirlenebilir.")]
    g = f"""<h1>Kira artış oranı ve hesaplama</h1><p class='lead'>{adda(bu)} yenilenen kiralarda artış tavanı <b>{yuz(kr)}</b>. {ad(sonraki)} oranı {acik} günü belli olacak.</p>
<div class='kutu'><div class='hf'><label>Şu anki kira (TL)<input id='kk' inputmode='decimal' value='25.000'></label><label>Yenileme ayı<select id='ka'>{"".join(f"<option value='{kira(kay(SON, -i)):.2f}'>{ad(kay(SON, 1 - i))}</option>" for i in range(12))}</select></label></div><div class='hzr' data-i='kk'><button type='button'>15.000 TL</button><button type='button'>20.000 TL</button><button type='button'>25.000 TL</button><button type='button'>40.000 TL</button></div>
<div class='snc' aria-live='polite'><div><b id='k1'>{fmt(25000 * (1 + kr / 100))} TL</b>yeni kiran en fazla</div><div><b id='k2'>{fmt(250 * kr)} TL</b>aylık artış</div><div><b id='k3'>{yuz(kr)}</b>uygulanan oran</div></div><label class='tah'>Sözleşmendeki oran (%), varsa<input id='ks' inputmode='decimal' placeholder='boş bırakabilirsin'></label><div class='ey'><button class='btn ac_ wa' type='button'>WhatsApp'ta paylaş</button><button class='btn ac_' type='button' data-ics='ka'>Gelecek yıl hatırlat</button></div></div>
<h2>{ad(sonraki)} kira artış oranı ne olur?</h2><p>{ad(bu)} enflasyonu henüz açıklanmadı. Farklı sonuçlara göre tavan şöyle çıkıyor:</p>""" + tb([f"{ayad(bu)} enflasyonu", f"{ad(sonraki)} tavanı", "25.000 TL kira"], [(yuz(s), yuz(kira_tahmin(s)), f"{tam(25000 * (1 + kira_tahmin(s) / 100))} TL") for s in (.25, .5, .75, 1, 1.25, 1.5)])
    g += "<h2>Kiraya göre artış tablosu</h2>" + tb(["Şu anki kira", "Aylık artış", "Yeni kira"], [(f"{tam(k)} TL", f"{tam(k * kr / 100)} TL", f"{tam(k * (1 + kr / 100))} TL") for k in (10000, 15000, 20000, 25000, 30000, 35000, 40000, 50000, 60000, 75000)])
    g += "<h2>Aylara göre kira artış oranları</h2><p>Oranlar yayımlanan TÜFE verisinden hesaplanır. Yuvarlama yüzünden resmi bültenle 0,01 puan fark olabilir.</p>" + tb(["Yenileme ayı", "Tavan", "Aynı aydaki yıllık enflasyon"], [(ad(kay(k, 1)), yuz(kira(k)), yuz(T[k][0])) for k in reversed(K[-24:])])
    g += kaynak + faq_html(qa) + diger("kira") + bilgi
    g += "<script>(function(){var $=function(i){return document.getElementById(i)};" + SAYI_JS + """
function h(){var k=oku($('kk').value),t=parseFloat($('ka').value),s=oku($('ks').value),o=s>0&&s<t?s:t;$('k1').textContent=yaz(k*(1+o/100))+' TL';$('k2').textContent=yaz(k*o/100)+' TL';$('k3').textContent='%'+yaz(o)}
['kk','ka','ks'].forEach(function(i){$(i).addEventListener('input',h)})})()</script>"""
    urls.append(page(L["kira"][0], f"Kira artış oranı {ad(bu)} {yuz(kr)}, {ad(sonraki)} hesabı | Enflasyonmetre", f"{ad(bu)} kira artış oranı {yuz(kr)}. {ad(sonraki)} oranı {aciklama(bu).day} {AY[aciklama(bu).month - 1]} günü belli oluyor. Kiranı yaz, yeni tutarı hesapla.", g, extra_ld=[faq_ld(qa)]))

    # --- 4. enflasyon oranı ---
    dk = [k for k in sorted(DIGER, reverse=True) if k >= kay(SON, -11)][:1]; dk = dk[0] if dk else None
    fr = "" if not dk else ", ".join(f"{n} %{fmt(v[1])}" for n, v in DIGER[dk].items())
    qa = [("Enflasyon oranı kaç?", f"TÜİK'e göre {adda(SON)} tüketici enflasyonu aylık {yuz(ay)}, yıllık {yuz(yil)}."),
          (f"{ad(sira)} enflasyonu ne zaman açıklanacak?", f"TÜİK'in takvimine göre {acik} günü saat 10.00'da."),
          ("Yıl başından beri enflasyon ne kadar?", f"{SON[:4]} yılının ilk {int(SON[5:])} ayında birikimli enflasyon {yuz((IX[SON] / IX[f'{int(SON[:4]) - 1}-12'] - 1) * 100)}.")]
    if dk: qa.insert(1, ("ENAG ve TÜİK enflasyonu neden farklı?", f"Sepetleri, fiyat kaynakları ve hesap yöntemleri farklıdır. {ad(dk)} için yıllık oranlar: TÜİK {yuz(T[dk][0])}, {fr}. İTO yalnızca İstanbul'u ölçer. Maaş zammı ve kira artışında TÜİK oranı kullanılır."))
    g = f"<h1>Enflasyon oranı kaç?</h1><p class='lead'>{ad(SON)}: aylık <b>{yuz(ay)}</b>, yıllık <b>{yuz(yil)}</b> (TÜİK). {ad(sira)} verisi {acik} günü açıklanacak.</p>"
    if dk: g += f"<h2>TÜİK, ENAG ve İTO: {ad(dk)}</h2>" + tb(["Kurum", "Neyi ölçüyor?", "Aylık", "Yıllık"], [("TÜİK", "Türkiye geneli, resmi oran", yuz(T[dk][1]), yuz(T[dk][0]))] + [(n, {"ENAG": "Türkiye geneli, bağımsız araştırma grubu", "İTO": "İstanbul perakende fiyatları"}.get(n, ""), yuz(v[0]), yuz(v[1])) for n, v in DIGER[dk].items()])
    g += "<h2>Aylara göre enflasyon (TÜİK)</h2>" + tb(["Ay", "Aylık", "Yıllık", "12 aylık ortalama"], [(ad(k), yuz(T[k][1]), yuz(T[k][0]), yuz(kira(k))) for k in reversed(K[-24:])])
    g += "<h2>Yıl sonu enflasyonu</h2>" + tb(["Yıl", "Aralık, yıllık"], [(str(y), yuz(T[f"{y}-12"][0])) for y in range(int(SON[:4]), 2004, -1) if f"{y}-12" in T])
    g += "<h2>Ay bitmeden fiyatlar nereye gidiyor?</h2><p>Resmi veri ayda bir gelir. Enflasyonmetre market, akaryakıt ve hizmet fiyatlarını her gün toplar: <a href='/'>bugün ucuzlayan ve pahalanan ürünler</a>, <a href='/gruplar/'>harcama gruplarında günlük değişim</a>.</p>" + kaynak + faq_html(qa) + diger("oran")
    urls.append(page(L["oran"][0], f"Enflasyon oranı {ad(SON)}: TÜİK, ENAG ve İTO | Enflasyonmetre", f"{ad(SON)} enflasyonu aylık {yuz(ay)}, yıllık {yuz(yil)}. {ad(sira)} verisi {aciklama(sira).day} {AY[aciklama(sira).month - 1]} günü. TÜİK, ENAG ve İTO oranları yan yana.", g, extra_ld=[faq_ld(qa)]))
    return urls

def bant(bugun):
    """Zam açıklanmadan önceki iki hafta ve sonraki 10 gün ana sayfanın üstünde görünen ince satır."""
    bas, bit, uyg, aylar, kesin = donem(); d = aciklama(bit); k = (d - datetime.date.fromisoformat(bugun)).days
    if not kesin and 0 <= k <= 14: return f"<a class='bnt' href='/emekli-zammi/'><span>Emekli zammı {d.day} {AY[d.month - 1]} saat 10.00'da belli oluyor.</span><b>Maaşını hesapla</b></a>"
    if kesin and -10 <= k <= 0: return f"<a class='bnt' href='/emekli-zammi/'><span>{ad(uyg)} emekli zammı belli oldu.</span><b>Yeni maaşını gör</b></a>"
    return ""

def asgari(page, tr_date, LAST, fmt, faq_ld, faq_html, market, sepet4):
    """Asgari ücretin markette karşılığı. market: [(ad, birim fiyat, birim)]; sepet4: 4 kişilik temel sepet tutarı."""
    Y = max(ASGARI); net, brut, day = ASGARI[Y]; en, eb, _ = ASGARI[Y - 1]; tam = lambda x: fmt(x, 0); SA = 225; z = net / SA
    def sure(f): m = max(1, round(f / z * 60)); return (f"{m // 60} sa " if m > 59 else "") + (f"{m % 60} dk" if m % 60 or m < 60 else "")
    pay = sepet4 / net * 100 if sepet4 else 0; y = market[0] if market else None
    qa = [(f"{Y} asgari ücret net ne kadar?", f"Aylık net {fmt(net)} TL, brüt {fmt(brut)} TL. 1 Ocak {Y} ile 31 Aralık {Y} arasında geçerli."),
          (f"Asgari ücrete {Y} için yüzde kaç zam geldi?", f"Net tutar {fmt(en)} TL'den {fmt(net)} TL'ye çıktı. Artış %{fmt((net / en - 1) * 100)}."),
          ("Asgari ücretin bir saatlik karşılığı ne kadar?", f"Aylık net tutar, bordrolarda kullanılan {SA} saate bölününce saatte {fmt(z)} TL eder.")]
    if pay: qa.append(("Temel market sepeti asgari ücretin ne kadarı?", f"{tr_date(LAST)} fiyatlarıyla 4 kişilik bir ailenin 20 ürünlük temel sepeti {tam(sepet4)} TL. Bu, net asgari ücretin yaklaşık %{fmt(pay, 0)} kadarı. Kırmızı et, ekmek ve dışarıda yemek bu sepette yok."))
    g = f"""<h1>Asgari ücret {Y}: markette ne alınır?</h1><p class='lead'>Net asgari ücret <b>{fmt(net)} TL</b>, brüt {fmt(brut)} TL. Bugünün en ucuz raf fiyatlarıyla neye yettiğini ve her ürün için kaç dakika çalışmak gerektiğini hesapladık.</p>
<div class='kutu'><div class='hf'><label>Aylık net maaşın (TL)<input id='am' inputmode='decimal' autocomplete='off' value='{fmt(net)}'></label></div><div class='hzr' data-i='am'><button type='button'>{fmt(net)} TL</button><button type='button'>50.000 TL</button><button type='button'>75.000 TL</button></div>
<div class='snc' aria-live='polite'><div><b id='a1'>{fmt(z)} TL</b>bir saatlik kazancın</div>""" + (f"<div><b id='a2'>%{fmt(pay, 0)}</b>temel sepetin payı</div><div><b>{tam(sepet4)} TL</b>4 kişilik temel sepet</div>" if pay else "") + f"""</div><div class='ey'><button class='btn ac_ wa' type='button'>WhatsApp'ta paylaş</button></div></div>
<h2>Kaç dakika çalışman gerekiyor?</h2><p>{tr_date(LAST)} itibarıyla izlediğimiz zincirlerdeki en düşük birim fiyatlar. Yukarıdaki maaşı değiştirince tablo da değişir.</p>
<table id='at'><tr><th>Ürün</th><th>Fiyat</th><th>Çalışma süresi</th><th>Maaşın tamamıyla</th></tr>""" + "".join(f"<tr data-f='{f:.4f}' data-u='{E(u)}'><td>{E(a)}</td><td>{fmt(f)} TL/{E(u)}</td><td>{sure(f)}</td><td>{tam(net / f)} {E(u)}</td></tr>" for a, f, u in market) + f"""</table>
<h2>{Y - 1} ile karşılaştırma</h2><table><tr><th>Yıl</th><th>Net</th><th>Brüt</th></tr><tr><td>{Y}</td><td>{fmt(net)} TL</td><td>{fmt(brut)} TL</td></tr><tr><td>{Y - 1}</td><td>{fmt(en)} TL</td><td>{fmt(eb)} TL</td></tr></table>
<p>Zam markete yetişiyor mu, <a href='/gida-enflasyonu/'>gıda enflasyonuna</a> bak. Emekliysen <a href='/emekli-zammi/'>emekli zammını</a>, ay sonunu hesaplıyorsan <a href='/mutfak-masrafi/'>aylık mutfak masrafını</a> aç.</p>
<p>Kaynak: {day}. Net tutar Çalışma ve Sosyal Güvenlik Bakanlığı hesabıdır. Market fiyatları İstanbul Kadıköy çevresindeki şubelerdendir.</p>""" + faq_html(qa)
    g += "<script>(function(){var $=function(i){return document.getElementById(i)};" + SAYI_JS + f"""
$('am').addEventListener('input',function(){{var m=oku(this.value);if(!m)return;var z=m/{SA};$('a1').textContent=yaz(z)+' TL';if($('a2'))$('a2').textContent='%'+yaz({sepet4:.2f}/m*100,0);
[].forEach.call(document.querySelectorAll('#at tr[data-f]'),function(r){{var f=+r.dataset.f,d=Math.max(1,Math.round(f/z*60));r.cells[2].textContent=(d>59?Math.floor(d/60)+' sa ':'')+(d%60||d<60?d%60+' dk':'');r.cells[3].textContent=yaz(m/f,0)+' '+r.dataset.u}})}})}})()</script>"""
    return page("/asgari-ucret/", f"Asgari ücret {Y}: net {fmt(net)} TL ile ne alınır? | Enflasyonmetre", f"{Y} asgari ücret net {fmt(net)} TL, brüt {tam(brut)} TL. Bugünkü market fiyatlarıyla ne alınır, hangi ürün kaç dakika çalışma eder?", g, extra_ld=[faq_ld(qa)])

def ana_sayfa(fmt):
    """Ana sayfadaki hesaplama kutuları."""
    bas, bit, uyg, aylar, kesin = donem(); b = 1.0
    for k in aylar: b *= 1 + T[k][1] / 100
    x = [("/enflasyon-orani/", f"Enflasyon, {ad(SON)}", f"%{fmt(T[SON][0])}", "yıllık, TÜİK"), ("/emekli-zammi/", f"Emekli zammı, {ad(uyg)}", f"%{fmt((b - 1) * 100)}", "kesinleşti" if kesin else f"şimdilik, {gunde(aciklama(bit))} kesinleşir"),
         ("/kira-artis-orani/", f"Kira artışı, {ad(kay(SON, 1))}", f"%{fmt(kira(SON))}", "en fazla"), ("/enflasyon-hesaplama/", "Enflasyon hesapla", "1.000 TL", "bugün kaç TL eder?")]
    return "<h2>Zam ve enflasyon hesapla</h2><div class='hsp'>" + "".join(f"<a href='{u}'><small>{E(a)}</small><b>{E(v)}</b><span>{E(s)}</span></a>" for u, a, v, s in x) + "</div>"
