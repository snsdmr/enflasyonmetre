"""Aktüel katalog rehberi: her firmanın kendi yayınladığı güncel kataloğuna bağlantı verir.
Katalog görseli ya da fiyatı kopyalanmaz, saklanmaz; broşürlerin hakları firmalara aittir."""
import html, os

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
.kt{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(270px,100%),1fr));gap:16px;margin:16px 0}
.kk{background:#fff;border:2px solid #14161f;border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:8px}
.kk h3{margin:0;font-size:1.25rem}.kk p{margin:0;flex:1;font-size:15px}.kk .btn{align-self:flex-start;font-size:15px;padding:10px 18px;min-height:44px}
.kf{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}.kf a{border:2px solid #14161f;border-radius:99px;padding:8px 14px;font-weight:700;text-decoration:none;color:#14161f;background:#fff}
</style>"""

def uret(D, page, slug, tr_date):
    E = html.escape
    gr = []
    for f in FIRMA:
        if f[0] not in gr: gr.append(f[0])
    b = (CSS + f"<h1>Aktüel kataloglar</h1><p class='lead'>{len(FIRMA)} firmanın katalog sayfası tek yerde. Düğme firmanın kendi sitesini açar, yani firma yeni kataloğu yayınladığında sen de onu görürsün.</p>"
         + '<div class="kf">' + "".join(f'<a href="#{slug(g)}">{E(g)}</a>' for g in gr) + "</div>")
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
