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
    s = s.replace("İ", "i").replace("I", "ı").lower()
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

OG = SITE + "/assets/og.png"

def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qa]}

def faq_html(qa):
    return "<h2>Sık sorulan sorular</h2>" + "".join(f"<h3>{E(q)}</h3><p>{a}</p>" for q, a in qa)

def page(path, title, desc, body, crumbs=(), extra_ld=()):
    url = SITE + path
    trail = [("Enflasyonmetre", "/")] + list(crumbs) + [(title.split(" | ")[0], path)]
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(trail)]}] + list(extra_ld)
    more = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for x in lds)
    bc = " / ".join([f'<a href="{u}">{E(t)}</a>' for t, u in crumbs] + [E(title.split(" | ")[0])])
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": url, "dateModified": LAST, "inLanguage": "tr",
          "isPartOf": {"@type": "WebSite", "name": "Enflasyonmetre", "url": SITE + "/"}, "author": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}}
    out = f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Enflasyonmetre"><meta property="og:image" content="{OG}"><meta name="twitter:card" content="summary_large_image"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{more}
{SNIP}</head><body>
<header><a class="logo" href="/"><img src="/assets/logo.svg" alt="" width="26" height="26">Enflasyonmetre</a><nav><a href="/">Canlı panel</a><a href="/urunler/">Ürünler</a><a href="/akaryakit/">Akaryakıt</a><a href="/market/">Marketler</a><a href="/sepet/">Sepet</a><a href="/gruplar/">Gruplar</a><a href="/sosyal/">Sosyal gruplar</a><a href="/iletisim/">İletişim</a></nav></header>
<main><div class="bc">{bc}</div>{body}
<p class="foot">Son güncelleme: {tr_date(LAST)}. Endeks bazı: {tr_date(M["base"])} = 100. Veriler her gün 22:00'de otomatik toplanır.<br>Bu site <a href="https://sinandemir.net/" rel="author">Sinan Demir</a> tarafından yapıldı · <a href="https://sinandemir.net/">sinandemir.net</a><br><a href="/metodoloji/">Metodoloji</a> · <a href="/gizlilik/">Gizlilik</a> · <a href="/iletisim/">İletişim</a></p></main>
</body></html>"""
    p = "." + path
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(out)
    return url

def hist_table(s):
    rows = "".join(f"<tr><td>{tr_date(r['d'])}</td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for r in reversed(s[-30:]))
    return f'<h2>Endeks geçmişi</h2><table><tr><th>Tarih</th><th>Endeks</th><th>Günlük değişim</th></tr>{rows}</table>'

for d in ["urun", "grup", "sosyal", "urunler", "gruplar", "akaryakit", "market"]:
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
               f"Günlük değişim {pct(r['c'])}. " + (f"Bu kalem <a href='/grup/{slug(gname)}/'>{E(gname)}</a> grubunda yer alıyor." if gname else ""))
    if cheapest:
        summary += f" Takip edilen {len(ps)} ürün arasında birim fiyatı en düşük olanı {E(cheapest['n'])} ({E(cheapest.get('m') or '')}): {fmt(cheapest['u'])} TL/{E(cheapest.get('un',''))}."
    summary += "</p>"
    body = f"<h1>{E(item)} fiyatı ve enflasyonu</h1>{summary}"
    if rows:
        body += f"<h2>Güncel {E(item.lower())} fiyatları</h2><table><tr><th>Ürün</th><th>Market</th><th>Şehir</th><th>Fiyat</th><th>Birim fiyat</th></tr>{rows}</table>"
    by_m = defaultdict(list)
    for p in ps:
        if p["id"].startswith("mf:") and p.get("u"):
            by_m[p["m"]].append(p)
    qa = []
    if len(by_m) > 1:
        mr = sorted(((m, min(a, key=lambda p: p["u"]), len(a)) for m, a in by_m.items()), key=lambda x: x[1]["u"])
        body += (f"<h2>En ucuz {E(item.lower())} hangi markette?</h2><table><tr><th>Market</th><th>En düşük birim fiyat</th><th>Ürün</th><th>Takip edilen</th></tr>"
                 + "".join(f"<tr><td><a href='/market/{slug(m)}/'>{E(m)}</a></td><td>{fmt(b['u'])} TL/{E(b.get('un',''))}</td><td>{E(b['n'])}</td><td>{n}</td></tr>" for m, b, n in mr) + "</table>")
        m, b, _ = mr[0]
        qa.append((f"En ucuz {item.lower()} hangi markette?", f"{tr_date(LAST)} itibarıyla takip edilen ürünler arasında birim fiyatı en düşük olan {E(b['n'])}, {E(m)} zincirinde {fmt(b['p'])} TL ({fmt(b['u'])} TL/{E(b.get('un',''))}). Fiyatlar İstanbul'daki şubelere aittir."))
    base_c = r["v"] - s[0]["v"]
    qa.append((f"{item} fiyatı arttı mı?", f"{tr_date(s[0]['d'])} ile {tr_date(r['d'])} arasında {E(item)} endeksi {fmt(s[0]['v'])} değerinden {fmt(r['v'])} değerine geldi; " + ("yükseldi." if base_c > 0.005 else "düştü." if base_c < -0.005 else "değişmedi.")))
    body += hist_table(s) + faq_html(qa)
    rel = [x for x in sorted(ITEM_GROUP) if ITEM_GROUP[x] == g and x != item and latest("kalem", x)][:14]
    if rel:
        body += "<h2>Aynı gruptaki diğer kalemler</h2><p>" + " · ".join(f"<a href='/urun/{slug(x)}/'>{E(x)}</a>" for x in rel) + "</p>"
    path = f"/urun/{slug(item)}/"
    urls.append(page(path, f"{item} fiyatı ve enflasyonu {tr_date(LAST)} | Enflasyonmetre",
                     f"{item} güncel fiyatları ve günlük fiyat endeksi. {tr_date(LAST)} itibarıyla endeks {fmt(r['v'])}, günlük değişim %{fmt(r['c'])}.",
                     body, [("Ürünler", "/urunler/")], [faq_ld(qa)]))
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
if fr:
    fd = F["d"]
    rows = "".join(f"<tr><td><a href='/akaryakit/{slug(r['ad'])}/'>{E(r['ad'])}</a></td><td>{lt(r['b'])}</td><td>{lt(r['m'])}</td><td>{lt(r.get('l'))}</td></tr>" for r in sorted(fr, key=lambda r: slug(r["ad"])))
    lo, hi = min(fr, key=lambda r: r["b"]), max(fr, key=lambda r: r["b"])
    qa = [("Benzin en ucuz hangi ilde?", f"{tr_date(fd)} itibarıyla en düşük benzin fiyatı {E(lo['ad'])} için {lt(lo['b'])}, en yüksek fiyat {E(hi['ad'])} için {lt(hi['b'])}."),
          ("Bu fiyatlar hangi istasyonlara ait?", "Petrol Ofisi'nin illere göre yayımladığı pompa fiyatlarıdır. İlçeye ve markaya göre küçük farklar olabilir.")]
    body = (f"<h1>İl il benzin, motorin ve LPG fiyatları</h1><p class='lead'>{tr_date(fd)} tarihli pompa fiyatları. En ucuz benzin {E(lo['ad'])} ({lt(lo['b'])}), en pahalı benzin {E(hi['ad'])} ({lt(hi['b'])}).</p>"
            f"<table><tr><th>İl</th><th>Benzin</th><th>Motorin</th><th>LPG</th></tr>{rows}</table>" + faq_html(qa))
    urls.append(page("/akaryakit/", f"Benzin, motorin ve LPG fiyatları {tr_date(fd)}: il il liste | Enflasyonmetre", f"{tr_date(fd)} güncel akaryakıt fiyatları: tüm iller için benzin, motorin ve LPG litre fiyatı. Her gün güncellenir.", body, extra_ld=[faq_ld(qa)]))
    avg = {k: sum(r[k] for r in fr) / len(fr) for k in ("b", "m")}
    done = set()
    for r in fr:
        if slug(r["ad"]) in done: continue
        done.add(slug(r["ad"]))
        a = E(r["ad"])
        rank = 1 + sum(1 for x in fr if x["b"] < r["b"])
        near = sorted((x for x in fr if x is not r), key=lambda x: abs(x["b"] - r["b"]))[:8]
        qa = [(f"{r['ad']} benzin fiyatı ne kadar?", f"{tr_date(fd)} itibarıyla {a} benzin litre fiyatı {lt(r['b'])}."),
              (f"{r['ad']} motorin fiyatı ne kadar?", f"{tr_date(fd)} itibarıyla {a} motorin litre fiyatı {lt(r['m'])}."),
              (f"{r['ad']} için 50 litrelik depo kaça dolar?", f"50 litre benzin {fmt(50 * r['b'])} TL, 50 litre motorin {fmt(50 * r['m'])} TL tutar.")]
        body = (f"<h1>{a} benzin, motorin ve LPG fiyatı</h1><p class='lead'>{tr_date(fd)} itibarıyla {a} için benzin <b>{lt(r['b'])}</b>, motorin <b>{lt(r['m'])}</b>, LPG <b>{lt(r.get('l'))}</b>.</p>"
                f"<table><tr><th>Yakıt</th><th>Litre fiyatı</th><th>Önceki güne göre</th><th>İller ortalaması</th></tr>"
                f"<tr><td>Benzin</td><td>{lt(r['b'])}</td><td>{fark(r['b'], r.get('pb'))}</td><td>{lt(avg['b'])}</td></tr><tr><td>Motorin</td><td>{lt(r['m'])}</td><td>{fark(r['m'], r.get('pm'))}</td><td>{lt(avg['m'])}</td></tr><tr><td>LPG</td><td>{lt(r.get('l'))}</td><td>-</td><td>-</td></tr></table>"
                f"<p>{a}, benzin fiyatı en düşükten yükseğe sıralandığında {len(fr)} bölge içinde {rank}. sırada.</p>" + faq_html(qa) +
                "<h2>Fiyatı yakın iller</h2><p>" + " · ".join(f"<a href='/akaryakit/{slug(x['ad'])}/'>{E(x['ad'])}</a> ({lt(x['b'])})" for x in near) + "</p>")
        urls.append(page(f"/akaryakit/{slug(r['ad'])}/", f"{r['ad']} benzin ve motorin fiyatı {tr_date(fd)} | Enflasyonmetre", f"{r['ad']} güncel akaryakıt fiyatları: benzin {lt(r['b'])}, motorin {lt(r['m'])}, LPG {lt(r.get('l'))}. {tr_date(fd)}.", body, [("Akaryakıt", "/akaryakit/")], [faq_ld(qa)]))

# market sayfaları
LV = D.get("marketLevel") or []
CMP = D.get("compare") or []
if len(LV) > 1:
    names = [x["m"] for x in LV]
    qa = [("En ucuz market hangisi?", f"{tr_date(LAST)} itibarıyla en az üç zincirde satılan aynı ürünlerde fiyat düzeyi en düşük zincir {E(LV[0]['m'])}: zincirler ortalamasının %{fmt(100 - LV[0]['v'], 1)} altında."),
          ("Karşılaştırma nasıl yapılıyor?", "Yalnızca aynı marka ve aynı gramajdaki ürünler karşılaştırılır. Her ürünün zincirdeki fiyatı, o ürünün ortalama fiyatına bölünür ve geometrik ortalama alınır. Şubeler İstanbul Kadıköy çevresindendir."),]
    body = (f"<h1>Market fiyat karşılaştırması: en ucuz market hangisi?</h1><p class='lead'>{qa[0][1]}</p><table><tr><th>Market</th><th>Fiyat düzeyi (100 = ortalama)</th><th>Karşılaştırılan ürün</th></tr>"
            + "".join(f"<tr><td><a href='/market/{slug(x['m'])}/'>{E(x['m'])}</a></td><td>{fmt(x['v'], 1)}</td><td>{x['n']}</td></tr>" for x in LV) + "</table>" + faq_html(qa))
    urls.append(page("/market/", f"En ucuz market hangisi? {tr_date(LAST)} karşılaştırması | Enflasyonmetre", "BİM, A101, Şok, Migros, CarrefourSA, Tarım Kredi ve Hakmar fiyat karşılaştırması. Aynı ürünlerin raf fiyatları her gün karşılaştırılır.", body, extra_ld=[faq_ld(qa)]))
    for k, x in enumerate(LV):
        m = x["m"]
        own = [f for f in CMP if m in f["p"] and len(f["p"]) > 1]
        win = sorted((f for f in own if f["p"][m] == min(f["p"].values()) and max(f["p"].values()) > f["p"][m]), key=lambda f: f["p"][m] / max(f["p"].values()))
        cnt = sum(1 for p in D["products"] if p["m"] == m)
        rows = "".join(f"<tr><td>{E(f['n'])}</td><td>{fmt(f['p'][m])} TL</td><td>{fmt(max(f['p'].values()))} TL</td><td>%{fmt((1 - f['p'][m] / max(f['p'].values())) * 100, 0)}</td></tr>" for f in win[:30])
        yon = "altında" if x["v"] < 100 else "üstünde"
        body = (f"<h1>{E(m)} fiyatları ve market karşılaştırması</h1><p class='lead'>{E(m)}, aynı ürünlerde zincirler ortalamasının %{fmt(abs(100 - x['v']), 1)} {yon}. {len(LV)} zincir içinde en ucuzdan pahalıya {k + 1}. sırada. Bu zincirde {cnt} fiyat takip ediliyor.</p>")
        if rows: body += f"<h2>{E(m)} zincirinde en ucuz olan ürünler</h2><table><tr><th>Ürün</th><th>{E(m)}</th><th>En pahalı zincir</th><th>Fark</th></tr>{rows}</table>"
        ms = series.get(("market", m))
        if ms: body += hist_table(ms)
        body += "<h2>Diğer marketler</h2><p>" + " · ".join(f"<a href='/market/{slug(n)}/'>{E(n)}</a>" for n in names if n != m) + "</p>"
        urls.append(page(f"/market/{slug(m)}/", f"{m} fiyatları {tr_date(LAST)}: hangi ürünler daha ucuz? | Enflasyonmetre", f"{m} güncel fiyatları ve diğer zincirlerle karşılaştırması. Aynı ürünlerde ortalamanın %{fmt(abs(100 - x['v']), 1)} {yon}.", body, [("Marketler", "/market/")]))

# otomatik sepet: (ad, kalem, ürün adında geçmeli, geçmemeli, kişi başı aylık miktar)
SEPET = [("Domates salçası","Domates salçası","","",.4),("Makarna","Makarna","","",.8),("Pirinç","Pirinç","","",.9),("Bulgur","Bakliyat","bulgur","",.5),("Kırmızı mercimek","Bakliyat","mercimek","yeşil",.4),("Nohut","Bakliyat","nohut","",.3),
 ("Un","Un","","",.8),("Ayçiçek yağı","Ayçiçek yağı","","",.8),("Şeker","Şeker","","",.6),("Çay","Çay ve kahve","çay","bardak|soğuk|yeşil|bitki|süzen|demlik|poşet",.35),("Süt","Süt","","",4),("Yoğurt","Yoğurt","","laktozsuz|meyveli|çocuk",2.5),
 ("Beyaz peynir","Peynir","","",.6),("Yumurta","Yumurta","","",20),("Siyah zeytin","Zeytin","","",.35),("Bütün tavuk","Tavuk","","",1.2),("Kuru soğan","Taze sebze","soğan","",1.2),("Elma","Taze meyve","elma","",1.8),
 ("Çamaşır deterjanı","Deterjan","","",.6),("Tuvalet kağıdı","Tuvalet kağıdı","","",6)]
def tl_lower(x): return x.replace("I", "ı").replace("İ", "i").lower()
sepet = []
for ad, kalem, inc, exc, q in SEPET:
    o = [p for p in prods.get(kalem, []) if p["id"].startswith("mf:") and p.get("u") and p.get("p") and inc in tl_lower(p["n"]) and not any(x in tl_lower(p["n"]) for x in exc.split("|") if x)]
    if len({p["m"] for p in o}) >= 2:
        sepet.append({"k": ad, "q": q, "s": [{"n": p["n"], "m": p["m"], "p": p["p"], "b": round(p["p"] / p["u"], 4)} for p in o]})
if len(sepet) >= 12:
    tpl = open("sepet.html", encoding="utf-8").read().replace("/*VERI*/[]", json.dumps(sepet, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))
    tpl += f"<p class='foot'>{tr_date(LAST)} fiyatlarıdır; İstanbul Kadıköy çevresindeki şubelerden alınır. Paketler tam olarak hesaplanır, bu yüzden bazı ürünler bir aydan uzun yetebilir. Miktarlar ortalama tüketime göredir, almadan önce raf fiyatını kontrol et.</p>"
    urls.append(page("/sepet/", "Otomatik market sepeti: en ucuz alışveriş listesi | Enflasyonmetre", f"Kişi sayısını yaz, {len(sepet)} temel ürünlük aylık sepetini en ucuz marketlerden otomatik oluşturalım. Tek market, iki market ve en ucuz sepet seçenekleri.", tpl))

# metodoloji ve gizlilik
nfiyat, nurun = len(D["products"]), len({p["id"].split("|")[0] if p["id"].startswith("mf:") else p["id"] for p in D["products"]})
tam = lambda n: f"{n:,}".replace(",", ".")
urls.append(page("/metodoloji/", "Metodoloji: endeks nasıl hesaplanıyor? | Enflasyonmetre", "Enflasyonmetre'nin veri kaynakları, ağırlıkları, hesaplama yöntemi ve sınırları.",
    f"""<h1>Metodoloji</h1><p class='lead'>{tr_date(LAST)} itibarıyla {len(all_items)} kalemde {tam(nurun)} ürün için {tam(nfiyat)} fiyat izleniyor.</p>
<h2>Veri kaynakları</h2><p>Market fiyatları T.C. Ticaret Bakanlığı'nın Market Fiyatı servisinden, akaryakıt fiyatları Petrol Ofisi'nin il listesinden alınır. Elektrik, su, doğal gaz, ulaşım ve benzeri kalemlerde resmi tarifeler ve haber kaynakları kullanılır; bir tarife değişikliği en az iki kaynakta doğrulanmadan işlenmez.</p>
<h2>Kalem endeksi</h2><p>Her ürünün birim fiyatı (kg, litre veya adet) kendi önceki fiyatıyla karşılaştırılır. Kalem endeksi bu oranların geometrik ortalamasıyla zincirlenir (Jevons yöntemi).</p>
<h2>Genel endeks</h2><p>Kalemler, TÜİK'in 2026 harcama grubu ağırlıklarıyla birleştirilir (Laspeyres yöntemi). Sosyal grup endekslerinde o grubun harcama ağırlıkları kullanılır. Baz tarih {tr_date(M['base'])} = 100'dür.</p>
<h2>Eksik veri</h2><p>Bir ürün o gün okunamazsa fiyatı, kalemin o günkü ortalama değişimiyle tahmin edilir. Ürün geri geldiğinde gerçek fiyat bu tahminle karşılaştırılır.</p>
<h2>Sınırlar</h2><p>Bu site resmi istatistik değildir. Market fiyatları ağırlıklı olarak İstanbul'daki şubelere aittir ve seri henüz yenidir. Resmi enflasyon için TÜİK'in açıklamalarına bakılmalıdır.</p>"""))
urls.append(page("/gizlilik/", "Gizlilik ve çerezler | Enflasyonmetre", "Enflasyonmetre'nin topladığı veriler, çerezler ve iletişim.",
    """<h1>Gizlilik ve çerezler</h1><p class='lead'>Bu sayfa, siteyi ziyaret ettiğinde hangi verilerin işlendiğini açıklar.</p>
<h2>Ziyaret istatistikleri</h2><p>Site Google Analytics kullanır. Google Analytics çerezler aracılığıyla ziyaret edilen sayfa, cihaz türü ve yaklaşık konum gibi bilgileri toplar. Ayrıca her oturumun ilk ziyaretinde sayfa adresi ve yönlendiren site bilgisi site sahibine bildirilir.</p>
<h2>İletişim formu</h2><p>Forma yazdığın ad, e-posta ve mesaj yalnızca sana yanıt vermek için kullanılır.</p>
<h2>Çerezleri kapatmak</h2><p>Çerezleri tarayıcı ayarlarından silebilir veya engelleyebilirsin. Google Analytics için <a href="https://tools.google.com/dlpage/gaoptout" rel="nofollow">Google'ın devre dışı bırakma eklentisi</a> de kullanılabilir.</p>
<h2>Soruların için</h2><p><a href="/iletisim/">İletişim formundan</a> yazabilirsin.</p>"""))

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
chg = sorted((r for (t, n), v in series.items() if t == "kalem" for r in [v[-1]] if r["d"] == LAST and abs(r["c"]) >= 0.01), key=lambda r: -abs(r["c"]))[:10]
gt = "".join(f"<tr><td><a href='{p}'>{E(n)}</a></td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for n, p, r in group_rows if r)
qa = [("Bugün enflasyon endeksi kaç?", f"{tr_date(LAST)} itibarıyla Enflasyonmetre genel endeksi {fmt(gen['v'])} ({tr_date(M['base'])} = 100). Günlük değişim {'+' if gen['c'] > 0 else ''}%{fmt(gen['c'])}."),
      ("Enflasyonmetre resmi enflasyon mudur?", "Hayır. Bağımsız bir göstergedir. Resmi tüketici fiyat endeksini TÜİK her ay açıklar."),
      ("Veriler ne sıklıkla güncellenir?", f"Fiyatlar her gün 22:00'de otomatik toplanır. Şu anda {tam(nurun)} ürün için {tam(nfiyat)} fiyat izleniyor.")]
if len(LV) > 1: qa.append(("En ucuz market hangisi?", f"Aynı ürünlerde fiyat düzeyi en düşük zincir {E(LV[0]['m'])}. <a href='/market/'>Market karşılaştırmasının tamamı</a>."))
summary = (f"<section class='static'><h1>Türkiye için günlük enflasyon endeksi</h1>"
           f"<p>{tr_date(LAST)} itibarıyla genel endeks <b>{fmt(gen['v'])}</b>, günlük değişim {pct(gen['c'])}. "
           f"Market, akaryakıt, enerji, kira ve ulaşım dahil {len(all_items)} kalemin fiyatı her gün otomatik toplanıyor.</p>"
           f"<p><a href='/urunler/'>Ürün fiyatları</a> · <a href='/market/'>En ucuz market</a> · <a href='/sepet/'>Otomatik sepet</a> · <a href='/akaryakit/'>İl il akaryakıt</a> · <a href='/gruplar/'>Harcama grupları</a> · <a href='/sosyal/'>Sosyal gruplar</a> · <a href='/metodoloji/'>Metodoloji</a></p>"
           f"<h2>Harcama gruplarına göre enflasyon</h2><table><tr><th>Grup</th><th>Endeks</th><th>Günlük</th></tr>{gt}</table>"
           + ("<h2>Günün en çok değişen kalemleri</h2><table><tr><th>Kalem</th><th>Endeks</th><th>Günlük</th></tr>" + "".join(f"<tr><td><a href='/urun/{slug(r['n'])}/'>{E(r['n'])}</a></td><td>{fmt(r['v'])}</td><td>{pct(r['c'])}</td></tr>" for r in chg) + "</table>" if chg else "")
           + faq_html(qa) +
           "<p class='foot'><a href='/gizlilik/'>Gizlilik</a> · <a href='/iletisim/'>İletişim</a><br>Bu site <a href='https://sinandemir.net/' rel='author'>Sinan Demir</a> tarafından yapıldı · <a href='https://sinandemir.net/'>sinandemir.net</a></p></section>")
home_ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Enflasyonmetre", "url": SITE + "/", "inLanguage": "tr"}, faq_ld(qa),
           {"@context": "https://schema.org", "@type": "Dataset", "name": "Enflasyonmetre günlük fiyat endeksi", "description": "Türkiye için bağımsız günlük tüketici fiyat endeksi: genel, harcama grubu, kalem, market ve sosyal grup bazında.",
            "url": SITE + "/", "inLanguage": "tr", "isAccessibleForFree": True, "dateModified": LAST, "temporalCoverage": M["base"] + "/" + LAST, "spatialCoverage": "Türkiye",
            "creator": {"@type": "Person", "name": "Sinan Demir", "url": "https://sinandemir.net/"}, "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "/data.json"}]}]
summary += "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>" for x in home_ld)
idx = open("index.html", encoding="utf-8").read()
idx = re.sub(r"\n*<!--OZET-->.*?<!--/OZET-->", "", idx, flags=re.S)
idx = re.sub(r"<title>.*?</title>", f"<title>Enflasyonmetre: günlük enflasyon endeksi ve market fiyatları ({tr_date(LAST)})</title>", idx, flags=re.S)
idx = idx.replace("</body>", f"<!--OZET-->{summary}<!--/OZET-->\n</body>", 1)
open("index.html", "w", encoding="utf-8").write(idx)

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

open("404.html", "w", encoding="utf-8").write('<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sayfa bulunamadı | Enflasyonmetre</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/style.css"></head><body><main><h1>Sayfa bulunamadı</h1><p>Aradığın sayfa taşınmış olabilir. <a href="/">Canlı panele</a> ya da <a href="/urunler/">ürün listesine</a> git.</p></main></body></html>')
open("llms.txt", "w", encoding="utf-8").write(f"# Enflasyonmetre\n\n> Türkiye için bağımsız günlük enflasyon endeksi. {tr_date(LAST)}: {fmt(gen['v'])} ({tr_date(M['base'])} = 100). Resmi istatistik değildir.\n\n- [Ürün fiyatları]({SITE}/urunler/)\n- [Market karşılaştırması]({SITE}/market/)\n- [İl il akaryakıt]({SITE}/akaryakit/)\n- [Harcama grupları]({SITE}/gruplar/)\n- [Metodoloji]({SITE}/metodoloji/)\n- [Ham veri (JSON)]({SITE}/data.json)\n")

sm = "".join(f"<url><loc>{u}</loc><lastmod>{LAST}</lastmod></url>" for u in urls)
open("sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(urls), "sayfa")
