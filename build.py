#!/usr/bin/env python3
"""data.json'dan statik, SEO uyumlu sayfalar üretir. GitHub Actions her gün çalıştırır."""
import json, os, re, html, shutil
SAAT = "10.00"   # günlük toplama saati: sitedeki bütün metinler buradan okur
import fiyat_gecmisi, akaryakit
from collections import defaultdict
from gecmis import satirlar
from tasarim import PIC, GRUP_PIC, FILE, SEPET_PIC, FONT, nav, ust

SITE = "https://enflasyonmetre.online"
PANEL = "https://script.google.com/macros/s/AKfycbwtE1Wdswao6Ocg3sVyHgCO_P4V5uXCJA--wT22V-QGX3hn8cM_am4tcvEFZjuiKzIf-Q/exec"
D = json.load(open("data.json", encoding="utf-8"))
# dış kaynaklı ürün fotoğrafı kullanılmaz: adresleri yayınlanan veriden de çıkar, yerlerine kendi çizimlerimiz gelir (ikon.py)
import ikon
_deg = [x.pop("img") for k in ("products", "compare") for x in D.get(k) or [] if "img" in x]
for x in D["products"]:
    if "marketfiyati" in str(x.get("url", "")): x["url"] = ""; x["src"] = "Kamuya açık market fiyatı verisi"; _deg.append(1)
if _deg:
    json.dump(D, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
_dosya = ikon.dosya
ikon.dosya = lambda: re.sub(r'(<path d="M0 0h64v64H0z" fill=")[^"]+', r"\1#f3f3f5", _dosya())
os.makedirs("assets", exist_ok=True); open("assets/ikon.svg", "w", encoding="utf-8").write(ikon.dosya())
import hashlib
IKV = hashlib.md5(ikon.dosya().encode()).hexdigest()[:8]
M = D["meta"]
LAST = M["last"]
import zincir
import katalog
EK = zincir.ekle(D, LAST)   # kendi topladığımız zincirler (yalnız güncelse)
GROUPS = M["groups"]
ITEM_GROUP = M["itemGroup"]
E = html.escape

import glob as _glob
_DAY = [(a, y) for a, y, k in (("Beyaz eşya fiyatları", "/beyaz-esya-fiyatlari/", "beyaz"), ("Mobilya fiyatları", "/mobilya-fiyatlari/", "mobilya")) if _glob.glob(f"veri/{k}-*.json")]   # verisi gelmeden bağlantısı çıkmaz
def slug(s):
    s = s.replace("İ", "i").replace("I", "ı").lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def tl_lower(x): return x.replace("I", "ı").replace("İ", "i").lower()

TAZE = set("Limon|Salatalık|Havuç|Portakal|Mandalina|Greyfurt|Ananas|Kivi|Nar|Ispanak|Taze meyve|Patlıcan|Antep fıstığı|Domates|Badem".split("|"))
HAYVAN = {"Kedi maması", "Köpek maması", "Kedi kumu", "Evcil hayvan", "Kuş yemi"}
def fmt(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def yz(c, d=2):
    """Tek biçim: +%1,20 / -%0,09 / %0,00"""
    return ("+" if c > 0 else "-" if c < 0 else "") + "%" + fmt(abs(c), d)
def deg(c): return "değişmedi" if abs(c) < .005 else f"%{fmt(abs(c))} " + ("arttı" if c > 0 else "düştü")
def pct(c):
    cls = "up" if c > 0 else ("down" if c < 0 else "")
    return f'<span class="{cls}">{yz(c)}</span>'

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

# fiyat asistanı düğmesi: kod ve veri ancak düğmeye basınca iner
RELAY_SOR = open("relay_fis.txt").read().strip() if os.path.exists("relay_fis.txt") else ""
_av = __import__("hashlib").md5(b"".join(open(f"assets/{x}.js", "rb").read() for x in ("asistan", "asistan-beyin"))).hexdigest()[:8]
ASIS = f"""<button id="asb" type="button" aria-haspopup="dialog"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v12H11l-5 4v-4H4z"/></svg>Pinti'ye sor</button><script>(function(){{var b=document.getElementById('asb'),y=0;function ac(){{if(window.Asis)return Asis.ac();if(y)return;y=1;['asistan-beyin','asistan'].forEach(function(x){{var s=document.createElement('script');s.async=false;s.src='/assets/'+x+'.js?v={_av}';if(x=='asistan')s.onload=function(){{Asis.kur('{RELAY_SOR}');Asis.ac()}};s.onerror=function(){{y=0}};document.head.appendChild(s)}})}}
b.onclick=ac;[].forEach.call(document.querySelectorAll('[data-sor]'),function(x){{x.onclick=function(){{ac();if(x.closest('.so')){{var n=0,t=setInterval(function(){{if(window.Asis&&Asis.sor&&document.getElementById('asd')){{clearInterval(t);Asis.sor(x.textContent)}}else if(++n>80)clearInterval(t)}},100)}}}}}});if(location.pathname=='/sor/'&&innerWidth>600)ac()}})()</script>""" if os.path.exists("sor_acik.txt") and RELAY_SOR else ""
SOR = bool(ASIS)
URV = __import__("hashlib").md5(open("assets/urun.js", "rb").read()).hexdigest()[:8]
ASIS += f'<script defer src="/assets/urun.js?v={URV}"></script>'
SNIP = open("snippet.html", encoding="utf-8").read() if os.path.exists("snippet.html") else ""

OG = SITE + "/assets/og.png"
import hashlib
CSSV = hashlib.md5(open("assets/style.css", "rb").read()).hexdigest()[:8]

def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qa]}

def faq_html(qa):
    return "<h2>Sık sorulan sorular</h2>" + "".join(f"<h3>{E(q)}</h3><p>{a}</p>" for q, a in qa)

def ust_bant(body, path, bc, grup):
    """Sayfanın ilk başlığını ve giriş cümlesini renkli banda taşır."""
    m = re.match(r"\s*(<h1>.*?</h1>)\s*(<p class=['\"]lead['\"]>.*?</p>)?", body, re.S)
    if not m: return "", body
    c, pic = ust(path, grup)
    return f'<div class="top" style="--p:{c}"><div><div class="l"><div class="bc">{bc}</div>{m[1]}{m[2] or ""}</div>{pic}</div></div>', body[m.end():]

def kisalt(title, desc):
    """Başlık en çok 60, açıklama en çok 155 karakter: sırayla site adı, sonra tarih atılır."""
    if len(title) > 60: title = title.replace(" | Enflasyonmetre", "")
    if len(title) > 60: title = re.sub(r",? \d{1,2} [A-ZÇĞİÖŞÜ][a-zçğıöşü]+ 20\d\d", "", title)
    if len(desc) > 155: desc = desc[:154].rsplit(" ", 1)[0].rstrip(",.;:") + "."
    return title, desc

def kirinti(t): return re.sub(r",? \d{1,2} [A-ZÇĞİÖŞÜ][a-zçğıöşü]+ 20\d\d", "", t.split(" | ")[0])

def alt():
    """Her sayfanın altındaki bağlantılar: Google ve ziyaretçi bütün bölümlere tek tıkla ulaşır."""
    K = (("Fiyatlar", (("Bugünkü indirimler", "/indirimler/"), ("Zamlanan ürünler", "/zamlananlar/"), ("Fiyat ara", "/fiyatlar/"), ("Fiyat geçmişi", "/fiyat-gecmisi/"), ("Kozmetik fiyatları", "/kozmetik/"), *_DAY, ("Sıfır araba fiyatları", "/araba-fiyatlari/"), ("Yerli markalar", "/yerli-markalar/"), ("Bilet fiyatları", "/bilet-fiyatlari/"), ("Birim fiyat hesaplama", "/birim-fiyat-hesaplama/"), *((("Pinti AI: fiyat sor", "/sor/"),) if SOR else ()), ("Benzin ve motorin", "/akaryakit/"), ("Döviz ve altın", "/doviz-altin/"), ("İstanbul trafiği", "/istanbul-trafik/"))),
         ("Marketler", (("En ucuz market", "/market/"), ("İki marketi karşılaştır", "/karsilastir/"), ("Otomatik sepet", "/sepet/"), *((("Fişini analiz et", "/fis/"), ("Hesabım ve fişlerim", "/hesabim/"), ("Alışveriş listem", "/listem/")) if os.path.exists("fis_acik.txt") else ()), ("Aylık mutfak masrafı", "/mutfak-masrafi/"), ("1.000 TL ile ne alınır?", "/1000-tl-ile-ne-alinir/"), ("Ramazan kolisi", "/ramazan-kolisi/"), ("Aktüel kataloglar", "/kataloglar/"))),
         ("Enflasyon", (("Enflasyon hesaplama", "/enflasyon-hesaplama/"), ("Enflasyon oranı", "/enflasyon-orani/"), ("Emekli ve memur zammı", "/emekli-zammi/"), ("Asgari ücret", "/asgari-ucret/"), ("Kira artış oranı", "/kira-artis-orani/"), ("Gıda enflasyonu", "/gida-enflasyonu/"), ("Harcama grupları", "/gruplar/"), ("Senin enflasyonun", "/sosyal/"), ("Ürün endeksleri", "/urunler/"))),
         ("Site", (("Yazılar", "/yazilar/"), ("Hakkında", "/hakkinda/"), ("Basın ve veri", "/basin/"), ("Metodoloji", "/metodoloji/"), ("Gizlilik", "/gizlilik/"), ("Kullanım koşulları", "/kullanim-kosullari/"), ("İletişim", "/iletisim/"))))
    return '<div class="altl" id="bolumler">' + "".join(f"<div><b>{b}</b>" + "".join(f'<a href="{u}">{t}</a>' for t, u in L) + "</div>" for b, L in K) + "</div>"

def tablolar(h):
    """Telefon için: uzun adlı çok sütunlu tablolar iki satırlık listeye döner; uzun tabloların devamı düğmeyle açılır (satırlar HTML'de kalır)."""
    def bir(m):
        at, ic = m[1], m[2]
        if "data-g" in at or "l2" in at: return m[0]
        sat = re.findall(r"<tr[^>]*>(.*?)</tr>", ic, re.S)
        duz = lambda x: re.sub("<[^>]+>", "", x).strip()
        bas = [duz(x) for x in re.findall(r"<th[^>]*>(.*?)</th>", sat[0], re.S)] if sat else []
        ilk = [duz(x.split("</td>")[0]) for x in sat[1:]]
        if len(bas) >= 4 and ilk and (sum(map(len, ilk)) / len(ilk) > 15 or sum(len(duz(x)) for x in sat[1:]) / len(ilk) > 36):
            at += ' class="l2"'
            def et(s):
                n = [-1]
                def hu(k): n[0] += 1; return k[0] if not n[0] or n[0] >= len(bas) else f'<td data-l="{E(bas[n[0]])}"' + k[0][3:]
                return re.sub(r"<td(?=[ >])", hu, s[0])
            ic = re.sub(r"<tr[^>]*>.*?</tr>", et, ic, flags=re.S)
        if len(ilk) > 30: at += ' data-g="15"'
        return f"<table{at}>{ic}</table>"
    return re.sub(r"<table([^>]*)>(.*?)</table>", bir, h, flags=re.S)

SONRAKI = (("/bilet-fiyatlari/", "/akaryakit/", "Arabayla gitsen yakıt kaça gelir?"), ("/beyaz-esya-fiyatlari/", "/fiyat-gecmisi/", "İndirim gerçek mi, eski fiyatına bak"), ("/mobilya-fiyatlari/", "/asgari-ucret/", "Asgari ücret neye yetiyor, hesapla"), ("/kozmetik/", "/fiyat-gecmisi/", "İndirim gerçek mi, eski fiyatına bak"), ("/araba-fiyatlari/", "/akaryakit/", "İlinde benzin kaç lira?"), ("/yerli-markalar/", "/ramazan-kolisi/", "Ramazan kolisini kendin kur"), ("/fiyat-gecmisi/", "/indirimler/", "Bugün hangi ürünler ucuzladı?"), ("/birim-fiyat-hesaplama/", "/fiyatlar/?s=b", "Birim fiyatı en düşük ürünleri gör"), ("/1000-tl-ile-ne-alinir/", "/sepet/", "Bir aylık sepetini en ucuz marketlerden kur"), ("/ramazan-kolisi/", "/listem/", "Kolinin alışveriş listesini hazırla"), ("/emekli-zammi/", "/mutfak-masrafi/", "Bu zam mutfak masrafını karşılıyor mu?"), ("/asgari-ucret/", "/sepet/", "Aylık alışverişini en ucuza nasıl kurarsın?"), ("/kira-artis-orani/", "/enflasyon-hesaplama/", "Maaşın kiraya yetişti mi?"),
    ("/enflasyon-hesaplama/", "/sosyal/", "Senin enflasyonun genelden yüksek mi?"), ("/enflasyon-orani/", "/enflasyon-hesaplama/", "Paran bu sürede ne kadar eridi?"), ("/gida-enflasyonu/", "/zamlananlar/", "Bugün hangi ürünler zamlandı?"),
    ("/mutfak-masrafi/", "/sepet/", "Bu tutarı kendi evine göre hesapla"), ("/sepet/", "/listem/", "Kendi alışveriş listeni kur"), ("/urun/", "/fiyatlar/?q={}", "Bütün marketlerde ara ve listene ekle"), ("/urunler/", "/fiyatlar/", "Marka ve ürün adıyla fiyat ara"),
    ("/market/", "/karsilastir/", "İki marketi yan yana koy"), ("/karsilastir/", "/fiyatlar/", "Alacağın ürünü ara, en ucuz marketi bul"), ("/indirimler/", "/zamlananlar/", "Bir de bugün zamlananlara bak"), ("/zamlananlar/", "/indirimler/", "Bugün ucuzlayanları gör"),
    ("/akaryakit/", "/mutfak-masrafi/", "Depoyu doldurdun, peki mutfak ne kadar tutuyor?"), ("/fiyatlar/", "/listem/", "Eklediğin ürünler hangi markette kaça geliyor?"), ("/fisler/", "/fis/", "Sen de fişini analiz et"), ("/fis/", "/fiyatlar/", "Alacağın ürünü önceden karşılaştır"),
    ("/grup/", "/zamlananlar/", "Bugün hangi ürünler zamlandı?"), ("/gruplar/", "/sosyal/", "Senin enflasyonun kaç?"), ("/sosyal/", "/enflasyon-hesaplama/", "Maaşın enflasyona yetişti mi?"), ("/yazilar/", "/indirimler/", "Bugün ne ucuzladı?"), ("/kataloglar/", "/fiyatlar/", "Katalogdaki ürün gerçekten ucuz mu, karşılaştır"))
def sonraki(path):
    """Her sayfanın sonunda tek bir net adım."""
    for p, u, t in SONRAKI:
        if path.startswith(p):
            if "{}" in u:
                ad = next((i for i in ITEM_GROUP if slug(i) == path.split("/")[2]), ""); u = u.format(__import__("urllib.parse").parse.quote(tl_lower(ad))) if ad else "/fiyatlar/"
            return f'<a class="sonra" href="{u}"><span><small>Sıradaki adım</small><b>{t}</b></span><i aria-hidden="true">→</i></a>\n'
    return ""

NOIDX, TARIH = set(), {}
SNIP_R = re.sub(r"<script async src=\"https://pagead2[^>]*></script>\n?", "", SNIP)   # reklam kodu olmayan sürüm
SABIT = {"/gizlilik/": "2026-12-31", "/iletisim/": "2026-12-20", "/hakkinda/": "2026-12-28"}
def page(path, title, desc, body, crumbs=(), extra_ld=(), grup=None, tarih=None, zayif=False, reklam=True):
    """zayif: verisi az ya da başka kaynaktan derlenen sayfa. Ziyaretçiye açık kalır; Google'a, site haritasına ve reklama kapanır."""
    url = SITE + path
    if zayif: NOIDX.add(url)
    TARIH[url] = tarih or SABIT.get(path) or LAST
    robots = "noindex,follow" if zayif else "index,follow,max-image-preview:large"; snip = SNIP_R if zayif or not reklam else SNIP
    title, desc = kisalt(title, desc)
    trail = [("Enflasyonmetre", "/")] + list(crumbs) + [(kirinti(title), path)]
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(trail)]}] + list(extra_ld)
    more = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for x in lds)
    tek = "" if crumbs else " tek"
    bc = " / ".join([f'<a href="{u}">{E(t)}</a>' for t, u in crumbs] + [("<span>/ " if crumbs else "<span>") + E(kirinti(title)) + "</span>"]).replace(" / <span>/", " <span>/")
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": url, "dateModified": TARIH[url], "inLanguage": "tr",
          "isPartOf": {"@type": "WebSite", "name": "Enflasyonmetre", "url": SITE + "/"}, "author": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}}
    body = "".join(x if x.startswith("<script") else re.sub(r"(\d) TL\b", "\\1\u00a0TL", x) for x in re.split(r"(<script.*?</script>)", body, flags=re.S))
    bant, body = ust_bant(body, path, bc, grup); bant = bant.replace('class="bc"', f'class="bc{tek}"', 1)
    body = "".join(x if x.startswith("<script") else tablolar(x) for x in re.split(r"(<script.*?</script>)", body, flags=re.S))
    out = f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="tr" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Enflasyonmetre"><meta property="og:image" content="{OG}"><meta name="twitter:card" content="summary_large_image"><meta name="robots" content="{robots}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/icon-96.png" type="image/png" sizes="96x96"><link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">{FONT}<link rel="stylesheet" href="/assets/style.css?v={CSSV}"><meta name="theme-color" content="#dc0005"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{more}
{snip}</head><body>
{nav(path)}
<main>{bant}<div class="wrap">{body}
{sonraki(path)}{alt()}
<p class="foot">Son güncelleme: {tr_date(LAST)}. Endeks bazı: {tr_date(M["base"])} = 100. Veriler her gün {SAAT}'da otomatik toplanır.<br>Bu site <a href="https://sinandemir.net/" rel="author">Sinan Demir</a> tarafından yapıldı · <a href="https://sinandemir.net/">sinandemir.net</a></p></div></main>
{ASIS}</body></html>"""
    p = "." + path
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(out)
    return url

def seri_svg(s, ad="Endeks"):
    """Endeks serisi için sade çizgi grafik (sunucuda üretilir, JavaScript gerekmez)."""
    s = s[-90:]
    if len(s) < 2: return ""
    v = [r["v"] for r in s]; lo, hi = min(v + [100]), max(v + [100]); pad = max((hi - lo) * .25, .15); lo -= pad; hi += pad
    X = lambda i: 46 + i * (500 / (len(v) - 1)); Y_ = lambda a: 168 - (a - lo) / (hi - lo) * 140
    pts = " ".join(f"{X(i):.1f},{Y_(a):.1f}" for i, a in enumerate(v))
    alan = f"M{X(0):.1f},168 L" + pts.replace(" ", " L") + f" L{X(len(v)-1):.1f},168Z"
    renk = "#c20006" if v[-1] > v[0] else "#0a7a43" if v[-1] < v[0] else "#5f6066"
    deg = (v[-1] / v[0] - 1) * 100
    et = sorted({0, len(v) // 2, len(v) - 1}) if len(v) > 3 else range(len(v))
    yaz = "".join(f'<text x="{X(i):.1f}" y="196" text-anchor="{"start" if i == 0 else "end" if i == len(v) - 1 else "middle"}" font-size="12.5" fill="#555b6b">{" ".join(tr_date(s[i]["d"]).split()[:2])}</text>' for i in et)
    return (f'<figure class="sg"><figcaption><b>{E(ad)}</b> {tr_date(s[0]["d"])} ile {tr_date(s[-1]["d"])} arasında '
            f'<span class="{"up" if deg > 0 else "down" if deg < 0 else ""}">{yz(deg)}</span> değişti</figcaption>'
            f'<svg viewBox="0 0 560 205" role="img" aria-label="{E(ad)} {fmt(v[0])} değerinden {fmt(v[-1])} değerine geldi">'
            f'<path d="M46 {Y_(100):.1f}H546" stroke="#9aa1ae" stroke-width="1.5" stroke-dasharray="4 5"/><text x="40" y="{Y_(100)+4:.1f}" text-anchor="end" font-size="12" fill="#555b6b">100</text>'
            f'<path d="{alan}" fill="{renk}" opacity=".09"/><polyline points="{pts}" fill="none" stroke="{renk}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="{X(len(v)-1):.1f}" cy="{Y_(v[-1]):.1f}" r="6" fill="{renk}"/><text x="{X(len(v)-1)-10:.1f}" y="{Y_(v[-1])-12:.1f}" text-anchor="end" font-size="15" font-weight="700" fill="#14161f">{fmt(v[-1])}</text>{yaz}</svg></figure>')

def hist_table(s):
    rows = "".join(f"<tr><td>{tr_date(r['d'])}</td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for r in reversed(s[-30:]))
    return seri_svg(s) + f'<h2>Endeks geçmişi</h2><table><tr><th>Tarih</th><th>Endeks</th><th>Günlük değişim</th></tr>{rows}</table>'

# Bir zincirin fiyatı o gün gelmezse sayfası silinip Google'a 404 vermesin: son hali en çok 10 gün kendi tarihiyle kalır.
import datetime, tempfile
ESKI = tempfile.mkdtemp()
for d in ("market", "karsilastir"):
    if os.path.isdir(d): shutil.copytree(d, os.path.join(ESKI, d))
ZSLUG = {slug(z): z for z in ("BİM", "A101", "Şok", "Migros", "CarrefourSA", "Tarım Kredi", "Hakmar", "Happy Center")}
def eski_sayfa(yol):
    """Önceki üretimden kalan sayfa: (içerik, tarih) ya da None."""
    f = os.path.join(ESKI, yol, "index.html")
    if not os.path.exists(f): return None
    h = open(f, encoding="utf-8").read(); m = re.search(r'"dateModified": ?"(\d{4}-\d\d-\d\d)"', h)
    if not m or (datetime.date.fromisoformat(LAST) - datetime.date.fromisoformat(m[1])).days > 10: return None
    return h, m[1]
for d in ["urun", "grup", "sosyal", "urunler", "gruplar", "akaryakit", "market", "karsilastir", "yazilar"]:
    shutil.rmtree(d, ignore_errors=True)

urls = [SITE + "/"]
gen = latest("genel", "Web TÜFE (genel)")
prods = defaultdict(list)
def birim_duzelt(p):
    """'25 Adet 50 Gr': 50 gram paketin tamamıdır. Kaynak bunu adetle çarpıp birim fiyatı 25 kat düşük verebiliyor."""
    m = re.search(r"(\d+)\s*(?:adet|['’]?l[iıuü])\s+(\d+(?:[.,]\d+)?)\s*gr$", tl_lower(p["n"]))
    if not m or not p.get("u") or p.get("un") != "kg": return
    dogru = p["p"] / (float(m[2].replace(",", ".")) / 1000)
    if abs(p["u"] * int(m[1]) / dogru - 1) < .03: p["u"] = round(dogru, 4)
KOZMETIK = re.compile(r"losyon|maske|şampuan|sabun|deodorant|\b(köpek|kedi)\b|makyaj|serum|temizleyici")
ISLENMIS = re.compile(r"suyu|sirke|\bbar\b|quark|kefir|popkek|cips|çerez|tarator|\bbaby\b|dondurma|draje|magnum|stick|\bkuru\b(?! soğan)|\bköz\b|içecek|aromalı|limonata|fanta|crown|ice tea|meyvelim|dilimleri|şale|donduru|patlağı|vegan|\btoz\b|yoğurtlu|kurutulmuş|küpleri|detoks|thomas henry|vişne-vanilya|\blavi\b|golf|mayası")
def yabanci(i, n):
    """Kaleme adı benzediği için düşmüş ürün: 'Nar' altında yüz maskesi, 'Süt' altında sabun. Sıralama ve önerilerde kullanılmaz."""
    n = tl_lower(n)
    if ITEM_GROUP.get(i) in ("01", "02") and i not in HAYVAN and KOZMETIK.search(n): return True
    return (i in TAZE or i in ("Yoğurt", "Mantar", "Karnabahar", "Taze sebze")) and bool(ISLENMIS.search(n))
for p in D["products"]:
    if p["id"].startswith("mf:") and p.get("p"): birim_duzelt(p)
    if p["i"] == "Yumurta" and p.get("p"):      # "62 gr x30": yumurta kiloyla değil taneyle karşılaştırılır
        m_ = re.search(r" x(\d+)$", str(p.get("s") or ""))
        if m_: p["u"], p["un"] = round(p["p"] / int(m_[1]), 4), "adet"
    prods[p["i"]].append(p)

ONEMLI = set("Süt|Yumurta|Ekmek|Tavuk|Kırmızı et|Ayçiçek yağı|Zeytinyağı|Şeker|Un|Pirinç|Makarna|Çay ve kahve|Peynir|Tereyağı|Yoğurt|Deterjan|Tuvalet kağıdı|Bebek maması|Kira|Elektrik|Doğalgaz|Ev interneti|Otomobil|Akaryakıt".split("|"))
def ub(n, i, m=""):
    """Basınca ürün penceresini açan bağlantının özellikleri (assets/urun.js). Betik çalışmazsa kalem sayfasına gider."""
    return f'href="/urun/{slug(i)}/" data-u="{E(n + "|" + i)}"' + (f' data-m="{E(m)}"' if m else "")
def resim(kalem, ad=""): return f'<span class="im"><svg aria-hidden="true"><use href="/assets/ikon.svg?v={IKV}#{ikon.sec(kalem, ad)}"/></svg></span>'
# aynı ürünün zincirlerdeki fiyatları: arama sayfası ve günün değişimleri
FU = {}
for p in D["products"]:
    if not p["id"].startswith("mf:") or not p.get("p") or p.get("city") != "İstanbul": continue
    x = FU.setdefault(p["id"].split("|")[0], {"n": p["n"], "i": p["i"], "r": ikon.sec(p["i"], p["n"]), "f": {}, "b": "" if p.get("b") in (None, "Markasız") else p["b"]})
    if p["m"] not in x["f"] or p["p"] < x["f"][p["m"]][1]: x["f"][p["m"]] = [p["m"], p["p"], round(p.get("u") or 0, 2), p.get("un") or ""]
_U = [[x["n"], x["i"], x["r"], sorted((list(f) for f in x["f"].values()), key=lambda f: f[1]), x["b"]] for x in FU.values()]
print("fişlerden katılan fiyat:", zincir.fis_kat(_U, LAST))
_EKU = [[u[0], u[1], u[2] or ikon.sec(u[1], u[0]), *u[3:]] for u in zincir.ekliste(D, LAST, FU)]
import alanlar
MAG = alanlar.magazalar(LAST, _U, _EKU)   # mağazalar (tools/kozmetik_topla.py): karşılaştırmada var, endekste yok
if MAG: fiyat_gecmisi.guncelle([[u[0], u[1], u[2], [f for f in u[3] if f[0] in MAG]] for u in _EKU if any(f[0] in MAG for f in u[3])], LAST)
print("fiyat geçmişine eklenen değişim:", fiyat_gecmisi.guncelle(_U, LAST))
# indirimden arındırılmış fiyatlar (normal.py): kampanya ve geçici zam hesaplardan ayıklanır
import normal
MANAV = {"Taze meyve", "Taze sebze", "Domates", "Patlıcan", "Salatalık", "Havuç", "Limon", "Portakal", "Mandalina", "Greyfurt", "Üzüm", "Armut", "Ayva", "Nar", "Kivi"}
NHF = {7: 'bir', 14: 'iki'}[normal.pencere(fiyat_gecmisi.yukle()['d'])]; NON = ' Kayıt kısa olduğu için ön sonuçtur.' if NHF == 'bir' else ''
NT, NR = normal.hesapla(fiyat_gecmisi.yukle(), FU, MANAV, yabanci)
def normal_f(n, i, m, p):
    """Ürünün bu marketteki normal fiyatı; kaydı yoksa raf fiyatı."""
    z = NR.get((n, i, m)); return z[1][-1] if z else p
NZ = defaultdict(dict)
for (n_, i_, m_), (v_, z_) in NR.items():
    if abs(v_[-1] / z_[-1] - 1) >= .03: NZ[f"{n_}|{i_}"][m_] = z_[-1]
_bas = M["basket"] if isinstance(M["basket"], dict) else json.loads(M["basket"])
AGEN = normal.genel(series, _bas["tuik"], normal.carpan(NT, NR), NT)   # genel endeks, indirimden arındırılmış
def duz_degis(): return AGEN[-1]["v"] - 100
print("indirimden arındırılmış genel endeks", round(AGEN[-1]["v"], 2), "raf", gen["v"])
json.dump({"d": LAST, "z": NZ, "u": _U, "k": sorted(i for i in ITEM_GROUP if latest("kalem", i)), "o": sorted(ONEMLI), "y": [k for k, u in enumerate(_U) if yabanci(u[1], u[0])]}, open("fiyat.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"d": LAST, "u": _EKU}, open("ek.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# --- fiyat değişimi doğrulama ---
# %40 ve üstü, daha önce görülmemiş bir değişim ertesi ölçüm de aynı fiyatı verene kadar listelere girmez.
# Endekse dokunmaz; yalnızca sitedeki listeleri etkiler.
SINIR = 40
GEC = fiyat_gecmisi.yukle(); GD = GEC["d"]
def gecmis_f(p): return GEC["p"].get(f"{p['n']}|{p['i']}", {}).get(p["m"], [])
def eskiye_dondu(sr, k):
    """k. kayıttaki fiyat, bir öncekinden daha eski bir fiyata (±%3) dönüş mü?"""
    return any(abs(x[1] / sr[k][1] - 1) < .03 for x in sr[:k - 1]) if k > 1 else False
bekleyen = []
def degisimler():
    out = []
    for p in D["products"]:
        if not p["id"].startswith("mf:") or p.get("st") != "olcum" or p.get("fd") != LAST or p.get("city") != "İstanbul" or not p.get("p"): continue
        sr = gecmis_f(p); ch = p.get("ch") or 0; q = dict(p, not_="")
        son = len(GD) - 1
        if sr and sr[-1][0] == son and len(sr) > 1: q["not_"] = ("kampanya bitti" if ch > 0 else "eski fiyatına indi") if eskiye_dondu(sr, len(sr) - 1) else ""
        if abs(ch) >= SINIR and not q["not_"]:
            bekleyen.append(q); continue
        if not ch and len(sr) > 1 and sr[-1][0] == son - 1:      # dünkü büyük değişim bugün de aynı: doğrulandı
            c = (sr[-1][1] / sr[-2][1] - 1) * 100
            if SINIR <= abs(c) <= 150 and not eskiye_dondu(sr, len(sr) - 1) and abs(sr[-1][1] - p["p"]) < .01: q.update(ch=round(c, 2), not_="dün değişti, bugün doğrulandı"); ch = c
        if .5 <= abs(ch) <= 150: out.append(q)
    return out
DEG = degisimler()
print("değişim", len(DEG), "doğrulama bekleyen", len(bekleyen))

# --- ürün sayfası yardımcıları ---
MSAYFA = {x["m"] for x in D.get("marketLevel") or []}   # kendi sayfası olan marketler
BASLIK = {"Kırmızı et": "Kıyma ve kırmızı et", "Bakliyat": "Mercimek, nohut ve bulgur"}   # insanların aradığı ad
ZSIRA = ["BİM", "A101", "Şok", "Migros", "CarrefourSA", "Tarım Kredi", "Hakmar"]
def boy(x):
    """'5 lt' -> (sıra, '5 litre'); '62 gr x30' -> (sıra, '30 adet')"""
    x = str(x or "").lower().replace(",", ".")
    m = re.fullmatch(r"\d+(?:\.\d+)? gr x(\d+)", x)
    if m: return (3, float(m[1])), f"{m[1]} adet"
    m = re.fullmatch(r"(\d+(?:\.\d+)?) (kg|gr|lt|l|ml|adet)", x)
    if not m: return None
    n, b = float(m[1]), m[2]
    if b == "adet" and n < 2: return None
    return {"kg": (1, n * 1000), "gr": (1, n), "lt": (2, n * 1000), "l": (2, n * 1000), "ml": (2, n), "adet": (3, n)}[b], f"{m[1].replace('.', ',')} {({'gr': 'gram', 'lt': 'litre', 'l': 'litre'}).get(b, b)}"
def boylar(ps):
    """Paket boyuna göre fiyatlar: [(boy adı, fiyata göre sıralı ürünler)], en az iki ürünü olan boylar."""
    g = defaultdict(list)
    for p in ps:
        b = boy(p.get("s"))
        if b and p.get("p") and p["id"].startswith("mf:"): g[b].append(p)
    L = [(b, sorted(v, key=lambda p: p["p"])) for b, v in g.items() if len(v) > 1]
    return [(b[1], v) for b, v in sorted(sorted(L, key=lambda x: -len(x[1]))[:8])]
def tek_birim(item, ps):
    """Kilo ve litre fiyatı yan yana sıralanmaz: baskın birim kalır. Meyve ve sebzede içecekler (litre) elenir."""
    ps = [p for p in ps if not yabanci(item, p.get("n", ""))]
    if item not in HAYVAN: ps = [p for p in ps if not re.search(r"\b(köpek|kedi)\b", p.get("n", "").lower())]
    if item in TAZE: ps = [p for p in ps if p.get("un") != "l" and p["id"].startswith("mf:")] or ps
    n = defaultdict(int)
    for p in ps:
        if p.get("u"): n[p.get("un")] += 1
    if len(n) < 2: return ps
    b = max(n, key=n.get); return [p for p in ps if not p.get("u") or p.get("un") == b]
GEC_I = defaultdict(list)
for k_, ms_ in GEC["p"].items():
    n_, i_ = k_.rsplit("|", 1)
    for m_, sr_ in ms_.items():
        for a_, b_ in zip(sr_, sr_[1:]): GEC_I[i_].append((GD[b_[0]], n_, m_, a_[1], b_[1]))
def urun_yorum(item, ps):
    """Sayfaya yalnızca o kalemin kendi verisinden çıkan bilgi: fark, dağılım, son değişimler."""
    o = ""; u = sorted(p["u"] for p in ps if p.get("u"))
    if len(u) >= 4:
        un = next(p["un"] for p in ps if p.get("u")); ort = u[len(u) // 2]
        alti = sum(x < ort * .8 for x in u)
        mk = sorted({p["b"] for p in ps if p.get("b") and p["b"] != "Markasız"})
        o += (f"<h2>{E(item)} almadan önce</h2><p>Takip ettiğimiz {len(u)} fiyatın tam ortasındaki değer {fmt(ort)} TL/{E(un)}. " + (f"Fiyatların {alti} tanesi bunun en az %20 altında. " if alti else "Fiyatlar birbirine yakın, hiçbiri bunun %20 altına inmiyor. ")
              + f"En ucuz seçenek {fmt(u[0])} TL/{E(un)}, en pahalısı {fmt(u[-1])} TL/{E(un)}." + (f" Listede {len(mk)} marka var." if len(mk) > 1 else "") + "</p>")
        adlar = {p["n"] for p in ps}; c = [x for x in (D.get("compare") or []) if x["i"] == item and x["n"] in adlar and len(x["p"]) > 1 and max(x["p"].values()) > min(x["p"].values())]
        if c:
            x = max(c, key=lambda x: max(x["p"].values()) / min(x["p"].values())); a, b = min(x["p"], key=x["p"].get), max(x["p"], key=x["p"].get)
            o += f"<p>Aynı üründe en büyük market farkı: {E(x['n'])}, {E(a)} rafında {fmt(x['p'][a])} TL, {E(b)} rafında {fmt(x['p'][b])} TL. Fark %{fmt((x['p'][b] / x['p'][a] - 1) * 100, 0)}.</p>"
    var = {p["n"] for p in ps}
    L = sorted((x for x in GEC_I.get(item, []) if x[1] in var and abs(x[4] / x[3] - 1) >= .01), key=lambda x: (x[0], abs(x[4] / x[3] - 1)), reverse=True)
    if L:
        o += (f"<h2>Son {E(tl_lower(item))} fiyat değişimleri</h2><table><tr><th>Tarih</th><th>Ürün</th><th>Market</th><th>Önce</th><th>Sonra</th></tr>"
              + "".join(f"<tr><td>{tr_date(t)}</td><td>{E(n)}</td><td>{E(m)}</td><td>{fmt(a)} TL</td><td>{fmt(b)} TL ({pct((b / a - 1) * 100)})</td></tr>" for t, n, m, a, b in L[:10]) + "</table>")
    return o

# ürün sayfaları
item_links = defaultdict(list)
for item, g in sorted(ITEM_GROUP.items()):
    r = latest("kalem", item)
    if not r:
        continue
    s = series[("kalem", item)]
    ps = sorted(tek_birim(item, prods.get(item, [])), key=lambda p: p.get("u") or 0)
    sg = " class='mg'" if len({p.get("city") or "" for p in ps[:60] if p.get("p")}) < 2 else ""
    rows = "".join(
        f"<tr><td>{'<a ' + ub(p['n'], item, p['m']) + '>' + E(p['n']) + '</a>' if p['id'].startswith('mf:') and p.get('city') == 'İstanbul' else E(p.get('n',''))}</td><td>{E(p.get('m','') or '')}</td><td{sg}>{E(p.get('city','') or '')}</td>"
        f"<td>{fmt(p['p'])} TL</td><td>{fmt(p['u']) + ' TL/<wbr>' + E(p.get('un','')) if p.get('u') else '-'}</td></tr>"
        for p in ps[:60] if p.get("p"))
    cheapest = ps[0] if ps and ps[0].get("u") else None
    gname = GROUPS.get(g, "")
    BY = boylar(ps); gad = BASLIK.get(item, item); isl = [p for p in ps if p["id"].startswith("mf:") and p.get("u") and p.get("p")]; dgs = (r["v"] / s[0]["v"] - 1) * 100
    onden = ""
    if isl:
        c0 = isl[0]; es = list(dict.fromkeys(p["m"] for p in isl if abs(p["u"] - c0["u"]) < .005))
        onden = (f"En uygun {E(tl_lower(gad))} fiyatı bugün <b>{fmt(c0['u'])} TL/{E(c0.get('un', ''))}</b>: {E(c0['n'])}, {E(' ve '.join(es[:2]))} rafında {fmt(c0['p'])} TL. "
                 + (f"{E(gad)} {tr_date(s[0]['d'])} tarihinden beri {deg(dgs)}. " if abs(dgs) >= .05 else f"{E(gad)} fiyatları {tr_date(s[0]['d'])} tarihinden beri aynı düzeyde. "))
    summary = (f"<p class='lead'>{onden}{E(item)} fiyat endeksi {tr_date(r['d'])} itibarıyla <b>{fmt(r['v'])}</b>. "
               f"Günlük değişim {pct(r['c'])}. " + (f"Bu kalem <a href='/grup/{slug(gname)}/'>{E(gname)}</a> grubunda yer alıyor." if gname else ""))
    if cheapest and not isl:
        summary += f" Takip edilen {len(ps)} ürün arasında birim fiyatı en düşük olanı {E(cheapest['n'])} ({E(cheapest.get('m') or '')}): {fmt(cheapest['u'])} TL/{E(cheapest.get('un',''))}."
    summary += "</p>"
    body = f"<h1>{E(gad)} fiyatları</h1>{summary}"
    if isl: body += f"<div class='ey'><button class='ekle yz' type='button' data-l='{E(c0['n'] + '|' + item)}' data-p='{c0['p']}'>+ Listeme ekle</button><a class='btn ac_' href='/fiyatlar/?q={__import__('urllib.parse').parse.quote(tl_lower(item))}'>Marketlerde karşılaştır</a></div>"
    if rows:
        body += f"<h2>Güncel {E(tl_lower(gad))} fiyatları</h2><table><tr><th>Ürün</th><th>Market</th><th{sg}>Şehir</th><th>Fiyat</th><th>Birim fiyat</th></tr>{rows}</table>"
    by_m = defaultdict(list)
    for p in ps:
        if p["id"].startswith("mf:") and p.get("u"):
            by_m[p["m"]].append(p)
    qa = []
    if len(BY) > 1:
        body += (f"<h2>Paket boyuna göre {E(tl_lower(gad))} fiyatı</h2><table><tr><th>Boy</th><th>En ucuz</th><th>Ürün</th><th>En pahalı</th></tr>"
                 + "".join(f"<tr><td>{b}</td><td>{fmt(v[0]['p'])} TL ({E(v[0]['m'])})</td><td>{E(v[0]['n'])}</td><td>{fmt(v[-1]['p'])} TL ({E(v[-1]['m'])})</td></tr>" for b, v in BY) + "</table>")
    if len(by_m) > 1:
        mr = sorted(((m, min(a, key=lambda p: p["u"]), len(a)) for m, a in by_m.items()), key=lambda x: x[1]["u"])
        body += (f"<h2>En ucuz {E(tl_lower(item))} hangi markette?</h2><table><tr><th>Market</th><th>En düşük birim fiyat</th><th>Ürün</th><th>Takip edilen</th></tr>"
                 + "".join(f"<tr><td>{f'<a href=/market/{slug(m)}/>{E(m)}</a>' if m in MSAYFA else E(m)}</td><td>{fmt(b['u'])} TL/{E(b.get('un',''))}</td><td>{E(b['n'])}</td><td>{n}</td></tr>" for m, b, n in mr) + "</table>")
        m, b, _ = mr[0]
        qa.append((f"En ucuz {tl_lower(item)} hangi markette?", f"{tr_date(LAST)} itibarıyla takip edilen ürünler arasında birim fiyatı en düşük olan {E(b['n'])}, {E(m)} zincirinde {fmt(b['p'])} TL ({fmt(b['u'])} TL/{E(b.get('un',''))}). Fiyatlar İstanbul'daki şubelere aittir."))
    for b, v in sorted((x for x in BY if len(x[1]) > 2), key=lambda x: -len(x[1]))[:2]:
        qa.append((f"{b} {tl_lower(gad)} kaç TL?", f"{tr_date(LAST)} itibarıyla en ucuzu {E(v[0]['m'])} rafında {fmt(v[0]['p'])} TL ({E(v[0]['n'])}). Takip ettiğimiz {len(v)} seçeneğin en pahalısı {fmt(v[-1]['p'])} TL."))
    body += urun_yorum(item, ps)
    base_c = r["v"] - s[0]["v"]
    qa.append((f"{item} fiyatı arttı mı?", f"{tr_date(s[0]['d'])} ile {tr_date(r['d'])} arasında {E(item)} endeksi {fmt(s[0]['v'])} değerinden {fmt(r['v'])} değerine geldi; " + ("yükseldi." if base_c > 0.005 else "düştü." if base_c < -0.005 else "değişmedi.")))
    body += hist_table(s) + faq_html(qa)
    rel = [x for x in sorted(ITEM_GROUP) if ITEM_GROUP[x] == g and x != item and latest("kalem", x)][:14]
    if rel:
        body += "<h2>Aynı gruptaki diğer kalemler</h2><p>" + " · ".join(f"<a href='/urun/{slug(x)}/'>{E(x)}</a>" for x in rel) + "</p>"
    path = f"/urun/{slug(item)}/"
    bas_ = f"{gad} fiyatları {LAST[:4]}"; zs = sorted(by_m, key=lambda m: ZSIRA.index(m) if m in ZSIRA else 99)
    while zs and len(bas_ + ": " + ", ".join(zs)) > 60: zs.pop()
    bs = next((x for x in reversed(BY) if len(x[1]) > 2), None)   # en çok aranan: büyük boy
    urls.append(page(path, (bas_ + (": " + ", ".join(zs) if zs else "") if len(by_m) > 1 else f"{gad} fiyatı ne kadar? {tr_date(LAST)}") + " | Enflasyonmetre",
                     (f"En ucuz {tl_lower(gad)} {mr[0][0]} zincirinde: {fmt(mr[0][1]['u'])} TL/{mr[0][1].get('un', '')}." + (f" {bs[0]} {fmt(bs[1][0]['p'])} TL'den başlıyor." if bs else "") + f" {len(by_m)} marketin güncel fiyatları ve değişimi." if len(by_m) > 1 else f"{item} güncel fiyatı ve günlük fiyat değişimi. {tr_date(LAST)} itibarıyla endeks {fmt(r['v'])}, günlük değişim {yz(r['c'])}. Her gün güncellenir."),
                     body, [("Ürünler", "/urunler/")], [faq_ld(qa)], grup=g, zayif=item == "Yağ" or item not in ONEMLI and not (len(by_m) >= 3 and (len(ps) >= 8 or item in TAZE | {'Mantar'} and len(ps) >= 4 and len(prods.get(item, [])) >= 8)), reklam=g != "02"))
    item_links[g].append((item, path, r))

# grup sayfaları
group_rows, grup_kod = [], {}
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
    if items:
        yk = sorted((x for x in items if x[2]["v"] > 100.5), key=lambda x: -x[2]["v"])[:5]; dk = sorted((x for x in items if x[2]["v"] < 99.5), key=lambda x: x[2]["v"])[:5]
        liste = lambda L: ", ".join(f"<a href='{p}'>{E(n)}</a> ({pct(x['v'] - 100)})" for n, p, x in L)
        w = M["weights"]["tuik"]["w"].get(code)
        body += f"<h2>{E(gname)} grubunda öne çıkanlar</h2>" + (f"<p>TÜİK'in 2026 sepetinde bu grubun payı %{fmt(w)}. Yani gruptaki %10'luk bir artış, genel endeksi yaklaşık {fmt(w / 10)} puan yükseltir.</p>" if w else "") + (f"<p>{tr_date(M['base'])} tarihinden beri en çok artanlar: {liste(yk)}.</p>" if yk else "") + (f"<p>En çok düşenler: {liste(dk)}.</p>" if dk else "")
    path = f"/grup/{slug(gname)}/"
    urls.append(page(path, f"{gname} enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{gname} grubunda fiyatlar arttı mı? Günlük fiyat endeksi, gruptaki {len(items)} kalemin değişimi ve endeks geçmişi. Her gün güncellenir.", body, [("Gruplar", "/gruplar/")], grup=code))
    group_rows.append((gname, path, r)); grup_kod[gname] = code

# sosyal grup sayfaları
def sosyal_yorum(n, r):
    w = next((x["w"] for x in M["weights"].values() if x["name"] == n), None); tu = M["weights"]["tuik"]["w"]
    if not w: return ""
    top = sum(w.values()); gv = {c: (latest("grup", f"{c} {GROUPS[c]}") or {"v": 100})["v"] for c in GROUPS}
    et = {c: w.get(c, 0) / top * (gv[c] - 100) for c in GROUPS}
    fz = sorted(GROUPS, key=lambda c: w.get(c, 0) / top * 100 - tu.get(c, 0), reverse=True)
    y, d_ = max(et, key=et.get), min(et, key=et.get); fark = r["v"] - gen["v"]
    ad = lambda c: f"<a href='/grup/{slug(GROUPS[c])}/'>{E(GROUPS[c])}</a>" if os.path.exists(f"grup/{slug(GROUPS[c])}") else E(GROUPS[c])
    o = f"<h2>{E(n)} sepeti neyle ayrılıyor?</h2><p>Bu sepette ortalamadan en çok ayrılan pay {ad(fz[0])}: burada %{fmt(w[fz[0]] / top * 100, 1)}, resmi sepette %{fmt(tu[fz[0]], 1)}. En düşük kalan pay ise {ad(fz[-1])}: %{fmt(w.get(fz[-1], 0) / top * 100, 1)} karşısında %{fmt(tu[fz[-1]], 1)}.</p>"
    o += f"<p>{tr_date(M['base'])} tarihinden beri endeks genel endeksin {fmt(abs(fark))} puan {'üstünde' if fark > 0 else 'altında'}." + (f" Yukarı en çok iten grup {ad(y)} (+{fmt(et[y])} puan)." if et[y] > .005 else "") + (f" Aşağı en çok çeken grup {ad(d_)} (-{fmt(-et[d_])} puan)." if et[d_] < -.005 else "") + "</p>"
    o += "<table><tr><th>Harcama grubu</th><th>Bu sepette pay</th><th>Resmi sepette pay</th><th>Endekse etkisi</th></tr>" + "".join(f"<tr><td>{ad(c)}</td><td>%{fmt(w.get(c, 0) / top * 100, 1)}</td><td>%{fmt(tu.get(c, 0), 1)}</td><td>{'+' if et[c] > .005 else ''}{fmt(et[c]) if abs(et[c]) > .005 else '0,00'} puan</td></tr>" for c in sorted(GROUPS, key=lambda c: -w.get(c, 0))) + "</table>"
    ka = sorted(((x["v"], i) for i, g_ in ITEM_GROUP.items() for x in [latest("kalem", i)] if x and g_ == "01"), reverse=True)
    if ka: o += "<p>Mutfakta başlangıçtan beri en çok artan kalemler: " + ", ".join(f"<a href='/urun/{slug(i)}/'>{E(i)}</a> ({pct(v - 100)})" for v, i in ka[:6]) + f". Gıda bu sepetin %{fmt(w.get('01', 0) / top * 100, 0)} kadarını oluşturduğu için bu artışlar sonucu doğrudan etkiler.</p>"
    return o + "<p>Paylar resmi bir istatistik değil, bu harcama biçimini temsil etmek için yaptığımız varsayımdır. Kendi payların farklıysa <a href='/yazilar/hissedilen-enflasyon/'>kendi enflasyonunu nasıl hesaplayacağını</a> okuyabilirsin.</p>"
soc_rows = []
for (t, n), s in sorted(series.items()):
    if t != "sosyal":
        continue
    r = s[-1]
    body = (f"<h1>{E(n)} enflasyonu</h1><p class='lead'>{E(n)} için hesaplanan sepet endeksi {tr_date(r['d'])} itibarıyla "
            f"<b>{fmt(r['v'])}</b>, günlük değişim {pct(r['c'])}. Bu endeks, bu grubun harcama ağırlıklarıyla hesaplanır.</p>" + sosyal_yorum(n, r) + hist_table(s))
    path = f"/sosyal/{slug(n)}/"
    urls.append(page(path, f"{n} enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{n} için enflasyon kaç? Bu grubun harcama ağırlıklarıyla hesaplanan günlük fiyat endeksi ve geçmişi. Her gün güncellenir.", body, [("Sosyal gruplar", "/sosyal/")]))
    soc_rows.append((n, path, r))

def listing(path, title, desc, rows, giris, crumbs=()):
    t = "".join(f"<tr><td><a href='{p}'>{E(n)}</a></td><td>{fmt(r['v']) if r else '-'}</td><td>{pct(r['c']) if r else '-'}</td></tr>" for n, p, r in rows)
    urls.append(page(path, title, desc, f"<h1>{E(title.split(' | ')[0])}</h1><p class='lead'>{giris}</p><table><tr><th>Ad</th><th>Endeks</th><th>Günlük</th></tr>{t}</table>", crumbs))

all_items = sorted([x for v in item_links.values() for x in v], key=lambda x: x[0])
_g = [(GROUPS.get(c, c), sorted(item_links[c], key=lambda x: slug(x[0]))) for c in sorted(item_links) if item_links[c]]
urls.append(page("/urunler/", "Ürün fiyatları ve ürün bazında enflasyon | Enflasyonmetre", "Süt, yumurta, deterjan, benzin, kira ve daha fazlası: takip edilen bütün ürünlerin güncel fiyatı ve günlük fiyat endeksi.",
    f"<h1>Ürün bazında enflasyon</h1><p class='lead'>{len(all_items)} kalemin günlük fiyat endeksi. Kaleme dokununca marketlerdeki güncel fiyatları ve en ucuzunu görürsün.</p>"
    "<div class='ub'><label for='uara'>Ürün ara</label><input id='uara' type='search' placeholder='Örnek: peynir' autocomplete='off'><p id='uyok' role='status' hidden>Bu adla bir kalem yok. <a href='/fiyatlar/'>Marka ve ürün adıyla fiyat ara</a>.</p></div>"
    + "".join(f"<details class='ug'><summary><h2>{E(n)}</h2><span>{len(L)} kalem</span></summary><table><tr><th>Kalem</th><th>Endeks</th><th>Günlük</th></tr>" + "".join(f"<tr><td><a href='{p}'>{E(x)}</a></td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for x, p, r in L) + "</table></details>" for i, (n, L) in enumerate(_g))
    + """<script>(function(){var k=function(x){return x.toLocaleLowerCase('tr').replace(/[çğıöşüâî]/g,function(c){return 'cgiosuai'['çğıöşüâî'.indexOf(c)]})},a=document.getElementById('uara'),G=[].slice.call(document.querySelectorAll('.ug'));
a.addEventListener('input',function(){var q=k(a.value.trim()),t=0;G.forEach(function(g,i){var n=0;[].slice.call(g.querySelectorAll('tr')).slice(1).forEach(function(r){var v=!q||k(r.cells[0].textContent).indexOf(q)>-1;r.hidden=!v;n+=v});g.hidden=!n;g.open=!!q&&!!n;t+=n});document.getElementById('uyok').hidden=!!t})})()</script>"""))
listing("/gruplar/", "Harcama gruplarına göre enflasyon | Enflasyonmetre", "Gıda, konut, ulaştırma, giyim ve diğer TÜFE harcama gruplarında fiyatlar bugün ne kadar değişti? Günlük endeks.", group_rows, "TÜİK'in kullandığı harcama gruplarına göre günlük fiyat değişimi. Endekste başlangıç günü 100 kabul edilir.")
listing("/sosyal/", "Sosyal gruplara göre enflasyon | Enflasyonmetre", "Emekli, öğrenci, ev hanımı, araba sahibi: harcama alışkanlığına göre enflasyon kaç? Her grup için günlük endeks.", soc_rows, "Herkesin harcaması farklıdır, bu yüzden hissettiği enflasyon da farklıdır. Aynı fiyatları her grubun harcama ağırlığıyla ayrı hesaplıyoruz.")

# akaryakıt: il il
IL = dict(x.split("=") for x in """ADIYAMAN=Adıyaman|AFYON=Afyonkarahisar|AFYONKARAHISAR=Afyonkarahisar|AGRI=Ağrı|ANKARA=Ankara|ARTVIN=Artvin|AYDIN=Aydın|BALIKESIR=Balıkesir|BILECIK=Bilecik|BINGOL=Bingöl|BITLIS=Bitlis|CANAKKALE=Çanakkale|CANKIRI=Çankırı|CORUM=Çorum|DENIZLI=Denizli|DIYARBAKIR=Diyarbakır|DUZCE=Düzce|EDIRNE=Edirne|ELAZIG=Elazığ|ERZINCAN=Erzincan|ESKISEHIR=Eskişehir|GAZIANTEP=Gaziantep|GIRESUN=Giresun|GUMUSHANE=Gümüşhane|HAKKARI=Hakkari|IGDIR=Iğdır|ISPARTA=Isparta|ISTANBUL (AVRUPA)=İstanbul Avrupa|ISTANBUL (ANADOLU)=İstanbul Anadolu|IZMIR=İzmir|KAHRAMANMARAS=Kahramanmaraş|K.MARAS=Kahramanmaraş|KARABUK=Karabük|KAYSERI=Kayseri|KILIS=Kilis|KIRIKKALE=Kırıkkale|KIRKLARELI=Kırklareli|KIRSEHIR=Kırşehir|KUTAHYA=Kütahya|MANISA=Manisa|MARDIN=Mardin|MERSIN=Mersin|ICEL=Mersin|MUGLA=Muğla|MUS=Muş|NEVSEHIR=Nevşehir|NIGDE=Niğde|OSMANIYE=Osmaniye|RIZE=Rize|SANLIURFA=Şanlıurfa|SIIRT=Siirt|SINOP=Sinop|SIRNAK=Şırnak|SIVAS=Sivas|TEKIRDAG=Tekirdağ|TUNCELI=Tunceli|USAK=Uşak|YALOVA=Yalova|ZONGULDAK=Zonguldak|BARTIN=Bartın""".split("|"))
def il_adi(x):
    return IL.get(x.strip(), x.strip().capitalize())
F = D.get("fuel") or {}
fr = [dict(r, ad=il_adi(r["il"])) for r in F.get("rows", []) if r.get("b") and r.get("m")]
def lt(x): return fmt(x) + " TL" if x else "-"
def fark(a, b):
    if not a or not b: return "-"
    return "değişmedi" if abs(a - b) < 0.005 else ("+" if a > b else "-") + fmt(abs(a - b)) + " TL"
ist = next((r for r in fr if r["ad"] == "İstanbul Avrupa"), fr[0] if fr else None)
def il_kutu():
    fj = json.dumps({r["ad"]: [r["b"], r["m"], r.get("l") or 0, slug(r["ad"])] for r in sorted(fr, key=lambda r: slug(r["ad"]))}, ensure_ascii=False, separators=(",", ":"))
    return f"""<div class="kutu"><label style="max-width:340px">İlini seç<select id="il">{"".join(f'<option{" selected" if r is ist else ""}>{E(r["ad"])}</option>' for r in sorted(fr, key=lambda r: slug(r["ad"])))}</select></label><div class="uc" id="yk" aria-live="polite"><div><b>{fmt(ist["b"])} TL</b>benzin</div><div><b>{fmt(ist["m"])} TL</b>motorin</div><div><b>{fmt(ist["l"]) + " TL" if ist.get("l") else "-"}</b>LPG</div></div><p style="margin:14px 0 0"><span id="ydp">50 litre benzin {fmt(ist["b"] * 50)} TL.</span> <a id="yl" href="/akaryakit/{slug(ist["ad"])}/">Bu ilin sayfası</a></p></div>
<script>(function(){{var F={fj},s=document.getElementById('il'),t=function(x){{return x?x.toLocaleString('tr-TR',{{minimumFractionDigits:2,maximumFractionDigits:2}})+' TL':'-'}};s.onchange=function(){{var a=F[s.value];document.getElementById('yk').innerHTML=['benzin','motorin','LPG'].map(function(n,i){{return '<div><b>'+t(a[i])+'</b>'+n+'</div>'}}).join('');document.getElementById('ydp').textContent='50 litre benzin '+t(a[0]*50)+'.';document.getElementById('yl').href='/akaryakit/'+a[3]+'/'}}}})()</script>"""
if fr:
    fd = F["d"]
    rows = "".join(f"<tr><td><a href='/akaryakit/{slug(r['ad'])}/'>{E(r['ad'])}</a></td><td>{lt(r['b'])}</td><td>{lt(r['m'])}</td><td>{lt(r.get('l'))}</td></tr>" for r in sorted(fr, key=lambda r: slug(r["ad"])))
    lo, hi = min(fr, key=lambda r: r["b"]), max(fr, key=lambda r: r["b"])
    qa = [("Benzin en ucuz hangi ilde?", f"{tr_date(fd)} itibarıyla en düşük benzin fiyatı {E(lo['ad'])} için {lt(lo['b'])}, en yüksek fiyat {E(hi['ad'])} için {lt(hi['b'])}."),
          ("Bu fiyatlar hangi istasyonlara ait?", "Petrol Ofisi'nin illere göre yayımladığı pompa fiyatlarıdır. İlçeye ve markaya göre küçük farklar olabilir.")]
    body = (f"<h1>İl il benzin, motorin ve LPG fiyatları</h1><p class='lead'>{tr_date(fd)} tarihli pompa fiyatları. En ucuz benzin {E(lo['ad'])} ({lt(lo['b'])}), en pahalı benzin {E(hi['ad'])} ({lt(hi['b'])}).</p>"
            + il_kutu() + f"<h2>Bütün iller</h2><table><tr><th>İl</th><th>Benzin</th><th>Motorin</th><th>LPG</th></tr>{rows}</table><p class='kucuk'>Kaynak: Petrol Ofisi'nin illere göre yayımladığı pompa fiyatları.</p>" + faq_html(qa))
    urls.append(page("/akaryakit/", f"Benzin ve motorin fiyatları {tr_date(fd)}: il il liste | Enflasyonmetre", f"{tr_date(fd)} güncel akaryakıt fiyatları: tüm iller için benzin, motorin ve LPG litre fiyatı. Her gün güncellenir.", body, extra_ld=[faq_ld(qa)]))
    avg = {k: sum(r[k] for r in fr) / len(fr) for k in ("b", "m")}
    BUYUK = set('İstanbul Avrupa|İstanbul Anadolu|Ankara|İzmir|Bursa|Antalya|Konya|Adana|Şanlıurfa|Gaziantep|Kocaeli|Mersin|Diyarbakır|Hatay|Manisa|Kayseri|Samsun|Balıkesir|Tekirdağ|Aydın|Van|Kahramanmaraş|Sakarya|Muğla|Denizli|Eskişehir|Trabzon|Malatya|Erzurum|Ordu'.split('|'))
    FG = akaryakit.kaydet(akaryakit.yukle(), fd, fr); akaryakit.yaz(FG)
    done = set()
    for r in fr:
        if slug(r["ad"]) in done: continue
        done.add(slug(r["ad"]))
        a = E(r["ad"])
        qa = [(f"{r['ad']} benzin fiyatı ne kadar?", f"{tr_date(fd)} itibarıyla {a} benzin litre fiyatı {lt(r['b'])}."),
              (f"{r['ad']} motorin fiyatı ne kadar?", f"{tr_date(fd)} itibarıyla {a} motorin litre fiyatı {lt(r['m'])}."),
              (f"{r['ad']} için 50 litrelik depo kaç TL tutar?", f"50 litre benzin {fmt(50 * r['b'])} TL, 50 litre motorin {fmt(50 * r['m'])} TL tutar.")]
        body = (f"<h1>{a} benzin, motorin ve LPG fiyatı</h1><p class='lead'>{tr_date(fd)} itibarıyla {a} için benzin <b>{lt(r['b'])}</b>, motorin <b>{lt(r['m'])}</b>, LPG <b>{lt(r.get('l'))}</b>.</p>"
                f"<table><tr><th>Yakıt</th><th>Litre fiyatı</th><th>Önceki güne göre</th><th>İller ortalaması</th></tr>"
                f"<tr><td>Benzin</td><td>{lt(r['b'])}</td><td>{fark(r['b'], r.get('pb'))}</td><td>{lt(avg['b'])}</td></tr><tr><td>Motorin</td><td>{lt(r['m'])}</td><td>{fark(r['m'], r.get('pm'))}</td><td>{lt(avg['m'])}</td></tr><tr><td>LPG</td><td>{lt(r.get('l'))}</td><td>-</td><td>-</td></tr></table>"
                + akaryakit.bolum(FG, r, fr, fmt, tr_date, slug) + faq_html(qa) + "<p class='kucuk'>Kaynak: Petrol Ofisi'nin illere göre yayımladığı pompa fiyatları. İlçeye ve markaya göre küçük farklar olabilir.</p>")
        urls.append(page(f"/akaryakit/{slug(r['ad'])}/", f"{r['ad']} benzin ve motorin fiyatı {tr_date(fd)} | Enflasyonmetre", f"{r['ad']} güncel akaryakıt fiyatları: benzin {lt(r['b'])}, motorin {lt(r['m'])}, LPG {lt(r.get('l'))}. {tr_date(fd)} pompa fiyatları, 50 litrelik depo tutarı.", body, [("Akaryakıt", "/akaryakit/")], [faq_ld(qa)], zayif=r["ad"] not in BUYUK))

    # İstanbul: iki yaka tek sayfada
    AV, AN = (next((r for r in fr if r["ad"] == x), None) for x in ("İstanbul Avrupa", "İstanbul Anadolu"))
    if AV and AN:
        f_ = AV["b"] - AN["b"]; uc_, ph_ = (AN, AV) if f_ > 0 else (AV, AN)
        cum = "İki yakada benzin aynı fiyatta." if abs(f_) < .005 else f"Benzin {uc_['ad'].split()[1]} yakasında litrede {fmt(abs(f_))} TL daha ucuz, 50 litrelik depoda {fmt(abs(f_) * 50)} TL fark ediyor."
        qa = [("İstanbul'da benzin kaç TL?", f"{tr_date(fd)} itibarıyla Avrupa yakasında {lt(AV['b'])}, Anadolu yakasında {lt(AN['b'])}."), ("İstanbul'da motorin kaç TL?", f"{tr_date(fd)} itibarıyla Avrupa yakasında {lt(AV['m'])}, Anadolu yakasında {lt(AN['m'])}."),
              ("İstanbul'da depo kaç TL'ye dolar?", f"50 litre benzin Avrupa yakasında {fmt(50 * AV['b'])} TL, Anadolu yakasında {fmt(50 * AN['b'])} TL tutar.")]
        D_ = sorted(((t, x["ad"].split()[1], y, e, n) for x in (AV, AN) for t, y, e, n in akaryakit.degisim(FG, x["ad"])), reverse=True)[:16]
        body = (f"<h1>İstanbul benzin, motorin ve LPG fiyatı</h1><p class='lead'>{tr_date(fd)} itibarıyla benzin Avrupa yakasında <b>{lt(AV['b'])}</b>, Anadolu yakasında <b>{lt(AN['b'])}</b>. {cum}</p>"
                f"<table><tr><th>Yakıt</th><th><a href='/akaryakit/istanbul-avrupa/'>Avrupa</a></th><th><a href='/akaryakit/istanbul-anadolu/'>Anadolu</a></th><th>Fark</th></tr>" + "".join(f"<tr><td>{n}</td><td>{lt(AV.get(k))}</td><td>{lt(AN.get(k))}</td><td>{fmt(abs(AV[k] - AN[k])) + ' TL' if AV.get(k) and AN.get(k) else '-'}</td></tr>" for k, n in akaryakit.YAKIT) + "</table>"
                f"<h2>İstanbul ile diğer büyük şehirler</h2><table><tr><th>İl</th><th>Benzin</th><th>Motorin</th><th>50 litre benzin</th></tr>" + "".join(f"<tr><td><a href='/akaryakit/{slug(r['ad'])}/'>{E(r['ad'])}</a></td><td>{lt(r['b'])}</td><td>{lt(r['m'])}</td><td>{fmt(50 * r['b'])} TL</td></tr>" for r in sorted((r for r in fr if r["ad"] in ("İstanbul Avrupa", "İstanbul Anadolu", "Ankara", "İzmir", "Bursa", "Kocaeli", "Antalya")), key=lambda r: r["b"])) + "</table>"
                + (f"<h2>İstanbul'da son fiyat değişimleri</h2><table><tr><th>Tarih</th><th>Yaka</th><th>Yakıt</th><th>Yeni</th><th>Fark</th></tr>" + "".join(f"<tr><td>{' '.join(tr_date(t).split()[:2])}</td><td>{k}</td><td>{y}</td><td>{fmt(n)} TL</td><td><span class='{'up' if n > e else 'down'}'>{'+' if n > e else '-'}{fmt(abs(n - e))} TL</span></td></tr>" for t, k, y, e, n in D_) + "</table>" if D_ else "")
                + faq_html(qa) + "<p class='kucuk'>Kaynak: Petrol Ofisi'nin illere göre yayımladığı pompa fiyatları. İlçeye ve markaya göre küçük farklar olabilir.</p>")
        urls.append(page("/akaryakit/istanbul/", f"İstanbul benzin ve motorin fiyatı {tr_date(fd)} | Enflasyonmetre", f"İstanbul akaryakıt fiyatları iki yaka yan yana: benzin Avrupa {lt(AV['b'])}, Anadolu {lt(AN['b'])}. Motorin, LPG ve 50 litrelik depo tutarı.", body, [("Akaryakıt", "/akaryakit/")], [faq_ld(qa)]))

# market sayfaları
LV = D.get("marketLevel") or []
CMP = D.get("compare") or []
import math as _m
_nl = defaultdict(list)
for c in CMP:
    if len(c["p"]) < 3: continue
    q_ = {m: normal_f(c["n"], c["i"], m, p) for m, p in c["p"].items()}; o_ = sum(map(_m.log, q_.values())) / len(q_)
    for m, p in q_.items(): _nl[m].append(_m.log(p) - o_)
LVN = {m: round(100 * _m.exp(sum(v) / len(v)), 1) for m, v in _nl.items()}   # sıralamanın indirimden arındırılmış hali
if len(LV) > 1:
    names = [x["m"] for x in LV]
    qa = [("En ucuz market hangisi?", f"{tr_date(LAST)} itibarıyla en az üç zincirde satılan aynı ürünlerde fiyat düzeyi en düşük zincir {E(LV[0]['m'])}: zincirler ortalamasının %{fmt(100 - LV[0]['v'], 1)} altında."),
          ("Karşılaştırma nasıl yapılıyor?", "Yalnızca aynı marka ve aynı gramajdaki ürünler karşılaştırılır. Her ürünün zincirdeki fiyatı, o ürünün ortalama fiyatına bölünür ve geometrik ortalama alınır. Şubeler İstanbul Kadıköy çevresindendir."),]
    kz = defaultdict(int); kn = 0      # en az üç zincirde satılan aynı ürünlerde birincilik sayısı
    for c in CMP:
        if len(c["p"]) < 3 or max(c["p"].values()) - min(c["p"].values()) < .01: continue
        kn += 1
        for m_, f_ in c["p"].items():
            if f_ - min(c["p"].values()) < .01: kz[m_] += 1
    TEMEL = ["Süt", "Yumurta", "Ayçiçek yağı", "Şeker", "Un", "Pirinç", "Makarna", "Yoğurt", "Kırmızı et", "Tavuk", "Tereyağı", "Çay", "Deterjan", "Tuvalet kağıdı"]
    tsat = ""
    for i_ in TEMEL:
        en = {}
        for p in tek_birim(i_, prods.get(i_, [])):
            if p["id"].startswith("mf:") and p.get("u") and p["m"] in names and p["u"] < en.get(p["m"], (9e9,))[0]: en[p["m"]] = (p["u"], p.get("un", ""))
        if len(en) < 3: continue
        dus = min(v[0] for v in en.values())
        tsat += f"<tr><td><a href='/urun/{slug(i_)}/'>{E(BASLIK.get(i_, i_))}</a> <small>TL/{E(next(iter(en.values()))[1])}</small></td>" + "".join(f"<td>{('<b class=down>' + fmt(en[m][0]) + '</b>' if en[m][0] - dus < .005 else fmt(en[m][0])) if m in en else '-'}</td>" for m in names) + "</tr>"
    ek_ = "" if not tsat else "<h2>Temel ürünlerde hangi market ucuz?</h2><p>Her zincirdeki en düşük kilo, litre ya da adet fiyatı. Yeşil olan o satırın en ucuzudur; marka ve kalite farklı olabilir.</p><div class='kay'><table><tr><th>Ürün</th>" + "".join(f"<th>{E(m)}</th>" for m in names) + f"</tr>{tsat}</table></div>"
    if kn: ek_ = f"<h2>Kaç üründe en ucuz?</h2><p>En az üç zincirde satılan ve fiyatı farklı olan {kn} aynı üründe, en düşük fiyatın kimde olduğunu saydık. Eşitlikte iki zincire de yazılır.</p><table><tr><th>Market</th><th>En ucuz olduğu ürün</th></tr>" + "".join(f"<tr><td>{E(m)}</td><td>{n}</td></tr>" for m, n in sorted(kz.items(), key=lambda x: -x[1])) + "</table>" + ek_
    yok_ = [z for sl, z in ZSLUG.items() if z not in names and eski_sayfa(f"market/{sl}")]
    if yok_: ek_ += "<p>" + " · ".join(f"{E(z)} fiyatları bugün alınamadı, <a href='/market/{slug(z)}/'>son liste {tr_date(eski_sayfa('market/' + slug(z))[1])} tarihli</a>." for z in yok_) + "</p>"
    body = (f"<h1>Hangi market daha ucuz? {len(LV)} zincirin sıralaması</h1><p class='lead'>{qa[0][1]}</p><table><tr><th>Market</th><th>Bugünkü raf fiyatı (100 = ortalama)</th><th>Normal fiyatla</th><th>Karşılaştırılan ürün</th></tr>"
            + "".join(f"<tr><td><a href='/market/{slug(x['m'])}/'>{E(x['m'])}</a></td><td>{fmt(x['v'], 1)}</td><td>{fmt(LVN.get(x['m'], x['v']), 1)}</td><td>{x['n']}</td></tr>" for x in LV) + f"</table><p>Normal fiyat, geçici indirim ve zamlar çıkarılmış fiyattır: ürünün son {NHF} haftada en çok gün geçerli olan fiyatı. Birinci sütun bugün nerede ucuz olduğunu, ikincisi hangi zincirin genelde ucuz olduğunu gösterir. <a href='/metodoloji/#indirim'>Nasıl hesaplıyoruz?</a></p>" + ek_ + faq_html(qa))
    urls.append(page("/market/", f"Hangi market daha ucuz? En ucuz market sıralaması {LAST[:4]} | Enflasyonmetre", f"En ucuz market bugün {LV[0]['m']}: aynı ürünlerde ortalamanın %{fmt(100 - LV[0]['v'], 1)} altında. BİM, A101, Şok, Migros, CarrefourSA, Tarım Kredi ve Hakmar yan yana.", body, extra_ld=[faq_ld(qa)]))
    for k, x in enumerate(LV):
        m = x["m"]
        own = [f for f in CMP if m in f["p"] and len(f["p"]) > 1]
        win = sorted((f for f in own if f["p"][m] == min(f["p"].values()) and max(f["p"].values()) > f["p"][m] and max(f["p"].values()) < 3 * f["p"][m]), key=lambda f: f["p"][m] / max(f["p"].values()))
        cnt = sum(1 for p in D["products"] if p["m"] == m)
        rows = "".join(f"<tr><td><a {ub(f['n'], f['i'], m)}>{E(f['n'])}</a></td><td>{fmt(f['p'][m])} TL</td><td>{fmt(max(f['p'].values()))} TL</td><td>%{fmt((1 - f['p'][m] / max(f['p'].values())) * 100, 0)}</td></tr>" for f in win[:10])
        yon = "altında" if x["v"] < 100 else "üstünde"
        PL = defaultdict(list)
        for u_ in FU.values():
            if m in u_["f"] and not (u_["i"] not in HAYVAN and re.search(r"\b(köpek|kedi)\b", u_["n"].lower())): PL[u_["i"]].append((u_["f"][m][1], u_["f"][m][2], u_["f"][m][3], u_["n"]))
        lis = cip_ = ""; say_ = 0
        for g_, gn_ in sorted(GROUPS.items()):
            if g_ == "02": continue
            sat_ = "".join(f"<tr><td><a {ub(n_, i_, m)}>{E(n_)}</a></td><td>{fmt(f_)} TL</td><td>{fmt(b_) + ' TL/' + E(c_) if b_ else '-'}</td></tr>" for i_ in sorted(PL, key=lambda i_: (i_ not in ONEMLI, i_)) if ITEM_GROUP.get(i_) == g_ for f_, b_, c_, n_ in sorted(PL[i_], key=lambda x: x[1] or 9e9)[:4 if i_ in ONEMLI else 2])
            if sat_: say_ += sat_.count("<tr>"); cip_ += f"<a href='#g{g_}'>{E(gn_)}</a>"; lis += f"<h3 id='g{g_}'>{E(gn_)}</h3><table{' data-g=8' if sat_.count('<tr>') > 11 else ''}><tr><th>Ürün</th><th>{E(m)} fiyatı</th><th>Birim fiyat</th></tr>{sat_}</table>"
        body = (f"<h1>{E(m)} fiyat listesi</h1><p class='lead'>{E(m)}, aynı ürünlerde zincirler ortalamasının %{fmt(abs(100 - x['v']), 1)} {yon}. {len(LV)} zincir içinde en ucuzdan pahalıya {k + 1}. sırada. Sıralama {x['n']} ortak ürüne göre. Bu zincirde {cnt} fiyat takip ediliyor.</p>")
        if rows: body += f"<h2>{E(m)} zincirinde en avantajlı {len(win[:10])} ürün</h2><table><tr><th>Ürün</th><th>{E(m)}</th><th>En pahalı zincir</th><th>Fark</th></tr>{rows}</table>"
        if lis: body += f"<h2>{E(m)} fiyat listesi, {tr_date(LAST)}</h2><p>Her kalemde birim fiyatı en düşük ürünler, toplam {say_} satır. Tamamını <a href='/fiyatlar/'>fiyat arama</a> sayfasında bulabilirsin.</p><div class='cip'>{cip_}</div>{lis}"
        ms = series.get(("market", m))
        if ms: body += hist_table(ms)
        body += "<h2>Diğer marketler</h2><p>" + " · ".join(f"<a href='/market/{slug(n)}/'>{E(n)}</a>" for n in names if n != m) + "</p>"
        urls.append(page(f"/market/{slug(m)}/", f"{m} fiyat listesi {LAST[:4]}: güncel {m} fiyatları | Enflasyonmetre", f"{m} fiyat listesi, {tr_date(LAST)}: {say_} ürünün güncel raf fiyatı. {m}, aynı ürünlerde zincirler ortalamasının %{fmt(abs(100 - x['v']), 1)} {yon}.", body, [("Marketler", "/market/")]))

# otomatik sepet: (ad, kalem, ürün adında geçmeli, geçmemeli, kişi başı aylık miktar)
SEPET = [("Domates salçası","Domates salçası","","",.4),("Makarna","Makarna","","",.8),("Pirinç","Pirinç","","",.9),("Bulgur","Bakliyat","bulgur","",.5),("Kırmızı mercimek","Bakliyat","mercimek","yeşil",.4),("Nohut","Bakliyat","nohut","",.3),
 ("Un","Un","","",.8),("Ayçiçek yağı","Ayçiçek yağı","","",.8),("Şeker","Şeker","","",.6),("Çay","Çay ve kahve","çay","bardak|soğuk|yeşil|bitki|süzen|demlik|poşet",.35),("Süt","Süt","","",4),("Yoğurt","Yoğurt","","laktozsuz|meyveli|çocuk",2.5),
 ("Beyaz peynir","Peynir","","",.6),("Yumurta","Yumurta","","",20),("Siyah zeytin","Zeytin","","",.35),("Bütün tavuk","Tavuk","","",1.2),("Kuru soğan","Taze sebze","soğan","",1.2),("Elma","Taze meyve","elma","",1.8),
 ("Çamaşır deterjanı","Deterjan","","",.6),("Tuvalet kağıdı","Tuvalet kağıdı","","",6)]
sepet = []
for ad, kalem, inc, exc, q in SEPET:
    o = [p for p in prods.get(kalem, []) if p["id"].startswith("mf:") and p.get("u") and p.get("p") and inc in tl_lower(p["n"]) and not any(x in tl_lower(p["n"]) for x in exc.split("|") if x)]
    if len({p["m"] for p in o}) >= 2:
        sepet.append({"k": ad, "q": q, "s": [{"n": p["n"], "m": p["m"], "p": p["p"], "z": normal_f(p["n"], p["i"], p["m"], p["p"]), "b": round(p["p"] / p["u"], 4)} for p in o]})
if len(sepet) >= 12:
    gec, gec_ay = satirlar(LAST)
    tpl = open("sepet.html", encoding="utf-8").read().replace("/*VERI*/[]", json.dumps(sepet, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")).replace("/*GECMIS*/[]", json.dumps(gec, ensure_ascii=False))
    tpl += f"<p class='foot'>{tr_date(LAST)} fiyatlarıdır; İstanbul Kadıköy çevresindeki şubelerden alınır. Paketler tam olarak hesaplanır, bu yüzden bazı ürünler bir aydan uzun yetebilir. Miktarlar ortalama tüketime göredir, almadan önce raf fiyatını kontrol et.<br>Geçmiş tutarlar tahmindir: bugünkü sepet, TÜİK'in gıda ve alkolsüz içecekler endeksindeki değişimle geriye götürülür; son açıklanan ay {gec_ay}. O günün raf fiyatları değildir. Kişi başı miktarlarda TÜRK-İŞ'in kadın, erkek ve çocuk için ayrı hesapladığı gıda tutarlarının oranı kullanılır.</p>"
    urls.append(page("/sepet/", "Otomatik market sepeti: en ucuz alışveriş listesi | Enflasyonmetre", f"Kadın, erkek ve çocuk sayısını yaz, {len(sepet)} ürünlük aylık sepetini en ucuz marketlerden kuralım. Aynı sepet geçen ay ve geçen yıl kaç paraydı, gör.", tpl))

# fiyat arama
def statik_liste(n=120):
    """JavaScript çalışmadan da görünen liste: en çok markette satılan ürünler."""
    L = sorted((x for x in FU.values() if len(x["f"]) >= 3), key=lambda x: (-len(x["f"]), x["n"]))[:n]
    G = defaultdict(list)
    for x in L: G[ITEM_GROUP.get(x["i"], "")].append(x)
    o = f"<h2>En çok markette satılan {len(L)} ürünün fiyatı</h2><p>{tr_date(LAST)} fiyatları. Yalnızca en az üç zincirde aynı marka ve gramajla satılan ürünler listelenir.</p>"
    for g_ in sorted(G):
        o += f"<h3>{E(GROUPS.get(g_, 'Diğer'))}</h3><table><tr><th>Ürün</th><th>En ucuz</th><th>En pahalı</th><th>Market</th></tr>"
        for x in sorted(G[g_], key=lambda x: (x["i"], x["n"])):
            f = sorted(x["f"].values(), key=lambda f: f[1])
            o += f"<tr><td><a {ub(x['n'], x['i'])}>{E(x['n'])}</a></td><td>{fmt(f[0][1])} TL ({E(f[0][0])})</td><td>{fmt(f[-1][1])} TL ({E(f[-1][0])})</td><td>{len(f)}</td></tr>"
        o += "</table>"
    return o
def fiyat_karti(u):
    """Tarayıcıdaki satır çizimiyle aynı yapı (fiyatlar.html, kart)."""
    n, i, r, f, *_ = u; fk = f[-1][1] - f[0][1]
    return (f"<article class='pc'><a class='pa' {ub(n, i)}><span class='im'><svg aria-hidden='true'><use href='/assets/ikon.svg?v={IKV}#{r}'/></svg></span><span class='pn'><b>{E(n)}</b><small>"
            + (f"{len(f)} markette, en ucuz {E(f[0][0])}" if len(f) > 1 else E(f[0][0])) + f"</small></span><span class='pf_'><b>{fmt(f[0][1])} TL</b>" + (f"<small>en pahalı {fmt(f[-1][1])}</small>" if fk > .004 else "<small>hepsinde aynı</small>" if len(f) > 1 else "")
            + f"</span></a><button class='ekle' type='button' data-l='{E(n + '|' + i)}' data-p='{f[0][1]}' aria-label='Listeme ekle'>+</button></article>")
def fiyat_sayfasi():
    cok = sorted((u for u in _U if len(u[3]) > 1 and u[3][-1][1] < 3 * u[3][0][1]), key=lambda u: (u[1] not in ONEMLI, -len(u[3]), u[0]))
    ek_ = defaultdict(int)
    for u in _EKU:
        for f in u[3]: ek_[f[0]] += 1
    return (open("fiyatlar.html", encoding="utf-8").read().replace("__IKV__", IKV).replace("__COK__", tam_(len(cok))).replace("__TOP__", tam_(len(_U) + len(_EKU))).replace("__TAR__", tr_date(LAST))
            .replace("__EKM__", json.dumps(ek_, ensure_ascii=False)).replace("__KART__", "".join(map(fiyat_karti, cok[:12]))))
def tam_(n): return f"{n:,}".replace(",", ".")
urls.append(page("/listem/", "Alışveriş listem | Enflasyonmetre", "Eklediğin ürünler hangi markette kaça geliyor? Üyelik gerekmez, listen bu tarayıcıda kalır.", open("templates/listem.html", encoding="utf-8").read(), zayif=True))
urls.append(page("/fiyatlar/", f"Market fiyatları karşılaştırma ve sorgulama, {tr_date(LAST)} | Enflasyonmetre", "Market fiyat sorgulama: ürün adını yaz, BİM, A101, Şok, Migros, CarrefourSA, Tarım Kredi ve Hakmar fiyatlarını yan yana gör.", fiyat_sayfasi() + statik_liste()))

# fiş okuma ve üye sayfası (fis_acik.txt varsa yayında)
GIZ_FIS = """<h2>Fiş okuma</h2><p>Yüklediğin fiş fotoğrafı okunmak üzere Google Gemini veya Mistral servisine gönderilir. Bu servislerin ücretsiz sürümleri gelen görselleri ürünlerini geliştirmek için kullanabilir. @@RES@@ Kart numarası, ad ve telefon gibi bilgilerin üstünü kapatmanı öneririz.</p>
<p>Fişteki market, tarih, ürün, adet ve fiyat bilgisi ile seçersen şehrin, üyelik bilgilerinle eşleştirilmeden saklanır ve sitede "İzmir'den bir okur bunu şu fiyata almış" biçiminde gösterilebilir. Fiş analizi sayfasındaki "Son fişlerin" bölümünden fişi silersen bu kayıt da silinir. Son fişlerin kendi tarayıcında saklanır. Fişini yayınlamayı kabul edersen fotoğrafı (karaladığın yerler kapalı olarak), ürünleri, tarihi, marketi, adının baş harfi, şehrin ve notun onaydan sonra herkese açık yayınlanır. İzni istediğin an fişi yayından kaldırarak geri alabilirsin. Sayfadan çıkarsan sonucu bulabilmen için sunucuda 6 saat bekletilir.</p>
<h2>Üyelik</h2><p>Üye olursan adın, soyadın, e-posta adresin, şehrin, verirsen telefon numaran ve kaydettiğin fişlerin ürün, tutar, market ve tarih bilgileri saklanır. Bu bilgiler hesabını açmak ve sana harcama analizi göstermek için kullanılır, üçüncü kişilere satılmaz. Kayıtlar Google altyapısında, yurt dışındaki sunucularda tutulabilir. Şifren okunabilir biçimde saklanmaz. Hesabım sayfasından tek tek fişlerini veya hesabının tamamını silebilirsin. Silinen hesabın bilgileri hemen kaldırılır.</p>
"""
FIS = os.path.exists("fis_acik.txt")
YAYIN = os.path.exists("yayin_acik.txt")
RL = (open("relay_fis.txt").read().strip() if os.path.exists("relay_fis.txt") else "")
ZF = [z for z in ("BİM", "A101", "Şok", "Migros", "CarrefourSA", "Tarım Kredi", "Hakmar", *EK) if any(p["m"] == z for p in D["products"])]
if FIS:
    _z = ", ".join(ZF[:-1]) + " ve " + ZF[-1]
    _q = [("Market fişi yapay zeka ile nasıl okunur?", "Fişin fotoğrafını çekip yüklersin. Yapay zeka kısaltılmış ürün adlarını açar, adet ve tutarları ayırır. Ardından ürünler günlük market fiyatlarıyla karşılaştırılır."),
          ("Fiş analizi ücretli mi?", "Hayır, ücretsizdir. Fişi analiz etmek için üyelik gerekmez. Fişlerini kaydetmek ve harcama geçmişini görmek için ücretsiz üye olman yeterli."),
          ("Hangi marketlerin fişini yükleyebilirim?", f"Her marketin fişini yükleyebilirsin. Karşılaştırma {_z} fiyatlarıyla yapılır."),
          ("Fiş fotoğrafım saklanıyor mu?", ("Yalnızca saklama kutusunu işaretlersen saklarız. " if os.path.exists("resim_acik.txt") else "Fotoğrafı biz saklamayız. ") + "Fişteki market, tarih, ürün ve fiyatlar kim olduğun yazılmadan saklanır. Fotoğraf okunması için Google Gemini veya Mistral servisine gönderilir ve bu servisler görseli ürünlerini geliştirmek için kullanabilir. Kart numarası, ad ve telefon gibi bilgilerin üstünü kapatmanı öneririz."),
          ("Sonuç neden fişteki toplamla aynı değil?", "Aynısı ya da muadili listemizde bulunan ürünler hesaba katılır. Fiyatlar bugüne ve İstanbul Kadıköy çevresindeki şubelere aittir, kendi şubende farklı olabilir.")]
    _ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Fiş analizi", "url": SITE + "/fis/", "applicationCategory": "FinanceApplication", "operatingSystem": "Web", "inLanguage": "tr", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"}, "description": "Market fişini yapay zeka ile okur, aynı alışverişin diğer marketlerdeki tutarını gösterir."}
    import hashlib
    _s = lambda h: re.sub(r'src="/assets/(\w+)\.js"', lambda m: f'src="/assets/{m[1]}.js?v={hashlib.md5(open(f"assets/{m[1]}.js", "rb").read()).hexdigest()[:8]}"', h)
    urls.append(page("/fis/", "Yapay zeka ile fiş analizi: hangi market ucuz? | Enflasyonmetre", "Market fişini yükle, yapay zeka okusun. Aynı alışverişin BİM, A101, Şok, Migros ve diğer marketlerdeki tutarını gör, harcamanı takip et.", _s(open("fis.html", encoding="utf-8").read()).replace("__RELAY__", RL).replace("__MARKET__", _z).replace("__DEVAM__", "1" if os.path.exists("devam_acik.txt") else "0").replace("__YAYIN__", "1" if YAYIN else "0").replace("__RESIM__", '<label class="rz"><input type="checkbox" id="frz"><span>Fiş fotoğrafımın, okumayı iyileştirmek için saklanmasına izin veriyorum (isteğe bağlı).</span></label>' if os.path.exists("resim_acik.txt") else "") + faq_html(_q), extra_ld=[faq_ld(_q), _ld]))
    if YAYIN:
        os.makedirs("yonetim", exist_ok=True)   # onay ekranı: istatistik kodu yok, anahtar adres çubuğundan hemen silinir
        open("yonetim/index.html", "w", encoding="utf-8").write(_s('''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><title>Onay ekranı</title><script>try{localStorage.setItem("enf_ben","1")}catch(e){}document.cookie="enf_ben=1;path=/;max-age=31536000;SameSite=Lax;Secure"</script><link rel="stylesheet" href="/assets/style.css"></head><body><main><div class="wrap"><h1>Onay ekranı</h1><div id="yn"><p>Yükleniyor...</p></div></div></main><script src="/assets/fisler.js"></script><script src="/assets/yonetim.js"></script><script>yonetimKur("__RELAY__")</script></body></html>''').replace("__RELAY__", RL))
    page("/hesabim/", "Fişlerim ve harcamalarım | Enflasyonmetre", "Kaydettiğin fişler, harcama trendin, en çok aldıkların ve fiyat uyarıların.", _s(open("hesabim.html", encoding="utf-8").read()).replace("__RELAY__", RL))
    _h = open("hesabim/index.html", encoding="utf-8").read(); open("hesabim/index.html", "w", encoding="utf-8").write(_h.replace("index,follow,max-image-preview:large", "noindex", 1).replace(SNIP, SNIP_R))   # kişisel sayfa
else:
    for d in ("fis", "hesabim"): shutil.rmtree(d, ignore_errors=True)

# metodoloji ve gizlilik
nfiyat, nurun = len(D["products"]), len({p["id"].split("|")[0] if p["id"].startswith("mf:") else p["id"] for p in D["products"]})
tam = lambda n: f"{n:,}".replace(",", ".")
urls.append(page("/metodoloji/", "Metodoloji: endeks nasıl hesaplanıyor? | Enflasyonmetre", "Fiyatlar nereden geliyor, endeks nasıl hesaplanıyor, resmi TÜFE'den farkı ne? Veri kaynakları, ağırlıklar ve sınırlar.",
    f"""<h1>Metodoloji</h1><p class='lead'>{tr_date(LAST)} itibarıyla {len(all_items)} kalemde {tam(nurun)} ürün için {tam(nfiyat)} fiyat izleniyor. Bunlar endekste kullanılan ürünlerdir. Zincirlerin geniş listeleriyle birlikte <a href='/fiyatlar/'>fiyat aramada</a> {tam(len(_U) + len(_EKU))} ürün var.</p>
<h2>Veri kaynakları</h2><p>Market fiyatları kamuya açık market fiyatı verilerinden, akaryakıt fiyatları Petrol Ofisi'nin il listesinden alınır. Elektrik, su, doğal gaz, ulaşım ve benzeri kalemlerde resmi tarifeler ve haber kaynakları kullanılır; bir tarife değişikliği en az iki kaynakta doğrulanmadan işlenmez.{' ' + ' ve '.join(EK) + ' fiyatları zincirin kendi internet sitesinden alınır, karşılaştırmalarda kullanılır ama endeks hesabına girmez.' if EK else ''}{' Okurların okuttuğu market fişlerindeki fiyatlar da kullanılır: son ' + str(zincir.FIS_GUN) + ' güne ait, toplamı tutan ve olağan aralıktaki fiyatlar, o marketin fiyatını kendimiz toplamıyorsak tarihiyle birlikte karşılaştırmaya eklenir. Bu fiyatlar da endeks hesabına girmez.' if FIS else ''}</p>
<h2>Kalem endeksi</h2><p>Her ürünün birim fiyatı (kg, litre veya adet) kendi önceki fiyatıyla karşılaştırılır. Kalem endeksi bu oranların geometrik ortalamasıyla zincirlenir (Jevons yöntemi).</p>
<h2>Genel endeks</h2><p>Kalemler, TÜİK'in 2026 harcama grubu ağırlıklarıyla birleştirilir (Laspeyres yöntemi). Sosyal grup endekslerinde o grubun harcama ağırlıkları kullanılır. Baz tarih {tr_date(M['base'])} = 100'dür.</p>
<h2 id='indirim'>İndirimden arındırılmış fiyat</h2><p>Bir ürün üç günlüğüne %30 inip eski fiyatına dönüyorsa hayat ucuzlamış sayılmaz. Bu yüzden her market fiyatı için ayrıca bir normal fiyat hesaplıyoruz: o günün {NHF} hafta öncesi ile {NHF} hafta sonrası arasında en çok gün geçerli olan fiyat. Kısa kampanya normal fiyatı değiştirmez. Yeni fiyat dönemin çoğunda geçerli kalırsa normal fiyat olur. Zamma ve indirime aynı kural uygulanır, yani hesap tek yöne kaymaz.</p><p>Taze meyve ve sebzede fiyat hava ve hasatla gerçekten değiştiği için bu süre üç gündür. Kira, akaryakıt, elektrik gibi market dışı kalemler olduğu gibi kalır.</p><p>{tr_date(LAST)} itibarıyla raf fiyatlarıyla genel endeks {fmt(gen['v'])}, indirimden arındırılmış endeks {fmt(AGEN[-1]['v'])}. Son günlerin değerleri yeni ölçüm geldikçe düzelebilir.{' Kayıt ' + tr_date(GEC['d'][0]) + ' tarihinde başladı; bu kadar kısa kayıtta sonuç, seçilen süreye göre yarım puan kadar oynuyor. Bu yüzden ön sonuç sayılmalı. Kayıt 45 günü geçince süre iki haftaya çıkar.' if NON else ''} Mutfak masrafı, market sıralaması ve fiyat geçmişi sayfalarındaki normal fiyatlar aynı yöntemle bulunur. Kalem, harcama grubu ve sosyal grup endeksleri raf fiyatlarıyla hesaplanır.</p>
<h2>Eksik veri</h2><p>Bir ürün o gün okunamazsa fiyatı, kalemin o günkü ortalama değişimiyle tahmin edilir. Ürün geri geldiğinde gerçek fiyat bu tahminle karşılaştırılır.</p>
<h2>Şüpheli değişimler</h2><p>Bir ürünün fiyatı bir günde %{SINIR} veya daha fazla değişirse ve bu fiyatı daha önce görmediysek, değişimi ertesi günkü ölçüm doğrulayana kadar zam ve indirim listelerine almayız. Kampanyası bitip eski fiyatına dönen ürünleri ayrıca işaretleriz.</p>
<h2>Sınırlar</h2><p>Bu site resmi istatistik değildir. Market fiyatları ağırlıklı olarak İstanbul'daki şubelere aittir ve seri henüz yenidir. Resmi enflasyon için TÜİK'in açıklamalarına bakılmalıdır.</p>"""))
urls.append(page("/gizlilik/", "Gizlilik ve çerezler | Enflasyonmetre", "Enflasyonmetre hangi verileri topluyor, hangi çerezleri kullanıyor, reklam ve istatistik çerezleri nasıl kapatılır?",
    """<h1>Gizlilik ve çerezler</h1><p class='lead'>Bu sayfa, siteyi ziyaret ettiğinde hangi verilerin işlendiğini açıklar.</p>
<h2>Ziyaret istatistikleri</h2><p>Site Google Analytics kullanır. Ölçüm kodu sayfada ilk hareketinden (dokunma, kaydırma) ya da 15 saniyeden sonra yüklenir; otomatik tarayıcılar sayılmaz. Google Analytics çerezler aracılığıyla ziyaret edilen sayfa, cihaz türü ve yaklaşık konum gibi bilgileri toplar. Ayrıca her ziyarette sayfa adresi, geldiğin sitenin adı, cihaz türü (telefon ya da bilgisayar), gezilen sayfa sayısı ve sitede geçen süre site sahibine bildirilir. Bu bildirimde IP adresi, ad ya da seni tanıtan başka bir bilgi yer almaz.</p>
<h2>Döviz, altın ve trafik bilgisi</h2><p>Ana sayfada ve döviz altın sayfasında tarayıcın rakamları doğrudan kur ve altın verisi sağlayan bir servisten ve İstanbul Büyükşehir Belediyesi'nden alır. Bu sırada, her internet bağlantısında olduğu gibi, IP adresin bu iki sunucuya ulaşır. İstanbul trafik arşivi için her 15 dakikada bir, siteyi gezen tek bir ziyaretçinin tarayıcısı İBB'nin açık yol yoğunluğunu alıp arşivimize iletir; bu kayıtta sana ya da konumuna ait bilgi yoktur. Telefonda yalnızca Wi-Fi bağlantısında çalışır, mobil internetini kullanmaz. Broşür sayfaları da GitHub sunucusundan yüklenir. Biz bu isteklere kişisel bilgi eklemeyiz.</p>
<h2>Pinti AI (fiyat asistanı)</h2><p>Net sorular cihazında yanıtlanır. Ötekilerde soru metni, anlaşılması için Google Gemini veya Mistral servisine gönderilir; bu servislerin ücretsiz sürümleri gelen metinleri ürünlerini geliştirmek için kullanabilir. Maaş ve kira gibi 1.000 ve üstü tutarlar, e-posta adresleri ve telefon numaraları gönderilmeden önce metinden çıkarılır. Tarayıcında rastgele bir numara saklanır, yalnızca soru sınırı için kullanılır. Soru metnini kaydetmeyiz; yalnızca gün, soru türü (örneğin fiyat ya da maaş), sorulan ürün adı ve cevap bulunup bulunmadığı kişiyle eşleştirilmeden kaydedilir.</p>
<h2>İletişim formu</h2><p>Forma yazdığın ad, e-posta ve mesaj yalnızca sana yanıt vermek için kullanılır.</p>
@@FIS@@<h2>Reklamlar</h2><p>Site, reklam göstermek için Google AdSense kodu kullanır. Google dahil üçüncü taraf satıcılar, bu siteye ve başka sitelere yaptığın önceki ziyaretlere göre reklam göstermek için çerez kullanabilir. Kişiselleştirilmiş reklamları <a href="https://www.google.com/settings/ads" rel="nofollow">Google Reklam Ayarları</a> sayfasından, diğer satıcılarınkini <a href="https://www.aboutads.info" rel="nofollow">aboutads.info</a> adresinden kapatabilirsin. Ayrıntı: <a href="https://policies.google.com/technologies/partner-sites" rel="nofollow">Google iş ortağı sitelerden gelen bilgileri nasıl kullanır</a>.</p>
<h2>Çerezleri kapatmak</h2><p>Çerezleri tarayıcı ayarlarından silebilir veya engelleyebilirsin. Google Analytics için <a href="https://tools.google.com/dlpage/gaoptout" rel="nofollow">Google'ın devre dışı bırakma eklentisi</a> de kullanılabilir.</p>
<h2>Soruların için</h2><p><a href="/iletisim/">İletişim formundan</a> yazabilirsin.</p>""".replace("@@FIS@@", GIZ_FIS if FIS else "").replace("@@RES@@", "Fotoğrafı yalnızca saklama kutusunu işaretlersen, okumayı iyileştirmek için özel bir klasörde saklarız." if os.path.exists("resim_acik.txt") else "Fotoğrafı saklamayız.")))

# iletişim sayfası
RELAY = open("relay.txt").read().strip() if os.path.exists("relay.txt") else ""
form = f"""<h1>İletişim</h1><p class='lead'>Soru, öneri veya hata bildirimi için yazabilirsin. Mesajın doğrudan bana ulaşır.</p>
<form id="cf" class="cf"><label>Adın<input name="name" maxlength="100"></label><label>E-posta adresin<input name="email" type="email" maxlength="200"></label>
<label>Mesajın<textarea name="message" rows="6" required minlength="2" maxlength="5000"></textarea></label>
<input name="hp" class="hp" tabindex="-1" autocomplete="off"><button type="submit">Gönder</button><p id="cfok"></p></form>
<script>document.getElementById('cf').addEventListener('submit',function(e){{e.preventDefault();var f=e.target,d=new URLSearchParams(new FormData(f));d.append('s','enflasyonmetre.online');
var o=document.getElementById('cfok');o.textContent='Gönderiliyor...';fetch('{RELAY}',{{method:'POST',mode:'no-cors',body:d}}).then(function(){{f.reset();o.textContent='Teşekkürler, mesajın ulaştı.';}}).catch(function(){{o.textContent='Gönderilemedi, lütfen tekrar dene.';}});}});</script>"""
urls.append(page("/iletisim/", "İletişim | Enflasyonmetre", "Soru, öneri, hatalı fiyat bildirimi veya basın talebi için Enflasyonmetre iletişim formu.", form))

# ana sayfadaki statik özet (panelin altında)
chg = sorted((r for (t, n), v in series.items() if t == "kalem" for r in [v[-1]] if r["d"] == LAST and abs(r["c"]) >= 0.01), key=lambda r: -abs(r["c"]))[:10]
gt = "".join(f"<tr><td><a href='{p}'>{E(n)}</a></td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for n, p, r in group_rows if r)
qa = [("Bugün enflasyon endeksi kaç?", f"{tr_date(LAST)} itibarıyla Enflasyonmetre genel endeksi {fmt(gen['v'])} ({tr_date(M['base'])} = 100). Bir önceki güne göre {deg(gen['c'])}. Geçici indirim ve zamlar çıkarılınca endeks {fmt(AGEN[-1]['v'])}.{NON}"),
      ("Enflasyonmetre resmi enflasyon mudur?", "Hayır. Bağımsız bir göstergedir. Resmi tüketici fiyat endeksini TÜİK her ay açıklar."),
      ("Veriler ne sıklıkla güncellenir?", f"Fiyatlar her gün {SAAT}'da otomatik toplanır. Şu anda {tam(nurun)} ürün için {tam(nfiyat)} fiyat izleniyor.")]
if len(LV) > 1: qa.append(("En ucuz market hangisi?", f"Aynı ürünlerde fiyat düzeyi en düşük zincir {E(LV[0]['m'])}. <a href='/market/'>Market karşılaştırmasının tamamı</a>."))

# son okutulan fişlerden: "İzmir'den bir okur şunu şu fiyata aldı"
def ilden(s):
    if not s: return "Bir okur"
    u = [c for c in s.lower().replace("i̇", "i") if c in "aıoueiöü"][-1]; return s + "'" + ("t" if s[-1] in "fstkçşhp" else "d") + ("a" if u in "aıou" else "e") + "n bir okur"
def okur_html(n):
    L = zincir.son_okutulan(n)
    if not L: return ""
    def sat(t, m, il, u, p, em, ep):
        f = f"Aynısı bugün en ucuz {E(em)} marketinde {fmt(ep)} TL." if em and ep < p - .004 else "Bugünkü en ucuz fiyattan da uygun." if em and p < ep - .004 else ""
        return f"<div class='ok_'><small>{tr_date(t)}, {E(ilden(il))}</small><b>{E(u)}</b><span>{E(m)} marketinden <strong>{fmt(p)} TL</strong>'ye almış. {f}</span></div>"
    return "<h2>Son okutulan fişlerden</h2><p>Okurların kendi fişlerinden gelen gerçek fiyatlar.</p><div class='oks'>" + "".join(sat(*x) for x in L) + "</div>"
if FIS and YAYIN: urls.append(page("/fisler/", "Yayınlanan market fişleri: kim nerede ne ödedi? | Enflasyonmetre", "Okurların yayınladığı gerçek market fişleri: ne aldılar, kaça aldılar, başka markette kaça gelirdi? Sen de fişini yayınla, yorum yap.", _s(open("fisler.html", encoding="utf-8").read()).replace("__OKUR__", okur_html(12)).replace("__RELAY__", RL), zayif=True))
# günün öne çıkanları: önce evde en çok alınan gıda, yüzdeden çok cebe etkisi
TEMEL_G = set("Süt|Yumurta|Ekmek|Tavuk|Kırmızı et|Ayçiçek yağı|Zeytinyağı|Şeker|Un|Pirinç|Makarna|Çay ve kahve|Peynir|Tereyağı|Yoğurt|Bakliyat|Taze sebze|Taze meyve|Domates|Salatalık|Balık|Zeytin|Margarin|Domates salçası|Patlıcan|Havuç|Limon|Portakal|Mandalina|Üzüm|Ispanak".split("|"))
def etki(p): return (p["i"] not in TEMEL_G, -abs(p["p"] - p["p"] / (1 + p["ch"] / 100)))
def onceki(p): return p["p"] / (1 + p["ch"] / 100)
dg = [p for p in DEG if not p["not_"].startswith("dün")]
def sec(a, n):
    """Her kalemden ve art arda aynı zincirden en çok birkaç ürün: liste tek markete dönmesin."""
    out, k, m = [], set(), defaultdict(int)
    for lim in (3, 99):
        for p in a:
            if len(out) < n and p["i"] not in k and m[p["m"]] < lim: out.append(p); k.add(p["i"]); m[p["m"]] += 1
    return out
ucuz = sec(sorted((p for p in dg if p["ch"] <= -3), key=etki), 6)
zam = sec(sorted((p for p in dg if p["ch"] >= 3 and not (p["not_"] == "kampanya bitti")), key=etki), 6)
def en_ucuzu(p):
    """Bugün aynı ürünü daha ucuza satan başka market varsa söyle: 'günün indirimi' en ucuz fiyat sanılmasın."""
    f = min((v for v in FU.get(p["id"].split("|")[0], {"f": {}})["f"].values()), key=lambda v: v[1], default=None)
    return f"en ucuzu {E(f[0])}, {fmt(f[1])} TL" if f and f[1] < p["p"] - .004 else ""
def kr(p, cls=""):
    e_ = en_ucuzu(p)
    return f'<a class="kr {cls}" {ub(p["n"], p["i"], p["m"])}>{resim(p["i"], p["n"])}<span class="pn"><b>{E(p["n"])}</b><small>{E(p["m"])}{"; " + e_ if e_ else ""}</small></span><span class="pf_"><b>{fmt(p["p"])} TL</b><small><s>{fmt(onceki(p))}</s> <em>{"%" + fmt(abs(p["ch"]), 0)} {"düştü" if p["ch"] < 0 else "arttı"}</em></small></span></a>'
def graf(s, ince=()):
    v = [r["v"] for r in s][-60:]; v2 = [r["v"] for r in ince][-60:]; lo, hi = min(v + v2), max(v + v2); pad = max((hi - lo) * .2, .1); lo -= pad; hi += pad
    X = lambda i: 20 + i * (520 / max(len(v) - 1, 1)); Y_ = lambda a: 170 - (a - lo) / (hi - lo) * 140
    pts = " ".join(f"{X(i):.1f},{Y_(a):.1f}" for i, a in enumerate(v))
    ince_ = f'<polyline points="{" ".join(f"{X(i):.1f},{Y_(a):.1f}" for i, a in enumerate(v2))}" fill="none" stroke="#b4b4bb" stroke-width="2.5" stroke-linejoin="round"/>' if v2 else ""
    et = range(len(v)) if len(v) <= 8 else [0, len(v) // 2, len(v) - 1]
    return (f'<svg viewBox="0 0 560 215" role="img" aria-label="Genel endeks {tr_date(s[-len(v)]["d"])} ile {tr_date(s[-1]["d"])} arasında {fmt(v[0])} değerinden {fmt(v[-1])} değerine geldi"><path d="M20 {Y_(100):.1f}H540" stroke="#7d8494" stroke-width="2" stroke-dasharray="4 6"/>{ince_}<polyline points="{pts}" fill="none" stroke="#dc0005" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{X(len(v)-1):.1f}" cy="{Y_(v[-1]):.1f}" r="7" fill="#dc0005"/>'
            + "".join(f'<text x="{X(i):.1f}" y="{Y_(v[i]) + (26 if i and v[i] < v[i - 1] - (hi - lo) * .15 else -14):.1f}" text-anchor="{"start" if i == 0 else "end" if i == len(v) - 1 else "middle"}" font-family="Kaynak,Georgia" font-size="15" font-weight="700" fill="#14161f">{fmt(v[i])}</text><text x="{X(i):.1f}" y="205" text-anchor="{"start" if i == 0 else "end" if i == len(v) - 1 else "middle"}" font-family="Kaynak,Georgia" font-size="14" fill="#555b6b">{" ".join(tr_date(s[-len(v) + i]["d"]).split()[:2])}</text>' for i in et) + "</svg>")
# --- aranan konulara özel sayfalar ---
qa_ana = qa
def degisen(path, h1, title, desc, liste, artan):
    fiil = "zamlandı" if artan else "ucuzladı"
    M_ = defaultdict(list)
    kbit = [p for p in liste if p["not_"] == "kampanya bitti"] if artan else []
    for p in liste:
        if p not in kbit: M_[p["m"]].append(p)
    if kbit and len(kbit) == len(liste): kbit = []; [M_[p["m"]].append(p) for p in liste]
    if liste:
        b = liste[0]
        qa = [(f"Bugün en çok ne {fiil}?", f"{tr_date(LAST)} itibarıyla {E(b['n'])}, {E(b['m'])} zincirinde %{fmt(abs(b['ch']), 0)} {fiil}: {fmt(onceki(b))} TL yerine {fmt(b['p'])} TL."),
              (f"Hangi markette kaç ürün {fiil}?", ", ".join(f"{E(m)} {len(a)} ürün" for m, a in sorted(M_.items(), key=lambda x: -len(x[1]))) + "."),
              ("Bu liste ne zaman güncellenir?", f"Fiyatlar her gün {SAAT}'da toplanır ve bir önceki ölçümle karşılaştırılır. Liste İstanbul Kadıköy çevresindeki şubelerin fiyatlarına dayanır, raf fiyatı şubeye göre değişebilir.")]
        g = f"<p class='lead'>{tr_date(LAST)}: takip edilen ürünlerden {len(liste)} tanesi {fiil}. En büyük değişim %{fmt(abs(b['ch']), 0)} ile {E(b['n'])} ({E(b['m'])}).</p>"
        govde = f"<h2>En çok {'zamlanan' if artan else 'ucuzlayan'} ürünler</h2><div class='kart'>" + "".join(kr(p, "zam" if artan else "") for p in sec(liste, 12)) + "</div>"
        bolum = [(slug(m), f"{m}: {len(a)} ürün {fiil}", m, a) for m, a in sorted(M_.items(), key=lambda x: -len(x[1]))] + ([("kampanya-bitti", f"Kampanyası biten {len(kbit)} ürün", "Kampanyası bitenler", kbit)] if kbit else [])
        govde = "<div class='cip'>" + "".join(f"<a href='#{s_}'>{E(k_)} ({len(a)})</a>" for s_, _, k_, a in bolum) + "</div>" + govde
        for s_, b_, m, a in bolum:
            govde += f"<h2 id='{s_}'>{E(b_)}</h2><table><tr><th>Ürün</th><th>Önceki</th><th>Şimdi</th><th>Değişim</th></tr>" + "".join(f"<tr><td><a {ub(p['n'], p['i'], p['m'])}>{E(p['n'])}</a></td><td>{fmt(onceki(p))} TL</td><td>{fmt(p['p'])} TL</td><td>{pct(p['ch'])}{' <small>' + p['not_'] + '</small>' if p['not_'] else ''}</td></tr>" for p in a) + "</table>"
        kb = sum(p["not_"] == "kampanya bitti" for p in liste); bk = [p for p in bekleyen if (p["ch"] > 0) == artan]
        govde += "<h2>Listeyi nasıl okumalı?</h2><p>" + (f"Bugün zamlı görünen {kb} ürün aslında kampanyası biten, eski fiyatına dönen ürün. Yanlarında \"kampanya bitti\" yazıyor. " if artan and kb else "") + f"Daha önce görmediğimiz, %{SINIR} ve üstündeki değişimler ertesi günkü ölçüm de doğrulayana kadar listeye girmez." + (f" Bugün doğrulama bekleyen {len(bk)} ürün var." if bk else "") + " Kampanya ve gerçek zam ayrımını <a href='/yazilar/kampanya-bitince-fiyat/'>bu yazıda</a> anlattık.</p>"
        govde += faq_html(qa); ld = [faq_ld(qa)]
    else:
        g, govde, ld = f"<p class='lead'>{tr_date(LAST)} ölçümünde takip edilen ürünlerde belirgin bir {'zam' if artan else 'indirim'} yok.</p>", "", []
    urls.append(page(path, title, desc, f"<h1>{h1}</h1>{g}{govde}", extra_ld=ld))
tum = DEG
degisen("/indirimler/", "Bugün marketlerde hangi ürünler ucuzladı?", f"Bugünkü market indirimleri, {tr_date(LAST)} | Enflasyonmetre", "Zincir marketlerde bugün ucuzlayan ürünler: önceki fiyat, yeni fiyat ve indirim oranı.", sorted((p for p in tum if p["ch"] < 0), key=lambda p: (p["not_"].startswith("dün"), p["ch"])), False)
degisen("/zamlananlar/", "Bugün marketlerde hangi ürünler zamlandı?", f"Bugün zamlanan ürünler, {tr_date(LAST)} | Enflasyonmetre", "Bugün hangi ürüne zam geldi? Zincir marketlerde fiyatı artan ürünler, eski ve yeni fiyat. Kampanyası bitenler ayrıca işaretli.", sorted((p for p in tum if p["ch"] > 0), key=lambda p: (p["not_"] != "", -p["ch"])), True)

# iki zincirin aynı ürünlerdeki fiyatı
ZN = [z for z in ("BİM", "A101", "Şok", "Migros", "CarrefourSA", "Tarım Kredi", "Hakmar", *EK) if any(z in x["f"] for x in FU.values())]
cift = []
for i_, a in enumerate(ZN):
    for b in ZN[i_ + 1:]:
        o = [(x["n"], x["f"][a][1], x["f"][b][1], x["i"]) for x in FU.values() if a in x["f"] and b in x["f"]]
        o = [x for x in o if max(x[1], x[2]) < 3 * min(x[1], x[2])]
        if len(o) < 10: continue
        ta, tb = sum(x[1] for x in o), sum(x[2] for x in o)
        na, nb = sum(x[1] < x[2] - .004 for x in o), sum(x[2] < x[1] - .004 for x in o)
        cift.append((a, b, o, ta, tb, na, nb, f"/karsilastir/{slug(a)}-{slug(b)}/"))
MI = {"BİM": "mi", "A101": "mi", "Şok": "mu", "Migros": "mu", "CarrefourSA": "mı", "Tarım Kredi": "mi", "Hakmar": "mı", "Happy Center": "mı"}
for a, b, o, ta, tb, na, nb, yol in cift:
    soru = f"{a} {MI.get(a, 'mi')} {b} {MI.get(b, 'mi')} daha ucuz?"
    u_, p_ = (a, b) if ta <= tb else (b, a); f_ = abs(ta - tb); y_ = f_ / max(ta, tb) * 100
    ayni = len(o) - na - nb
    sonuc = f"{tr_date(LAST)} itibarıyla iki markette de satılan {len(o)} aynı ürünün toplamı {a} için {fmt(ta)} TL, {b} için {fmt(tb)} TL. " + (f"{u_}, %{fmt(y_, 1)} daha ucuz." if y_ >= .05 else "Toplam tutar aynı.")
    qa = [(soru, sonuc),
          ("Kaç üründe hangi market daha ucuz?", f"{a} {na} üründe, {b} {nb} üründe daha ucuz. {ayni} üründe fiyat aynı."),
          ("Karşılaştırma nasıl yapılıyor?", "Yalnızca aynı marka ve aynı gramajdaki ürünler karşılaştırılır. Market markalı ürünler karşılaştırmaya girmez. Fiyatlar İstanbul Kadıköy çevresindeki şubelerdendir.")]
    sat = "".join(f"<tr><td><a {ub(n, k)}>{E(n)}</a></td><td>{'<b class=down>' if x < y - .004 else ''}{fmt(x)} TL{'</b>' if x < y - .004 else ''}</td><td>{'<b class=down>' if y < x - .004 else ''}{fmt(y)} TL{'</b>' if y < x - .004 else ''}</td><td>{fmt(abs(x - y))} TL</td></tr>" for n, x, y, k in sorted(o, key=lambda z: -abs(z[1] - z[2]) / max(z[1], z[2])))
    dig = [c for c in cift if (a in c[:2] or b in c[:2]) and c[7] != yol]
    urls.append(page(yol, f"{soru} {len(o)} üründe karşılaştırma | Enflasyonmetre", f"{a} ve {b} fiyatları yan yana: {len(o)} aynı üründe {u_} %{fmt(y_, 1)} daha ucuz. Ürün ürün fiyat farkları, her gün güncel.",
        f"<h1>{E(soru)}</h1><p class='lead'>{E(sonuc)}</p><div class='iky'><div{' class=az' if ta <= tb else ''}><b>{fmt(ta)} TL</b>{E(a)}, {len(o)} aynı ürün</div><div{' class=az' if tb < ta else ''}><b>{fmt(tb)} TL</b>{E(b)}, {len(o)} aynı ürün</div></div><h2>Aynı ürünlerin fiyatı</h2><table><tr><th>Ürün</th><th>{E(a)}</th><th>{E(b)}</th><th>Fark</th></tr>{sat}</table>" + faq_html(qa) + "<h2>Diğer karşılaştırmalar</h2><p class='pop'>" + "".join(f"<a href='{c[7]}'>{E(c[0])} ve {E(c[1])}</a>" for c in dig) + "</p>", [("Karşılaştır", "/karsilastir/")], [faq_ld(qa)], zayif="Happy Center" in (a, b)))
def kars_form():
    Z = [z for z in ZN if any(z in c[:2] for c in cift)]; sc = lambda i, s: f"<select id='{i}'>" + "".join(f"<option{' selected' if z == s else ''}>{E(z)}</option>" for z in Z) + "</select>"
    yl = json.dumps({"|".join(sorted(c[:2])): c[7] for c in cift}, ensure_ascii=False)
    return f"""<div class='kutu'><div class='sec2'><label>Birinci market{sc('k1', cift[0][0])}</label><label>İkinci market{sc('k2', cift[0][1])}</label><button class='btn' type='button' id='kg'>Karşılaştır</button></div><p id='kn' role='status' style='margin:10px 0 0' hidden></p></div>
<script>(function(){{var Y={yl},$=function(i){{return document.getElementById(i)}};$('kg').onclick=function(){{var y=Y[[$('k1').value,$('k2').value].sort().join('|')]||Y[[$('k2').value,$('k1').value].join('|')]||Y[[$('k1').value,$('k2').value].join('|')];if(y)location.href=y;else{{$('kn').hidden=false;$('kn').textContent=$('k1').value==$('k2').value?'İki farklı market seç.':'Bu iki markette karşılaştıracak kadar ortak ürün yok.'}}}}}})()</script>"""
if cift:
    urls.append(page("/karsilastir/", f"Market karşılaştırma {LAST[:4]}: BİM, A101, Migros, CarrefourSA | Enflasyonmetre", "BİM, A101, Şok, Migros, CarrefourSA, Tarım Kredi ve Hakmar'ı ikişer ikişer karşılaştır. Aynı ürünlerde hangisi daha ucuz, gör.",
        "<h1>İki marketi karşılaştır</h1><p class='lead'>İki markette de satılan aynı ürünlerin toplam fiyatı. Satıra dokununca ürün ürün farkı görürsün.</p>" + kars_form() + "<table><tr><th>Marketler</th><th>Aynı ürün</th><th>Daha ucuz olan</th><th>Fark</th></tr>" + "".join(f"<tr><td><a href='{c[7]}'>{E(c[0])} ve {E(c[1])}</a></td><td>{len(c[2])}</td><td>{E(c[0] if c[3] <= c[4] else c[1])}</td><td>%{fmt(abs(c[3] - c[4]) / max(c[3], c[4]) * 100, 1)}</td></tr>" for c in cift) + "</table>"))

# aylık mutfak masrafı: sepet sayfasındaki hesabın aynısı
if len(sepet) >= 12:
    import math
    def tutar(n, a="p"):
        """a='p': bugünkü raf fiyatı, a='z': indirimden arındırılmış fiyat"""
        return sum(min(max(1, math.ceil(v["q"] * n / o["b"] - .1)) * o[a] for o in v["s"]) for v in sepet)
    EV = [("1 kişi", 1), ("Çift (1 kadın, 1 erkek)", 2), ("3 kişi (çift ve 1 çocuk)", 2.59), ("4 kişi (çift ve 2 çocuk)", 3.18), ("5 kişi (çift ve 3 çocuk)", 3.77)]
    yil = dict(map(tuple, gec)).get("1 yıl önce"); ay1 = dict(map(tuple, gec)).get("1 ay önce")
    T4 = tutar(3.18)
    import resmi as _rs; ASG_ = f"Bu, {max(_rs.ASGARI)} net asgari ücretinin yaklaşık %{fmt(T4 / _rs.ASGARI[max(_rs.ASGARI)][0] * 100, 0)} kadarı."
    qa = [("4 kişilik ailenin aylık temel market masrafı ne kadar?", f"{tr_date(LAST)} fiyatlarıyla, en ucuz marketlerden alınan {len(sepet)} temel ürünün bir aylık tutarı yaklaşık {tam(round(T4))} TL."),
          ("1 kişinin aylık mutfak masrafı ne kadar?", f"Aynı liste tek kişi için {tam(round(tutar(1)))} TL tutuyor. Tek kişi kişi başına daha çok öder, çünkü paketler bölünmez: salça, yağ ve deterjan bir aydan uzun gider."),
          ("2 kişinin aylık mutfak masrafı ne kadar?", f"İki yetişkin için {tam(round(tutar(2)))} TL. Kişi başına {tam(round(tutar(2) / 2))} TL eder; tek kişiye göre kişi başı tasarruf {tam(round(tutar(1) - tutar(2) / 2))} TL."),
          ("Bu tutar neleri kapsıyor?", "Kapsadıkları: " + ", ".join(E(v["k"].lower()) for v in sepet) + ". Kırmızı et, ekmek, atıştırmalık, içecek ve dışarıda yemek dahil değildir; gerçek mutfak masrafı bunlarla daha yüksektir.")]
    sat = "".join(f"<tr><td>{a}</td><td>{tam(round(tutar(n)))} TL</td><td>{tam(round(tutar(n, 'z')))} TL</td>" + (f"<td>{tam(round(tutar(n, 'z') * ay1))} TL</td><td>{tam(round(tutar(n, 'z') * yil))} TL</td>" if yil and ay1 else "") + "</tr>" for a, n in EV)
    urls.append(page("/mutfak-masrafi/", f"Aylık mutfak masrafı ne kadar? {tr_date(LAST)} | Enflasyonmetre", f"1, 2, 3, 4 ve 5 kişilik evler için aylık temel market masrafı. 4 kişilik ailede en ucuz sepet {tam(round(T4))} TL. Geçen yılla karşılaştır.",
        f"<h1>Aylık mutfak masrafı ne kadar?</h1><p class='lead'>4 kişilik bir aile için en ucuz marketlerden kurulan {len(sepet)} ürünlük temel sepet {tr_date(LAST)} itibarıyla <b>{tam(round(T4))} TL</b>. Geçici indirim ve zamlar çıkarılınca {tam(round(tutar(3.18, 'z')))} TL. {ASG_}</p><h2>Kişi sayısına göre aylık tutar</h2><table><tr><th>Ev</th><th>Bugün rafta</th><th>Normal fiyatla</th>{'<th>1 ay önce (tahmini)</th><th>1 yıl önce (tahmini)</th>' if yil and ay1 else ''}</tr>{sat}</table><p>Normal fiyat, geçici indirim ve zamlar çıkarılmış fiyattır; aylık bütçe yaparken onu esas al. Eski tutarlar bu normal tutardan TÜİK gıda enflasyonuyla geriye doğru hesaplanan tahminlerdir. Son açıklanan ay: {gec_ay}.</p><h2>Açlık sınırı neden bundan yüksek?</h2><p>TÜRK-İŞ'in açlık sınırı, dört kişilik ailenin dengeli beslenmesi için gereken aylık gıda harcamasıdır: Kasım 2026'da 39.508 TL. O hesapta et, sebze, meyve ve ekmek dahil bütün öğünler var. Buradaki tutar ise yalnızca {len(sepet)} temel ürünün en ucuz fiyatıdır, açlık sınırının yerine geçmez.</p><p><a class='btn' href='/sepet/'>Kendi sepetini oluştur</a></p>" + faq_html(qa), extra_ld=[faq_ld(qa)]))

# gıda enflasyonu
TG = json.load(open("tufe_gida.json", encoding="utf-8")); A_ = TG["aylik"]; sonay = max(A_)
AYAD = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
def ayyaz(k): return f"{AYAD[int(k[5:]) - 1]} {k[:4]}"
yg = 1.0
for k in sorted(A_)[-12:]: yg *= 1 + A_[k] / 100
alti_ay = 1.0
for k in sorted(A_)[-6:]: alti_ay *= 1 + A_[k] / 100
yilbasi = 1.0
for k in A_:
    if k[:4] == sonay[:4]: yilbasi *= 1 + A_[k] / 100
yg = TG['yillik'].get(sonay, (yg - 1) * 100)
gg = latest("grup", next((f"{c} {n}" for c, n in GROUPS.items() if c == "01"), ""))
qa = [("Gıda enflasyonu kaç?", f"TÜİK'e göre {ayyaz(sonay)} ayında gıda ve alkolsüz içecekler aylık %{fmt(A_[sonay])}, yıllık %{fmt(yg)} arttı." if A_[sonay] >= 0 else f"TÜİK'e göre {ayyaz(sonay)} ayında gıda fiyatları aylık %{fmt(-A_[sonay])} geriledi, yıllık artış %{fmt(yg)} oldu."),
      ("6 aylık gıda enflasyonu kaç?", f"{ayyaz(sorted(A_)[-6])} ile {ayyaz(sonay)} arasındaki altı ayda gıda fiyatları TÜİK'e göre toplam %{fmt((alti_ay - 1) * 100)} arttı. Aylık oranlar toplanmaz, üst üste çarpılır; bu yüzden sonuç altı oranın toplamından biraz farklıdır."),
      (f"{sonay[:4]} yılında gıda enflasyonu ne oldu?", f"{sonay[:4]} başından {ayyaz(sonay)} sonuna kadar gıda fiyatları %{fmt((yilbasi - 1) * 100)} arttı. Bir önceki yılın aynı ayına göre artış %{fmt(yg)}."),
      ("Enflasyonmetre'nin gıda endeksi TÜİK'ten farklı mı?", "Evet. TÜİK ayda bir açıklar ve çok daha geniş bir sepeti ve daha fazla ili kapsar. Enflasyonmetre her gün, zincir marketlerin İstanbul'daki fiyatlarını izler. Resmi istatistik değildir, günlük yönü görmeye yarar.")]
g = f"<h1>Gıda enflasyonu kaç?</h1><p class='lead'>{qa[0][1]}" + (f" Enflasyonmetre'nin günlük gıda endeksi {tr_date(gg['d'])} itibarıyla {fmt(gg['v'])}, günlük değişim {pct(gg['c'])}." if gg else "") + "</p>"
g += "<h2>Aylık gıda enflasyonu (TÜİK)</h2><table><tr><th>Ay</th><th>Önceki aya göre</th></tr>" + "".join(f"<tr><td>{ayyaz(k)}</td><td>{pct(A_[k])}</td></tr>" for k in sorted(A_, reverse=True)[:24]) + "</table>"
g += "<h2>Yıllık gıda enflasyonu (TÜİK)</h2><table><tr><th>Dönem</th><th>Önceki yılın aynı ayına göre</th></tr>" + (f"<tr><td>{ayyaz(sonay)}</td><td>{pct(yg)}</td></tr>") + "".join(f"<tr><td>{ayyaz(k)}</td><td>{pct(TG['yillik'][k])}</td></tr>" for k in sorted(TG["yillik"], reverse=True) if k != sonay) + "</table><p>Kaynak: TÜİK Tüketici Fiyat Endeksi, gıda ve alkolsüz içecekler ana grubu.</p>" + faq_html(qa)
urls.append(page("/gida-enflasyonu/", f"Gıda enflasyonu {ayyaz(sonay)}: aylık ve yıllık oran | Enflasyonmetre", f"{ayyaz(sonay)} gıda enflasyonu aylık %{fmt(A_[sonay])}, yıllık %{fmt(yg)}. TÜİK verileri ay ay ve her gün güncellenen market fiyatları.", g, extra_ld=[faq_ld(qa)]))

urls.append(page("/hakkinda/", "Hakkında: Enflasyonmetre nedir, kim yapıyor? | Enflasyonmetre", "Enflasyonmetre nedir, fiyatlar nereden geliyor, siteyi kim yapıyor? Bağımsız ve ücretsiz günlük fiyat takip sitesi.",
    f"""<h1>Enflasyonmetre hakkında</h1><p class='lead'>Enflasyonmetre, Türkiye'de fiyatların günden güne nasıl değiştiğini gösteren bağımsız ve ücretsiz bir sitedir.</p>
<h2>Ne yapıyoruz?</h2><p>Her gün {SAAT}'da {tam(nurun)} ürünün fiyatını otomatik topluyoruz. Bu fiyatlardan günlük bir endeks hesaplıyor, aynı ürünün hangi markette daha ucuz olduğunu gösteriyor ve en ucuz sepeti kuruyoruz.</p>
<h2>Fiyatlar nereden geliyor?</h2><p>Market fiyatları kamuya açık market fiyatı verilerinden, akaryakıt fiyatları Petrol Ofisi'nin il listesinden alınır. Resmi enflasyon oranları TÜİK'e aittir. Ayrıntı <a href='/metodoloji/'>metodoloji sayfasında</a>.</p>
<h2>Neye dikkat etmelisin?</h2><p>Market fiyatları İstanbul Kadıköy çevresindeki şubelerdendir, senin şubende farklı olabilir. Endeks {tr_date(M['base'])} tarihinde başladı ve resmi istatistik değildir.</p>
<h2>Kim yapıyor?</h2><p>Siteyi <a href='https://sinandemir.net/' rel='author'>Sinan Demir</a> hazırlıyor. Kıdemli teknik proje yöneticisi ve iş analisti. Yaklaşık 13 yıldır bankacılık, finansal teknoloji, spor teknolojileri ve yazılım alanlarında çalışıyor. Anadolu Üniversitesi İşletme mezunu, PSM (Professional Scrum Master) sertifikası var.</p>
<h2>Verileri kullanmak istersen</h2><p>Gazeteciler, araştırmacılar ve içerik üretenler sitedeki hesapları kaynak gösterip bağlantı vererek alıntılayabilir. Güncel rakamlar ve hazır özet <a href='/basin/'>basın ve veri sayfasında</a>. Soru, düzeltme ve veri talebi için <a href='/iletisim/'>bize yaz</a>.</p>""", extra_ld=[{"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/hakkinda/", "mainEntity": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/", "jobTitle": "Kıdemli Teknik Proje Yöneticisi ve İş Analisti", "alumniOf": {"@type": "CollegeOrUniversity", "name": "Anadolu Üniversitesi"}}}]))
import ozgun
urls += ozgun.uret(page, tr_date, LAST, fmt, tl_lower, FU, GEC, NT, NR, yabanci, ub, faq_ld, faq_html, LV)
import resmi
urls += alanlar.uret(page, tr_date, LAST, fmt, tl_lower, D, _U, _EKU, NZ, ITEM_GROUP, ub, faq_ld, faq_html, FG if fr else {}, MAG, slug, resmi.ASGARI)
import bilet
urls += bilet.uret(page, tr_date, LAST, fmt, faq_ld, faq_html)
import piyasa
urls += piyasa.uret(page, tr_date, faq_ld, faq_html)
import trafik, cihaz_sayfa
cihaz_sayfa.uret(open('relay_fis.txt').read().strip())
urls += trafik.uret(page, tr_date, faq_ld, faq_html)
import basin
urls.append(basin.uret(page, tr_date, LAST, fmt, M, gen, FG if fr else None, fr))

# --- fiyat asistanı: ziyaretçi soru yazar, rakamları tarayıcıda bu veriyle assets/asistan-beyin.js hesaplar ---
import asistan
if SOR: urls += asistan.uret(page, D, M, LAST, fr, FG if fr else {"p": {}, "ilk": LAST}, sepet, gec if len(sepet) >= 12 else [], gen, ITEM_GROUP, tr_date)
qa = qa_ana
def renk(c): return "#ffdcd9" if c > .005 else "#d5f5e3" if c < -.005 else "#f1f4f8"
def degis(c): return "değişmedi" if abs(c) < .005 else f'%{fmt(abs(c))} {"arttı" if c > 0 else "azaldı"}'
gs = series[("genel", "Web TÜFE (genel)")]
band = [(fmt(gen["v"]), f"genel endeks, {tr_date(M['base'])} = 100"), ("%" + fmt(abs(gen["c"])), "günlük " + ("artış" if gen["c"] > .005 else "düşüş" if gen["c"] < -.005 else "değişim"))]
if LV: band.append((E(LV[0]["m"]), f"en ucuz zincir, ortalamanın %{fmt(100 - LV[0]['v'], 1)} altında"))
if ist: band.append((fmt(ist["b"]), f"TL, benzinin litresi, {E(ist['ad'])}"))
mn, mx = (LV[0]["v"], LV[-1]["v"]) if LV else (0, 1)
import resmi as _r
nu_, nz_ = (len({p["n"] + p["m"] for p in DEG if (p["ch"] < 0) == k and not p["not_"].startswith("dün")}) for k in (True, False))
nu_, nz_ = (sum((p["ch"] < 0) == k for p in DEG) for k in (True, False))   # /indirimler/ ve /zamlananlar/ ile aynı sayı
hizli = [x for x in ("Süt", "Yumurta", "Elma", "Tavuk", "Ayçiçek yağı", "Peynir", "Deterjan")]
kutu_ = piyasa.kutular() + [piyasa.trafik()] + ([f"<a href='/akaryakit/'><span>Benzin</span><b>{fmt(ist['b'])} TL</b><i>{E(ist['ad'])}</i></a>"] if ist else []) + ([f"<a href='/market/'><span><u class='gn_'>En </u><u class='bh_'>ucuz market</u></span><b>{E(LV[0]['m'])}</b><i>%{fmt(100 - LV[0]['v'], 1)} daha ucuz</i></a>"] if LV else [])
home = f"""<div class="hero"><div><div class="hl_"><h1>Hangi markette kaça?</h1><p>Ürünü yaz. Marketlerdeki fiyatını ve nasıl değiştiğini gör.</p></div>
<div class="hs2"><form class="ara" action="/fiyatlar/" role="search" autocomplete="off"><input name="q" type="search" aria-label="Ürün ara" placeholder="Örneğin elma, süt, deterjan" required><button class="btn">Fiyat ara</button></form>
<p class="hzl">""" + "".join(f'<a href="/fiyatlar/?q={__import__("urllib.parse").parse.quote(tl_lower(x))}">{x}</a>' for x in hizli) + "</p></div></div></div><section class='pys' aria-label='Kur, altın, trafik ve benzin'><div class='hr_'>" + "".join(kutu_) + "</div>" + piyasa.kaynak(tr_date) + """</section>
<div class="wrap">"""
if ucuz or zam:
    home += f'<h2 class="ilk_">Bugün ne değişti?</h2><p class="alt_">{tr_date(LAST)}, önceki güne göre. Ürüne bas, bütün marketleri ve fiyat geçmişini gör.</p><div class="iki">'
    if ucuz: home += "<section><h3>Ucuzlayanlar</h3><div class='kart'>" + "".join(kr(p) for p in ucuz[:5]) + f"</div><a class='hep' href='/indirimler/'>Ucuzlayan {nu_} ürünün hepsi</a></section>"
    if zam: home += "<section><h3>Pahalananlar</h3><div class='kart'>" + "".join(kr(p, "zam") for p in zam[:5]) + f"</div><a class='hep' href='/zamlananlar/'>Pahalanan {nz_} ürünün hepsi</a></section>"
    home += "</div>"
def temel(ad_, item, ara="", yok="organik|laktozsuz"):
    L_ = [p for p in tek_birim(item, prods.get(item, [])) if p["id"].startswith("mf:") and p.get("city") == "İstanbul" and p.get("u") and ara in tl_lower(p["n"]) and not re.search(yok, tl_lower(p["n"]))]
    if not L_: return ""
    p = min(L_, key=lambda p: p["u"]); br = {"l": "litresi", "kg": "kilosu", "adet": "tanesi"}.get(p["un"], p["un"])
    return f"<a {ub(p['n'], item, p['m'])}>{resim(item, p['n'])}<span class='pn'><b>{E(ad_)}</b><small>{E(p['m'])}</small></span><span class='pf_'><b>{fmt(p['u'])} TL</b><small>{br}</small></span></a>"
TM = [x for x in (temel("Süt", "Süt"), temel("Yumurta", "Yumurta"), temel("Ayçiçek yağı", "Ayçiçek yağı"), temel("Şeker", "Şeker"), temel("Un", "Un"), temel("Pirinç", "Pirinç"), temel("Makarna", "Makarna"), temel("Dana kıyma", "Kırmızı et", "kıyma"), temel("Bütün tavuk", "Tavuk", "bütün"), temel("Elma", "Taze meyve", "elma"), temel("Domates", "Taze sebze", "domates"), temel("Patates", "Taze sebze", "patates", "tatlı|dilim|organik")) if x]
import katalog as _kt
home += _kt.serit(E)
home += "<h2>Temel ürünlerin en düşük fiyatı</h2><p class='alt_'>Kilo, litre ya da tane fiyatı en düşük olan ürün ve marketi.</p><div class='tml'>" + "".join(TM) + "</div>"
home += "<div class='iki ust_b'>"
if len(LV) > 1:
    home += f"<section><h2>En ucuz market hangisi?</h2><p class='alt_'>Aynı ürünlerin fiyatı, zincirlerin ortalamasına göre.</p><ol class='sira'>" + "".join(f"<li><a href='/market/{slug(x['m'])}/'><span>{E(x['m'])}</span><b class='{'down' if x['v'] < 99.95 else 'up' if x['v'] > 100.05 else ''}'>{'ortalamada' if abs(x['v'] - 100) < .05 else '%' + fmt(abs(100 - x['v']), 1) + (' ucuz' if x['v'] < 100 else ' pahalı')}</b></a></li>" for x in LV) + "</ol><a class='hep' href='/karsilastir/'>İki marketi karşılaştır</a></section>"
home += f"<section><h2>Günlük enflasyon endeksi</h2><p class='alt_'>{tr_date(M['base'])} gününden beri, geçici indirim ve zamlar çıkarılınca fiyatlar <b>{degis(duz_degis())}</b>. Raftaki fiyatlarla {degis(gen['v'] - 100)}.{NON}</p><div class='graf'>{graf(AGEN, gs)}</div><p class='grn'><span><i></i>İndirimden arındırılmış</span><span><i></i>Raf fiyatı</span></p><a class='hep' href='/metodoloji/#indirim'>Nasıl hesaplıyoruz?</a></section></div>"
home += "<h2>Diğer fiyatlar</h2><div class='arc'><a href='/kozmetik/'><b>Kozmetik ve kişisel bakım</b><span>Aynı krem, şampuan ya da ruj nerede daha ucuz?</span></a>" + "".join(f"<a href='{y}'><b>{a}</b><span>{'Buzdolabından fırına modeller, yeni ev hesabı.' if 'beyaz' in y else 'Bir oda bugün kaça döşenir?'}</span></a>" for a, y in _DAY) + "<a href='/araba-fiyatlari/'><b>Sıfır araba</b><span>En ucuz modeller ve aylık yakıt hesabı.</span></a><a href='/yerli-markalar/'><b>Köklü yerli markalar</b><span>Mehmet Efendi, Vefa, Koska ve diğerleri.</span></a></div>"
home += _r.ana_sayfa(fmt)
if fr: home += "<h2>İlindeki akaryakıt fiyatı</h2>" + il_kutu()
home += "<h2>Alışverişini planla</h2><div class='arc'><a href='/sepet/'><b>En ucuz sepeti kur</b><span>Kaç kişi olduğunuzu yaz, neyi nereden alacağını gösterelim.</span></a>" + ("<a href='/fis/'><b>Fişini yükle</b><span>Aynı alışverişin başka markette kaça geleceğini gör.</span></a>" if FIS else "") + "<a href='/listem/'><b>Alışveriş listem</b><span id='lsv_'>Eklediğin ürünlerin toplamını ve değişimini izle.</span></a><a href='/fiyat-gecmisi/'><b>Fiyat geçmişi</b><span>Bir ürün daha önce kaç liraydı, indirim gerçek mi?</span></a><a href='/1000-tl-ile-ne-alinir/'><b>1.000 TL ile ne alınır?</b><span>Bütçeni yaz, sepete neyin sığdığını gör.</span></a><a href='/ramazan-kolisi/'><b>Ramazan kolisi</b><span>Kendin kurarsan bugünkü tutarını hesapla.</span></a></div>"
pop = [x for x in ("Süt", "Yumurta", "Ekmek", "Tavuk", "Kırmızı et", "Ayçiçek yağı", "Zeytinyağı", "Şeker", "Un", "Pirinç", "Makarna", "Çay ve kahve", "Peynir", "Tereyağı", "Yoğurt", "Deterjan", "Tuvalet kağıdı", "Bebek bezi", "Bebek maması", "Sigara", "Kira", "Elektrik", "Doğalgaz") if latest("kalem", x)]
import resmi
def enucuz(ad_, item, ara="", yok="organik|laktozsuz"):
    L_ = [p for p in tek_birim(item, prods.get(item, [])) if p["id"].startswith("mf:") and p.get("u") and ara in tl_lower(p["n"]) and not re.search(yok, tl_lower(p["n"]))]
    return (ad_, min(p["u"] for p in L_), {"l": "litre"}.get(L_[0]["un"], L_[0]["un"])) if L_ else None
RAF = [x for x in (enucuz("Yumurta", "Yumurta"), enucuz("Süt", "Süt"), enucuz("Ayçiçek yağı", "Ayçiçek yağı"), enucuz("Şeker", "Şeker"), enucuz("Un", "Un"), enucuz("Pirinç", "Pirinç"), enucuz("Makarna", "Makarna"), enucuz("Dana kıyma", "Kırmızı et", "kıyma")) if x]
urls += resmi.uret(page, tr_date, LAST, fmt, faq_ld, faq_html, RAF)
RAF2 = RAF + [x for x in (enucuz("Bütün tavuk", "Tavuk"), enucuz("Beyaz peynir", "Peynir", "beyaz"), enucuz("Tereyağı", "Tereyağı"), enucuz("Domates", "Taze sebze", "domates"), enucuz("Patates", "Taze sebze", "patates", "tatlı|dilim|organik")) if x]
if len(sepet) >= 12: urls.append(resmi.asgari(page, tr_date, LAST, fmt, faq_ld, faq_html, RAF2, T4))
import yazilar
urls += yazilar.uret(page, tr_date, SITE)
home += "<div class='iki ust_b'><section><h2>Sık sorulan sorular</h2><div class='sss'>" + "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in qa) + "</div></section>"
home += "<section><h2>Yazılar</h2><ul class='yzl'>" + "".join(f"<li><a href='/yazilar/{y[0]}/'>{E(y[1])}</a></li>" for y in yazilar.Y[:5]) + "</ul></section></div>"
home += "<details class='dgr'><summary>Bütün fiyat sayfaları</summary><p class='pop'>" + "".join(f"<a href='/urun/{slug(x)}/'>{E(x)} fiyatları</a>" for x in pop) + "".join(f"<a href='{p}'>{E(n)}</a>" for n, p, r in [*group_rows, *soc_rows] if r) + "</p></details>"
home += alt() + f"""<p class="foot">Son güncelleme: {tr_date(LAST)}. Market fiyatları İstanbul Kadıköy çevresindeki şubelerdendir; kaynak kamuya açık market fiyatı verileri. Bu site resmi istatistik değildir.<br>Bu site <a href="https://sinandemir.net/" rel="author">Sinan Demir</a> tarafından yapıldı · <a href="https://sinandemir.net/">sinandemir.net</a></p></div>"""
home_ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Enflasyonmetre", "alternateName": ["Enflasyon Metre", "enflasyonmetre.online"], "url": SITE + "/", "inLanguage": "tr", "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/fiyatlar/?q={q}"}, "query-input": "required name=q"}},
           {"@context": "https://schema.org", "@type": "Organization", "name": "Enflasyonmetre", "url": SITE + "/", "logo": SITE + "/assets/icon-512.png", "founder": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}}, faq_ld(qa),
           {"@context": "https://schema.org", "@type": "Dataset", "name": "Enflasyonmetre günlük fiyat endeksi", "description": "Türkiye için bağımsız günlük tüketici fiyat endeksi: genel, harcama grubu, kalem, market ve sosyal grup bazında.",
            "url": SITE + "/", "inLanguage": "tr", "isAccessibleForFree": True, "dateModified": LAST, "temporalCoverage": M["base"] + "/" + LAST, "spatialCoverage": "Türkiye",
            "creator": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}}]

def cikar(x): return "".join('<script type="application/ld+json">' + json.dumps(y, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for y in x)
def kabuk(path, title, desc, govde, ld=(), robots="index,follow,max-image-preview:large"):
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}"><link rel="alternate" hreflang="tr" href="{SITE}{path}"><link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Enflasyonmetre"><meta property="og:image" content="{OG}"><meta name="twitter:card" content="summary_large_image"><meta name="robots" content="{robots}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/icon-96.png" type="image/png" sizes="96x96"><link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">{FONT}<link rel="stylesheet" href="/assets/style.css?v={CSSV}"><meta name="theme-color" content="#dc0005">{cikar(ld)}
{SNIP}</head><body>
{nav(path)}
<main>{_r.bant(LAST) if path == "/" else ""}{govde}</main>
{ASIS}</body></html>"""
open("index.html", "w", encoding="utf-8").write(kabuk("/", "Enflasyonmetre: günlük enflasyon ve market fiyatları", "Bugün ne ucuzladı, ne pahalandı? Market fiyatları, akaryakıt, en ucuz sepet ve her gün güncellenen enflasyon endeksi.", home, home_ld))
os.makedirs("panel", exist_ok=True)   # hiçbir sayfadan bağlantı verilmez, adresi bilen açar
open("panel/index.html", "w", encoding="utf-8").write(kabuk("/panel/", "Detaylı panel: grafikler ve tüm seriler | Enflasyonmetre", "Bütün fiyat serilerini, harcama gruplarını ve marketleri grafiklerle incelediğin ayrıntılı Enflasyonmetre paneli.", f'<h1 class="hp">Detaylı panel</h1><iframe class="frame" src="{PANEL}" title="Enflasyonmetre detaylı panel" allow="clipboard-write"></iframe>', robots="noindex,nofollow").replace(SNIP, SNIP_R))   # içerik iframe'de: Google'a ve reklama kapalı

# eski adresler: "İ" harfi yanlış çevrilen sayfalar yenisine yönlendirilir
def old_slug(x):
    x = x.lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"): x = x.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", x).strip("-")
for kind, names in (("urun", [x[0] for x in all_items]), ("sosyal", [x[0] for x in soc_rows]), ("grup", [x[0] for x in group_rows])):
    for n in names:
        if old_slug(n) != slug(n):
            p, new = f"{kind}/{old_slug(n)}", f"/{kind}/{slug(n)}/"
            os.makedirs(p, exist_ok=True)
            open(p + "/index.html", "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><title>Yönlendiriliyor</title><link rel="canonical" href="{SITE}{new}"><meta http-equiv="refresh" content="0;url={new}"><a href="{new}">{E(n)}</a></html>')

urls += katalog.uret(D, page, slug, tr_date)

open("404.html", "w", encoding="utf-8").write('<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sayfa bulunamadı | Enflasyonmetre</title><meta name="robots" content="noindex">' + FONT + '<link rel="stylesheet" href="/assets/style.css"></head><body>' + nav("/404") + '<main><div class="wrap"><h1>Sayfa bulunamadı</h1><p>Aradığın sayfa taşınmış olabilir. <a href="/">Ana sayfaya</a> ya da <a href="/urunler/">ürün listesine</a> git.</p></div></main></body></html>')
open("llms.txt", "w", encoding="utf-8").write(f"# Enflasyonmetre\n\n> Türkiye için bağımsız günlük enflasyon endeksi. {tr_date(LAST)}: {fmt(gen['v'])} ({tr_date(M['base'])} = 100). Resmi istatistik değildir.\n\n- [Markete göre ürün fiyatı arama]({SITE}/fiyatlar/)\n- [Ürün fiyatları]({SITE}/urunler/)\n- [Market karşılaştırması]({SITE}/market/)\n- [İl il akaryakıt]({SITE}/akaryakit/)\n- [Bugünkü indirimler]({SITE}/indirimler/)\n- [Zamlanan ürünler]({SITE}/zamlananlar/)\n- [İki marketi karşılaştır]({SITE}/karsilastir/)\n- [Aylık mutfak masrafı]({SITE}/mutfak-masrafi/)\n- [Gıda enflasyonu]({SITE}/gida-enflasyonu/)\n- [Enflasyon hesaplama]({SITE}/enflasyon-hesaplama/)\n- [Enflasyon oranı: TÜİK, ENAG, İTO]({SITE}/enflasyon-orani/)\n- [Emekli ve memur zammı hesaplama]({SITE}/emekli-zammi/)\n- [Asgari ücretle ne alınır]({SITE}/asgari-ucret/)\n- [Kira artış oranı]({SITE}/kira-artis-orani/)\n- [Harcama grupları]({SITE}/gruplar/)\n- [Metodoloji]({SITE}/metodoloji/)\n")

for d in ("market", "karsilastir"):
    for x in sorted(os.listdir(os.path.join(ESKI, d)) if os.path.isdir(os.path.join(ESKI, d)) else []):
        e = eski_sayfa(f"{d}/{x}") if not os.path.exists(f"{d}/{x}") else None
        if not e: continue
        h = e[0] if "noindex" in e[0] else re.sub(r'<script async src="https://(?:pagead2|www\.googletagmanager).*?</head>', lambda m: SNIP + "</head>", e[0], count=1, flags=re.S)
        h = re.sub(r"<header>.*?(?=<main)", lambda m: nav(f"/{d}/{x}/") + "\n", h, count=1, flags=re.S); h = re.sub(r"style\.css\?v=\w+", f"style.css?v={CSSV}", h)
        os.makedirs(f"{d}/{x}"); open(f"{d}/{x}/index.html", "w", encoding="utf-8").write(h); print("eski haliyle kaldı:", d, x, e[1])
        if "noindex" not in h: urls.append(f"{SITE}/{d}/{x}/"); TARIH[urls[-1]] = e[1]
urls = [u for u in urls if u not in NOIDX]
sm = "".join(f"<url><loc>{u}</loc><lastmod>{TARIH.get(u, LAST)}</lastmod></url>" for u in urls)
open("sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(urls), "sayfa dizine açık,", len(NOIDX), "sayfa kapalı")
