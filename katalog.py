"""Aktüel katalog rehberi: her firmanın kendi yayınladığı güncel kataloğuna bağlantı verir.
Katalog görseli ya da fiyatı kopyalanmaz, saklanmaz; broşürlerin hakları firmalara aittir."""
import datetime, html, json, os, re

# (grup, ad, yayın düzeni / içerik, resmi adres)
FIRMA = [
 ("Marketler", "BİM", "Aktüel afişleri gün gün yayınlanır; salı ve cuma ürünleri ayrı afiştedir.", "https://www.bim.com.tr/Categories/680/afisler.aspx"),
 ("Marketler", "A101", "Aldın Aldın perşembe başlar. Haftanın Yıldızları cumartesiden cumaya geçerlidir.", "https://www.a101.com.tr/afisler"),
 ("Marketler", "Şok", "Haftanın Fırsatları çarşamba yenilenir. Sayfadan PDF olarak indirilebilir.", "https://kurumsal.sokmarket.com.tr/tr"),
 ("Marketler", "Migros", "Migroskop Dijital: güncel katalog ve Money kart indirimleri.", "https://migroskop.migros.com.tr/migroskop"),
 ("Marketler", "CarrefourSA", "Dönem kataloğu, özel gün ve gurme katalogları.", "https://www.carrefoursa.com/kataloglar"),
 ("Marketler", "Tarım Kredi", "Haftalık ve hafta sonu kampanyaları.", "https://www.tkkoop.com.tr/haftalik-kampanyalar"),
 ("Marketler", "Hakmar", "İndirim bülteni; hafta sonu ve aylık kampanyalar.", "https://hakmar.com.tr/indirim/"),
 ("Marketler", "Hakmar Express", "Salı ve perşembe aktüelleri ayrı kataloglarda.", "https://hakmarexpress.com.tr/kataloglar"),
 ("Marketler", "Happy Center", "İndirim bülteni.", "https://www.happycenter.com.tr/kurumsal/indirim-bulteni/indirim-bulteni"),
 ("Marketler", "Onur Market", "Bölgeye göre ayrı insertler. Önce şehrini seç.", "https://kurumsal.onurmarket.com/tr/kampanyalar/insertlerimiz"),
 ("Toptan satış", "Metro", "Dönem katalogları.", "https://www.metro-tr.com/promosyonlar"),
 ("Toptan satış", "Bizim Toptan", "Ev ve ofis, bakkal ve restoran için ayrı indirim katalogları.", "https://kurumsal.bizimtoptan.com.tr/"),
 ("Kişisel bakım", "Gratis", "Ürün kataloğu.", "https://www.gratis.com/gratis-katalog"),
 ("Kişisel bakım", "Watsons", "Aylık katalog. PDF olarak indirilebilir.", "https://katalog.watsons.com.tr/"),
 ("Kişisel bakım", "Rossmann", "Makyaj, kişisel bakım ve ev için aylık kataloglar.", "https://www.rossmann.com.tr/kataloglar"),
 ("Ev ve elektronik", "Bauhaus", "Kampanya dergisi.", "https://www.bauhaus.com.tr/dergilerimiz"),
 ("Ev ve elektronik", "Teknosa", "Güncel kampanyalar ve koşulları.", "https://www.teknosa.com/kampanyalar/"),
]
ESKI = ("bim", "bizim-toptan", "file", "onur-market", "diger-kataloglar", "kataloglar-derleme", "hakmar", "a101", "migros")   # kaldırılan arşiv sayfaları
CSS = """<style>
.kt{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:0;margin:14px 0;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.kk{padding:18px 20px;display:flex;flex-direction:column;gap:6px;box-shadow:0 0 0 .5px var(--line)}.kk h3{margin:0;font-size:18px}.kk p{margin:0;flex:1;font-size:15px;color:var(--mut)}.kk .btn{align-self:flex-start;font-size:15px;padding:8px 16px;min-height:44px;margin-top:8px;display:inline-flex;align-items:center}
.bg_{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(230px,46%),1fr));gap:26px 20px;margin:16px 0 8px}.bg_ article{min-width:0;display:flex;flex-direction:column}
.bg_ .kp{display:block;aspect-ratio:3/4;background:var(--soft);border:1px solid var(--line);border-radius:10px;overflow:hidden;position:relative}.bg_ .kp img{width:100%;height:100%;object-fit:cover;object-position:top;display:block;transition:transform .2s}.bg_ .kp:hover img{transform:scale(1.02)}.bg_ .kp span{position:absolute;left:0;bottom:14px;background:var(--p1);color:#fff;font-weight:600;font-size:14.5px;padding:5px 12px;border-radius:0 6px 6px 0}
.bg_ h3{font-size:17px;line-height:1.3;margin:12px 0 2px}.bg_ p{margin:0;color:var(--mut);font-size:14.5px;flex:1}.bg_ .ind_{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.bg_ .btn{font-size:15px;padding:0 14px;min-height:44px;display:inline-flex;align-items:center;flex:1;justify-content:center;white-space:nowrap}.bg_.esk .kp span{background:#4a4b52}
.oku{border:0;padding:0;width:min(1000px,100vw);height:100dvh;max-width:none;max-height:none;background:#2a2a2d;overflow:hidden}.oku[open]{display:flex;flex-direction:column}.oku::backdrop{background:#000000b3}.oku>div:first-child{display:flex;align-items:center;gap:10px;padding:10px 12px 10px 18px;background:#fff}.oku b{flex:1;font-size:16.5px;line-height:1.25}.oku .btn{min-height:44px;padding:0 14px;font-size:15px;display:inline-flex;align-items:center;white-space:nowrap}
.sfl{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:12px}.sfl img{display:block;width:100%;height:auto;margin:0 auto 12px;background:#444;min-height:200px}
</style>"""

AY = "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split()
def bitis(t, ilk):
    """'30 Aralık - 5 Ocak' gibi metinden bitiş günü; yıl yazmıyorsa kaydedildiği güne en yakın yıl"""
    m = re.search(r"[-–] ?(\d{1,2}) ([^\W\d]+)(?: (\d{4}))?", t); a = m and m[2].replace("İ", "i").replace("I", "ı").lower()
    if a not in AY: return None
    i = datetime.date.fromisoformat(ilk); f = lambda y: datetime.date(y, AY.index(a) + 1, min(int(m[1]), 28 if AY.index(a) == 1 else 30 if AY.index(a) in (3, 5, 8, 10) else 31))
    return f(int(m[3])) if m[3] else min((f(i.year + k) for k in (-1, 0, 1)), key=lambda g: abs((g - i).days))
def arsiv():
    """(güncel, geçmiş): güncel = firmanın son kontrolünde hâlâ yayında ve süresi dolmamış"""
    if not os.path.exists("veri/brosur.json"): return [], []
    z = json.load(open("veri/brosur.json", encoding="utf-8")); B = z["b"] if z.get("k") else []
    g = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).date(); yeni, eski = [], []
    for x in sorted(B, key=lambda x: x["ilk"], reverse=True):
        b = bitis(x["t"], x["ilk"]); (yeni if x["son"] == z["k"].get(x["m"]) and (b is None or b >= g) else eski).append(x)
    return yeni, eski
def brosurler(E, tr_date):
    Y, G = arsiv()
    if not Y and not G: return ""
    def kart(x):
        ad = f"{x['m']}: {x['ad']}"; t = x["t"] or tr_date(x["ilk"]) + " tarihinde kaydedildi"
        return f"<article><a class='kp' href='{E(x['pdf'])}' data-br='{x['id']}' data-s='{x['s']}' data-ad='{E(ad)}'><img src='/assets/brosur/{x['id']}.webp' alt='{E(ad)} broşürünün ilk sayfası' loading='lazy' width='480' height='640'><span>{E(x['m'])}</span></a><h3>{E(x['ad'])}</h3><p>{E(t)}<br>{x['s']} sayfa</p><div class='ind_'><button class='btn' type='button'>Aç, oku</button><a class='btn ac_' href='{E(x['pdf'])}' aria-label='{E(ad)} PDF indir'>PDF indir</a></div></article>"
    return ("<h2>Bu haftanın broşürleri</h2><div class='bg_'>" + "".join(map(kart, Y)) + "</div>" if Y else "") + ("<h2>Geçmiş broşürler</h2><p class='alt_'>Süresi dolan broşürler silinmez, burada durur.</p><div class='bg_ esk'>" + "".join(map(kart, G)) + "</div>" if G else "") + """<p class='kucuk'>Broşürler her gün kontrol edilir, yenisi çıkınca arşive eklenir. Hakları firmalarına aittir. Kendi broşürünün kaldırılmasını isteyen firma <a href='/iletisim/'>bize yazabilir</a>.</p>
<script>document.querySelectorAll('.bg_ article').forEach(function(k){var a=k.querySelector('.kp');function ac(e){e.preventDefault();var d=document.createElement('dialog'),n=+a.dataset.s,y=a.href.replace(/[^/]+$/,''),l;d.className='oku';d.innerHTML='<div><b></b><a class="btn ac_">İndir</a><button class="btn" type="button" autofocus>Kapat</button></div><div class="sfl"></div>';d.querySelector('b').textContent=a.dataset.ad;d.querySelector('a').href=a.href;l=d.querySelector('.sfl');for(var i=1;i<=n;i++){var g=new Image;g.loading=i>2?'lazy':'eager';g.alt='Sayfa '+i;g.width=1060;g.height=1500;g.src=y+'s'+(i<10?'0':'')+i+'.webp';l.append(g)}d.querySelector('button').onclick=function(){d.close()};d.onclose=function(){d.remove()};document.body.append(d);d.showModal()}a.onclick=ac;k.querySelector('button').onclick=ac;if(location.hash==='#'+a.dataset.br){history.replaceState(0,'',location.pathname);ac({preventDefault:function(){}})}})</script>"""
def serit(E):
    """Ana sayfa: güncel broşürlerin kapakları"""
    Y = arsiv()[0]
    if len(Y) < 3: return ""
    sec = []; [sec.append(x) for x in Y if sum(y["m"] == x["m"] for y in sec) < 3]
    return "<h2>Bu haftanın broşürleri</h2><p class='alt_'>Kapağa bas, sayfalarını oku ya da PDF'yi indir.</p><div class='bsr'>" + "".join(f"<a href='/kataloglar/#{x['id']}'><img src='/assets/brosur/{x['id']}.webp' alt='{E(x['m'])} {E(x['ad'])} broşürü' loading='lazy' width='240' height='320'><b>{E(x['m'])}</b><small>{E(x['t'] or x['ad'])}</small></a>" for x in sec[:6]) + "</div><a class='hep' href='/kataloglar/'>Bütün broşürler</a>"

def uret(D, page, slug, tr_date):
    E = html.escape
    gr = []
    var = {x["m"] for L in arsiv() for x in L}
    for f in FIRMA:
        if f[1] not in var and f[0] not in gr: gr.append(f[0])
    b = (CSS + f"<h1>Aktüel kataloglar</h1><p class='lead'>Market broşürleri tek sayfada. Kapağa bas, burada oku ya da PDF'sini indir.</p>" + brosurler(E, tr_date) + "<h2>PDF yayımlamayan firmalar</h2><p class='alt_'>Bunların kataloğu yalnızca kendi sitelerinde açılıyor.</p>"
         + '<div class="cip" style="margin-top:28px">' + "".join(f'<a href="#{slug(g)}">{E(g)}</a>' for g in gr) + "</div>")
    for g in gr:
        b += f'<h3 id="{slug(g)}">{E(g)}</h3><div class="kt">' + "".join(
            f'<article class="kk" id="{slug(a)}"><h3>{E(a)}</h3><p>{E(t)}</p><a class="btn" href="{E(u)}" target="_blank" rel="noopener" aria-label="{E(a)} kataloğunu aç (yeni sekme)">Kataloğu aç</a></article>'
            for x, a, t, u in FIRMA if x == g and a not in var) + "</div>"
    b += ("<h2>Katalog fiyatı gerçekten ucuz mu?</h2><p>Katalogda yer alması bir ürünün en ucuz fiyatta olduğu anlamına gelmez. Almadan önce üç şeye bak:</p>"
          "<ol><li>Aynı ürün başka markette kaça? <a href='/fiyatlar/'>Fiyat aramada</a> marketleri yan yana görebilirsin.</li>"
          "<li>Kampanyadan önce kaçtı? Aynı sayfada tarih seçerek eski fiyatına bakabilirsin.</li>"
          "<li>Kilo ya da litre fiyatı ne? <a href='/yazilar/buyuk-paket-ucuz-mu/'>Büyük paket her zaman ucuz değil</a>.</li></ol>"
          "<p>Kampanya koşulları, stok ve geçerli şubeler firmaya aittir. Enflasyonmetre'nin bu firmalarla ortaklığı yoktur.</p>")
    url = page("/kataloglar/", "Aktüel broşürler: Şok, Hakmar, Watsons PDF",
               "Şok, Hakmar Express ve Watsons'ın güncel broşürlerini sayfa sayfa oku, PDF olarak indir. Geçmiş broşürler de arşivde duruyor.", b, reklam=False)
    for s in ESKI:
        d = {s: s}.get(s) if any(slug(f[1]) == s for f in FIRMA) else ""
        hedef = "/kataloglar/" + (f"#{d}" if d else "")
        os.makedirs(f"kataloglar/{s}", exist_ok=True)
        open(f"kataloglar/{s}/index.html", "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><title>Yönlendiriliyor</title><meta name="robots" content="noindex"><link rel="canonical" href="https://enflasyonmetre.online/kataloglar/"><meta http-equiv="refresh" content="0;url={hedef}"><a href="{hedef}">Aktüel kataloglar</a></html>')
    return [url]
