"""Basın ve veri sayfası: alıntılanabilir güncel rakamlar. Her üretimde kendini yeniler."""
import json, math, html, resmi, akaryakit
E = html.escape
def uret(page, tr_date, LAST, fmt, M, gen, FG, fr):
    yuz = lambda x: ("-" if x < -.004 else "") + "%" + fmt(abs(x))
    bas, bit, uyg, aylar, kesin = resmi.donem(); T = resmi.T
    zam = (math.prod(1 + T[k][1] / 100 for k in aylar) - 1) * 100
    A = json.load(open("tufe_gida.json", encoding="utf-8"))["aylik"]
    gida = (math.prod(1 + A[k] / 100 for k in aylar) - 1) * 100 if all(k in A for k in aylar) else None
    don = f"{resmi.ad(aylar[0])} - {resmi.ad(aylar[-1])}" if len(aylar) > 1 else resmi.ad(aylar[0])
    O = []
    s = f"{resmi.ad(uyg)} SSK ve Bağ-Kur emeklisi zammı " + (f"{yuz(zam)} olarak kesinleşti." if kesin else f"şimdilik {yuz(zam)}. Kesin oran {resmi.gunyaz(resmi.aciklama(bit))} günü belli olacak.")
    if gida is not None: s += f" Aynı aylarda ({don}) TÜİK gıda enflasyonu birikimli {yuz(gida)} oldu" + (", yani gıda bu dönemde zamdan daha az arttı." if gida < zam - .05 else ", yani gıda bu dönemde zamdan daha çok arttı." if gida > zam + .05 else ".")
    O.append(("Emekli zammı ve gıda", s, "/emekli-zammi/"))
    f = gen["v"] - 100
    O.append(("Günlük fiyat endeksi", f"Enflasyonmetre genel endeksi {tr_date(M['base'])} gününden {tr_date(gen['d'])} gününe kadar {yuz(abs(f))} {'arttı' if f > 0 else 'azaldı'}. Endeks resmi istatistik değildir; market fiyatları İstanbul'daki şubelerden toplanır.", "/metodoloji/"))
    if FG and fr:
        ad = "İstanbul Avrupa"; r = next((x for x in fr if x["ad"] == ad), None)
        if r:
            t = f"{ad} için benzin {fmt(r['b'])} TL, motorin {fmt(r['m'])} TL."
            for k, y in akaryakit.YAKIT[:2]:
                h = FG["p"].get(ad, {}).get(k, [])
                if len(h) > 1 and abs(h[-1][1] - h[0][1]) > .004: t += f" {y} {tr_date(FG['ilk'])} gününden bu yana litrede {fmt(abs(h[-1][1] - h[0][1]))} TL {'arttı' if h[-1][1] > h[0][1] else 'azaldı'}."
            lo, hi = min(fr, key=lambda x: x["b"]), max(fr, key=lambda x: x["b"])
            t += f" En ucuz ve en pahalı il arasındaki fark litrede {fmt(hi['b'] - lo['b'])} TL."
            O.append(("Akaryakıt", t, "/akaryakit/"))
    S = resmi.SON
    O.append(("Resmi enflasyon", f"TÜİK'e göre {resmi.adda(S)} tüketici enflasyonu aylık {yuz(T[S][1])}, yıllık {yuz(T[S][0])}. Kira artış tavanı {resmi.ad(resmi.kay(S, 1))} için {yuz(resmi.kira(S))}.", "/enflasyon-orani/"))
    g = f"<h1>Basın ve veri</h1><p class='lead'>Haberde, yazıda ya da araştırmada kullanabileceğin güncel rakamlar. Sayfa her gün kendini yeniler.</p><h2>Bugünün rakamları</h2><p>Güncelleme: {tr_date(LAST)}</p>"
    g += "".join(f"<h3>{E(b)}</h3><p>{E(m)} <a href='{u}'>Ayrıntı ve hesap</a></p>" for b, m, u in O)
    g += f"""<h2>Nasıl kaynak gösterilir?</h2><p>Kısa biçim: <b>Kaynak: Enflasyonmetre (enflasyonmetre.online), {tr_date(LAST)}</b>. İnternette yayımlıyorsan ilgili sayfaya bağlantı vermen yeterli. TÜİK oranlarında asıl kaynak TÜİK'tir, onu da belirt.</p>
<h2>Neleri ölçüyoruz, neleri ölçmüyoruz?</h2><p>Endeks {tr_date(M['base'])} tarihinde başladı, bu yüzden henüz yıllık karşılaştırma yapmaz. Market fiyatları İstanbul Kadıköy çevresindeki şubelerdendir ve bütün Türkiye'yi temsil etmez. Akaryakıt fiyatları il ildir. Hesabın ayrıntısı <a href='/metodoloji/'>metodoloji sayfasında</a>.</p>
<h2>Veri talebi ve sorular</h2><p>Belirli bir ürün, market ya da il için rakam gerekiyorsa <a href='/iletisim/'>iletişim formundan yaz</a>. Siteyi <a href='https://sinandemir.net/' rel='author'>Sinan Demir</a> hazırlıyor.</p>"""
    return page("/basin/", "Basın ve veri: güncel fiyat ve enflasyon rakamları | Enflasyonmetre", "Gazeteciler ve araştırmacılar için kaynak gösterilebilir güncel rakamlar: emekli zammı, gıda, akaryakıt ve günlük fiyat endeksi.", g)
