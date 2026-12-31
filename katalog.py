"""Aktüel katalog rehberi: her firmanın kendi yayınladığı güncel kataloğuna bağlantı verir.
Katalog görseli ya da fiyatı kopyalanmaz, saklanmaz; broşürlerin hakları firmalara aittir."""
import datetime, html, json, os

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
.br_{border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin:12px 0;display:flex;flex-wrap:wrap;gap:12px 28px;align-items:center;justify-content:space-between}.br_ h3{margin:0;font-size:19px}.br_ p{margin:2px 0 0;color:var(--mut)}.br_ div+div{display:flex;flex-wrap:wrap;gap:10px}
.on_{border:0;border-radius:12px;padding:0;width:min(1100px,calc(100vw - 32px));height:min(920px,calc(100dvh - 32px));max-width:none;max-height:none;overflow:hidden}.on_::backdrop{background:#00000080}.on_ div{display:flex;align-items:center;gap:14px;padding:10px 14px 10px 22px;border-bottom:1px solid var(--line)}.on_ b{flex:1;font-size:18px}.on_ iframe{border:0;width:100%;height:calc(100% - 66px);display:block}
</style>"""

def brosurler(D, E):
    """Marketin PDF olarak yayımladığı broşür: önizleme ve indirme marketin kendi dosyasından."""
    if not os.path.exists("veri/brosur.json"): return ""
    z = json.load(open("veri/brosur.json", encoding="utf-8")); bugun = datetime.datetime.now(datetime.timezone.utc).date()
    if (bugun - datetime.date.fromisoformat(z["d"])).days > 8: return ""      # eski broşür gösterilmez
    return ("<h2>PDF broşürler</h2><p class='alt_'>Marketin kendi yayımladığı dosyalar. Burada önizle ya da indir.</p>" + "".join(
        f"<div class='br_'><div><h3>{E(m)}: {E(ad)}</h3><p>{E(t)}</p></div><div><a class='btn' data-pdf='{E(m)}: {E(ad)}' href='{E(u)}' target='_blank' rel='noopener'>Önizle</a><a class='btn ac_' href='{E(u)}' target='_blank' rel='noopener' download>PDF'yi indir</a></div></div>" for m, ad, t, u in z["b"])
        + """<script>document.querySelectorAll('[data-pdf]').forEach(function(a){a.onclick=function(e){if(!navigator.pdfViewerEnabled||innerWidth<700)return;e.preventDefault();var d=document.createElement('dialog');d.className='on_';d.innerHTML='<div><b></b><a class="btn ac_" target="_blank" rel="noopener">PDF&#39;yi indir</a><button class="btn" type="button">Kapat</button></div><iframe title="Broşür önizleme"></iframe>';d.querySelector('b').textContent=a.dataset.pdf;d.querySelector('a').href=d.querySelector('iframe').src=a.href;d.querySelector('button').onclick=function(){d.close()};d.onclick=function(x){if(x.target===d)d.close()};d.onclose=function(){d.remove()};document.body.append(d);d.showModal()}})</script>""")

def uret(D, page, slug, tr_date):
    E = html.escape
    gr = []
    for f in FIRMA:
        if f[0] not in gr: gr.append(f[0])
    b = (CSS + f"<h1>Aktüel kataloglar</h1><p class='lead'>{len(FIRMA)} firmanın katalog sayfası tek yerde. Düğme firmanın kendi sitesini açar, yani firma yeni kataloğu yayınladığında sen de onu görürsün.</p>" + brosurler(D, E)
         + '<div class="cip" style="margin-top:28px">' + "".join(f'<a href="#{slug(g)}">{E(g)}</a>' for g in gr) + "</div>")
    for g in gr:
        b += f'<h2 id="{slug(g)}">{E(g)}</h2><div class="kt">' + "".join(
            f'<article class="kk" id="{slug(a)}"><h3>{E(a)}</h3><p>{E(t)}</p><a class="btn" href="{E(u)}" target="_blank" rel="noopener" aria-label="{E(a)} kataloğunu aç (yeni sekme)">Kataloğu aç</a></article>'
            for x, a, t, u in FIRMA if x == g) + "</div>"
    b += ("<h2>Katalog fiyatı gerçekten ucuz mu?</h2><p>Katalogda yer alması bir ürünün en ucuz fiyatta olduğu anlamına gelmez. Almadan önce üç şeye bak:</p>"
          "<ol><li>Aynı ürün başka markette kaça? <a href='/fiyatlar/'>Fiyat aramada</a> marketleri yan yana görebilirsin.</li>"
          "<li>Kampanyadan önce kaçtı? Aynı sayfada tarih seçerek eski fiyatına bakabilirsin.</li>"
          "<li>Kilo ya da litre fiyatı ne? <a href='/yazilar/buyuk-paket-ucuz-mu/'>Büyük paket her zaman ucuz değil</a>.</li></ol>"
          "<p>Kampanya koşulları, stok ve geçerli şubeler firmaya aittir. Enflasyonmetre'nin bu firmalarla ortaklığı yoktur.</p>")
    url = page("/kataloglar/", "Aktüel kataloglar: BİM, A101, Şok ve diğerleri | Enflasyonmetre",
               "BİM, A101, Şok, Migros, CarrefourSA ve daha fazlası: 19 firmanın güncel aktüel kataloğuna tek sayfadan ulaş.".replace("19", str(len(FIRMA))), b, reklam=False)
    for s in ESKI:
        d = {s: s}.get(s) if any(slug(f[1]) == s for f in FIRMA) else ""
        hedef = "/kataloglar/" + (f"#{d}" if d else "")
        os.makedirs(f"kataloglar/{s}", exist_ok=True)
        open(f"kataloglar/{s}/index.html", "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><title>Yönlendiriliyor</title><meta name="robots" content="noindex"><link rel="canonical" href="https://enflasyonmetre.online/kataloglar/"><meta http-equiv="refresh" content="0;url={hedef}"><a href="{hedef}">Aktüel kataloglar</a></html>')
    return [url]
