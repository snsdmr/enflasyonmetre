"""Aktüel katalog arşivi: marketlerin broşür görselleri ve kampanya fiyatları, tarih tarih saklanır."""
import json, os, html, re
from collections import defaultdict

ARSIV = "aktuel_arsiv.json"
CSS = """<style>
.kt{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin:18px 0}
.kk{background:#fff;border:2px solid #14161f;border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:10px}
.kk h2{margin:0;font-size:1.3rem}.kk .tr{color:#5b6170;font-size:14px;font-weight:600}
.kg{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.kg a{display:block;aspect-ratio:3/4;border-radius:8px;overflow:hidden;background:#f1f2f6;border:1px solid #dfe2ea}
.kg img{width:100%;height:100%;object-fit:cover;display:block}
.kg.b{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.ku{list-style:none;margin:0;padding:0;font-size:14.5px}.ku li{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px solid #eceef3}
.ku b{white-space:nowrap}.kk .btn{align-self:flex-start;font-size:15px;padding:9px 18px;min-height:0}
.kd{margin:26px 0 8px;padding-top:14px;border-top:2px solid #14161f}.kn{background:#fff6cf;border-radius:12px;padding:12px 16px;font-weight:600}
.kf{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.kf a{border:2px solid #14161f;border-radius:99px;padding:6px 14px;font-weight:700;text-decoration:none;color:#14161f;background:#fff}
</style>"""

def _gorsel_mi(u):
    l = u.lower()
    return u.startswith("http") and not re.search(r"logo|icon|ikon|\.svg|sprite|favicon|avatar|social|payment|app-?store|google-?play", l)

def _birlestir(yeni):
    A = json.load(open(ARSIV, encoding="utf-8")) if os.path.exists(ARSIV) else []
    gor = {(r[0], r[1], r[2], r[3], r[5]) for r in A}
    for r in yeni:
        if len(r) < 6 or r[2] not in ("görsel", "ürün"): continue
        if r[2] == "görsel" and not _gorsel_mi(r[5]): continue
        k = (r[0], r[1], r[2], r[3], r[5])
        if k not in gor: gor.add(k); A.append(r[:6])
    A.sort(key=lambda r: (r[0], r[1]))
    json.dump(A, open(ARSIV, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return A

def _tl(p):
    return ("{:,.2f}".format(p).replace(",", "X").replace(".", ",").replace("X", ".") + " TL") if isinstance(p, (int, float)) and p else ""

def _galeri(gs, n, buyuk=False):
    return f'<div class="kg{" b" if buyuk else ""}">' + "".join(
        f'<a href="{html.escape(g[5])}" target="_blank" rel="noopener nofollow"><img src="{html.escape(g[5])}" alt="{html.escape(g[3] or g[1] + " aktüel ürün")}" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()"></a>' for g in gs[:n]) + "</div>"

def _urunler(us, n):
    return '<ul class="ku">' + "".join(f"<li><span>{html.escape(u[3])}</span><b>{_tl(u[4])}</b></li>" for u in us[:n]) + "</ul>"

def uret(D, page, slug, tr_date):
    import functools
    page = functools.partial(page, zayif=True)   # broşürler marketlere ait: Google'a ve reklama kapalı
    A = _birlestir(D.get("aktuel") or [])
    urls = []
    if not A:
        urls.append(page("/kataloglar/", "Aktüel kataloglar | Enflasyonmetre", "Marketlerin aktüel katalog ve broşürleri günlük olarak arşivlenir.",
            CSS + "<h1>Aktüel kataloglar</h1><p class='kn'>Katalog arşivi yeni başladı. Marketlerin broşürleri her gün toplanıyor, ilk kataloglar yakında burada.</p>"))
        return urls
    M = defaultdict(lambda: defaultdict(list))
    for r in A: M["Diğer kataloglar" if r[1].startswith("Kataloglar") else r[1]][r[0]].append(r)
    kart, sira = [], sorted(M, key=lambda m: max(M[m]), reverse=True)
    for m in sira:
        son = max(M[m]); rs = M[m][son]
        gs = [r for r in rs if r[2] == "görsel"]; us = [r for r in rs if r[2] == "ürün"]
        ms = slug(m)
        kart.append(f'<article class="kk"><h2>{html.escape(m)}</h2><div class="tr">Son katalog: {tr_date(son)} · {len(M[m])} tarihli arşiv</div>'
                    + (_galeri(gs, 6) if gs else "") + (_urunler(us, 8) if us else "")
                    + f'<a class="btn" href="/kataloglar/{ms}/">{html.escape(m)} kataloğunu aç</a></article>')
        # market sayfası: tarih tarih arşiv
        gov = []
        for t in sorted(M[m], reverse=True):
            g2 = [r for r in M[m][t] if r[2] == "görsel"]; u2 = [r for r in M[m][t] if r[2] == "ürün"]
            gov.append(f'<h2 class="kd" id="t{t}">{tr_date(t)}</h2>' + (_galeri(g2, 60, True) if g2 else "") + (_urunler(u2, 300) if u2 else ""))
        tarihler = '<div class="kf">' + "".join(f'<a href="#t{t}">{tr_date(t)}</a>' for t in sorted(M[m], reverse=True)[:30]) + "</div>"
        urls.append(page(f"/kataloglar/{ms}/", f"{m} aktüel katalog ve broşür arşivi | Enflasyonmetre",
            f"{m} aktüel ürünleri, broşürleri ve kampanya fiyatları. Son katalog {tr_date(son)}; geçmiş kataloglar tarih tarih arşivde.",
            CSS + f"<h1>{html.escape(m)} aktüel katalog</h1><p>{html.escape(m)} kampanya ve broşür sayfasından her gün kopyalanan görseller ve fiyatlar. Görsele tıklayınca büyük hâli açılır.</p>"
            + tarihler + "".join(gov) + '<p class="kn">Görseller ve fiyatlar marketlerin kendi sayfalarından alınır; güncel kampanya koşulları için marketin sitesine bak.</p>',
            crumbs=(("Aktüel kataloglar", "/kataloglar/"),)))
    gun = sorted({r[0] for r in A})
    govde = (CSS + "<h1>Aktüel kataloglar</h1>"
        f"<p>BİM, A101, Şok, Migros, CarrefourSA, Hakmar, File ve diğer marketlerin aktüel katalog ve broşürlerini her gün topluyoruz. Değişen kataloglar tarihiyle arşive giriyor; böylece hangi gün hangi markette ne kampanya olduğunu geriye dönük görebilirsin. Arşiv {tr_date(gun[0])} tarihinden beri tutuluyor.</p>"
        '<div class="kf">' + "".join(f'<a href="/kataloglar/{slug(m)}/">{html.escape(m)}</a>' for m in sira) + "</div>"
        + '<div class="kt">' + "".join(kart) + "</div>")
    urls.insert(0, page("/kataloglar/", "Aktüel kataloglar ve broşür arşivi | Enflasyonmetre",
        "BİM, A101, Şok, Migros ve diğer marketlerin aktüel katalog ve broşürleri. Her gün güncellenen, tarih tarih saklanan katalog arşivi.", govde))
    return urls
