#!/usr/bin/env python3
"""data.json'dan statik, SEO uyumlu sayfalar üretir. GitHub Actions her gün çalıştırır."""
import json, os, re, html, shutil
from collections import defaultdict

SITE = "https://enflasyonmetre.online"
D = json.load(open("data.json", encoding="utf-8"))
M = D["meta"]
LAST = M["last"]
GROUPS = M["groups"]
ITEM_GROUP = M["itemGroup"]
E = html.escape

def slug(s):
    s = s.lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def fmt(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def pct(c):
    cls = "up" if c > 0 else ("down" if c < 0 else "")
    return f'<span class="{cls}">{"+" if c > 0 else ""}%{fmt(c)}</span>'

def tr_date(s):
    y, m, d = s.split("-")
    ay = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"][int(m)-1]
    return f"{int(d)} {ay} {y}"

# endeks serileri
series = defaultdict(list)
for r in D["indices"]:
    series[(r["t"], r["n"])].append(r)
for k in series:
    series[k].sort(key=lambda r: r["d"])

def latest(t, n):
    s = series.get((t, n))
    return s[-1] if s else None

SNIP = open("snippet.html", encoding="utf-8").read() if os.path.exists("snippet.html") else ""

def page(path, title, desc, body, crumbs=()):
    url = SITE + path
    bc = " / ".join([f'<a href="{u}">{E(t)}</a>' for t, u in crumbs] + [E(title.split(" | ")[0])])
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": url, "dateModified": LAST, "inLanguage": "tr",
          "isPartOf": {"@type": "WebSite", "name": "Enflasyonmetre", "url": SITE + "/"}, "author": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}}
    out = f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{SNIP}</head><body>
<header><a class="logo" href="/"><img src="/assets/logo.svg" alt="" width="26" height="26">Enflasyonmetre</a><nav><a href="/">Canlı panel</a><a href="/urunler/">Ürünler</a><a href="/gruplar/">Gruplar</a><a href="/sosyal/">Sosyal gruplar</a><a href="/iletisim/">İletişim</a></nav></header>
<main><div class="bc">{bc}</div>{body}
<p class="foot">Son güncelleme: {tr_date(LAST)}. Endeks bazı: {tr_date(M["base"])} = 100. Veriler her gün 22:00'de otomatik toplanır.<br>Bu site <a href="https://sinandemir.net/" rel="author">Sinan Demir</a> tarafından yapıldı · <a href="https://sinandemir.net/">sinandemir.net</a></p></main>
</body></html>"""
    p = "." + path
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(out)
    return url

def hist_table(s):
    rows = "".join(f"<tr><td>{tr_date(r['d'])}</td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for r in reversed(s[-30:]))
    return f'<h2>Endeks geçmişi</h2><table><tr><th>Tarih</th><th>Endeks</th><th>Günlük değişim</th></tr>{rows}</table>'

for d in ["urun", "grup", "sosyal", "urunler", "gruplar"]:
    shutil.rmtree(d, ignore_errors=True)

urls = [SITE + "/"]
gen = latest("genel", "Web TÜFE (genel)")
prods = defaultdict(list)
for p in D["products"]:
    prods[p["i"]].append(p)

# ürün sayfaları
item_links = defaultdict(list)
for item, g in sorted(ITEM_GROUP.items()):
    r = latest("kalem", item)
    if not r:
        continue
    s = series[("kalem", item)]
    ps = sorted(prods.get(item, []), key=lambda p: p.get("u") or 0)
    rows = "".join(
        f"<tr><td>{E(p.get('n',''))}</td><td>{E(p.get('m','') or '')}</td><td>{E(p.get('city','') or '')}</td>"
        f"<td>{fmt(p['p'])} TL</td><td>{fmt(p['u']) + ' TL/' + E(p.get('un','')) if p.get('u') else '-'}</td></tr>"
        for p in ps[:60] if p.get("p"))
    cheapest = ps[0] if ps and ps[0].get("u") else None
    gname = GROUPS.get(g, "")
    summary = (f"<p class='lead'>{E(item)} fiyat endeksi {tr_date(r['d'])} itibarıyla <b>{fmt(r['v'])}</b>. "
               f"Günlük değişim {pct(r['c'])}. Bu kalem <a href='/grup/{slug(gname)}/'>{E(gname)}</a> grubunda yer alıyor.")
    if cheapest:
        summary += f" Takip edilen {len(ps)} ürün arasında birim fiyatı en düşük olanı {E(cheapest['n'])} ({E(cheapest.get('m') or '')}): {fmt(cheapest['u'])} TL/{E(cheapest.get('un',''))}."
    summary += "</p>"
    body = f"<h1>{E(item)} fiyatı ve enflasyonu</h1>{summary}"
    if rows:
        body += f"<h2>Güncel {E(item.lower())} fiyatları</h2><table><tr><th>Ürün</th><th>Market</th><th>Şehir</th><th>Fiyat</th><th>Birim fiyat</th></tr>{rows}</table>"
    body += hist_table(s)
    path = f"/urun/{slug(item)}/"
    urls.append(page(path, f"{item} fiyatı ve enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{item} güncel fiyatları ve günlük fiyat endeksi. {tr_date(LAST)} itibarıyla endeks {fmt(r['v'])}, günlük değişim %{fmt(r['c'])}.",
                     body, [("Ürünler", "/urunler/")]))
    item_links[g].append((item, path, r))

# grup sayfaları
group_rows = []
for code, gname in sorted(GROUPS.items()):
    r = latest("grup", f"{code} {gname}")
    items = item_links.get(code, [])
    if not r and not items:
        continue
    li = "".join(f"<tr><td><a href='{p}'>{E(n)}</a></td><td>{fmt(x['v'])}</td><td>{pct(x['c'])}</td></tr>" for n, p, x in items)
    body = f"<h1>{E(gname)} enflasyonu</h1>"
    if r:
        body += f"<p class='lead'>{E(gname)} grubu endeksi {tr_date(r['d'])} itibarıyla <b>{fmt(r['v'])}</b>, günlük değişim {pct(r['c'])}.</p>"
    if li:
        body += f"<h2>Gruptaki kalemler</h2><table><tr><th>Kalem</th><th>Endeks</th><th>Günlük</th></tr>{li}</table>"
    if r:
        body += hist_table(series[("grup", f"{code} {gname}")])
    path = f"/grup/{slug(gname)}/"
    urls.append(page(path, f"{gname} enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{gname} grubunda günlük fiyat endeksi ve kalem bazında fiyat değişimleri.", body, [("Gruplar", "/gruplar/")]))
    group_rows.append((gname, path, r))

# sosyal grup sayfaları
soc_rows = []
for (t, n), s in sorted(series.items()):
    if t != "sosyal":
        continue
    r = s[-1]
    body = (f"<h1>{E(n)} enflasyonu</h1><p class='lead'>{E(n)} için hesaplanan sepet endeksi {tr_date(r['d'])} itibarıyla "
            f"<b>{fmt(r['v'])}</b>, günlük değişim {pct(r['c'])}. Bu endeks, bu grubun harcama ağırlıklarıyla hesaplanır.</p>" + hist_table(s))
    path = f"/sosyal/{slug(n)}/"
    urls.append(page(path, f"{n} enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{n} için kişisel enflasyon: harcama sepetine göre günlük fiyat endeksi.", body, [("Sosyal gruplar", "/sosyal/")]))
    soc_rows.append((n, path, r))

def listing(path, title, desc, rows, crumbs=()):
    t = "".join(f"<tr><td><a href='{p}'>{E(n)}</a></td><td>{fmt(r['v']) if r else '-'}</td><td>{pct(r['c']) if r else '-'}</td></tr>" for n, p, r in rows)
    urls.append(page(path, title, desc, f"<h1>{E(title.split(' | ')[0])}</h1><table><tr><th>Ad</th><th>Endeks</th><th>Günlük</th></tr>{t}</table>", crumbs))

all_items = sorted([x for v in item_links.values() for x in v], key=lambda x: x[0])
listing("/urunler/", "Ürün bazında enflasyon | Enflasyonmetre", "Takip edilen tüm ürünlerin günlük fiyat endeksleri.", all_items)
listing("/gruplar/", "Harcama gruplarına göre enflasyon | Enflasyonmetre", "TÜFE harcama gruplarına göre günlük enflasyon.", group_rows)
listing("/sosyal/", "Sosyal gruplara göre enflasyon | Enflasyonmetre", "Emekli, öğrenci, beyaz yaka gibi gruplar için kişisel enflasyon.", soc_rows)

# iletişim sayfası
RELAY = open("relay.txt").read().strip() if os.path.exists("relay.txt") else ""
form = f"""<h1>İletişim</h1><p class='lead'>Soru, öneri veya hata bildirimi için yazabilirsin. Mesajın doğrudan bana ulaşır.</p>
<form id="cf" class="cf"><label>Adın<input name="name" maxlength="100"></label><label>E-posta adresin<input name="email" type="email" maxlength="200"></label>
<label>Mesajın<textarea name="message" rows="6" required minlength="2" maxlength="5000"></textarea></label>
<input name="hp" class="hp" tabindex="-1" autocomplete="off"><button type="submit">Gönder</button><p id="cfok"></p></form>
<script>document.getElementById('cf').addEventListener('submit',function(e){{e.preventDefault();var f=e.target,d=new URLSearchParams(new FormData(f));d.append('s','enflasyonmetre.online');
var o=document.getElementById('cfok');o.textContent='Gönderiliyor...';fetch('{RELAY}',{{method:'POST',mode:'no-cors',body:d}}).then(function(){{f.reset();o.textContent='Teşekkürler, mesajın ulaştı.';}}).catch(function(){{o.textContent='Gönderilemedi, lütfen tekrar dene.';}});}});</script>"""
urls.append(page("/iletisim/", "İletişim | Enflasyonmetre", "Enflasyonmetre ile iletişime geç: soru, öneri ve hata bildirimi.", form))

# ana sayfadaki statik özet (panelin altında)
summary = (f"<section class='static'><h1>Enflasyonmetre: Türkiye için bağımsız günlük enflasyon endeksi</h1>"
           f"<p>{tr_date(LAST)} itibarıyla genel endeks <b>{fmt(gen['v'])}</b>, günlük değişim {pct(gen['c'])}. "
           f"Market, akaryakıt, enerji, kira, ulaşım ve daha birçok kalemin fiyatı her gün otomatik olarak toplanıyor.</p>"
           f"<p><a href='/urunler/'>Ürün bazında enflasyon</a> · <a href='/gruplar/'>Harcama grupları</a> · <a href='/sosyal/'>Sosyal gruplar</a> · <a href='/iletisim/'>İletişim</a></p><p style='font-size:13px;color:#8b949e'>Bu site <a href='https://sinandemir.net/' rel='author'>Sinan Demir</a> tarafından yapıldı · <a href='https://sinandemir.net/'>sinandemir.net</a></p></section>")
idx = open("index.html", encoding="utf-8").read()
idx = re.sub(r"\n*<!--OZET-->.*?<!--/OZET-->", "", idx, flags=re.S)
idx = idx.replace("</body>", f"<!--OZET-->{summary}<!--/OZET-->\n</body>", 1)
open("index.html", "w", encoding="utf-8").write(idx)

sm = "".join(f"<url><loc>{u}</loc><lastmod>{LAST}</lastmod></url>" for u in urls)
open("sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(urls), "sayfa")
