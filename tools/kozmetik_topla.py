"""Mağazaların herkese açık ürün sayfalarından günde bir kez fiyat okur: veri/<alan>-<mağaza>.json
Alanlar: kozmetik (Gratis, Watsons, Rossmann, Eve, T-Shop), beyaz (Arçelik, Vestel), mobilya (IKEA), marka (Apikoğlu).
Adresleri mağazanın kendi site haritasından alır, robots.txt'e uyar, istekler arasında bekler, kendini tanıtır, üye girişi yapmaz.
Bütün katalog değil: önce dün okunanlar (geçmiş kopmasın), sonra bizim marketlerde de satılanlar, kalanı türlere yayılarak seçilir.
Kullanım: python3 tools/kozmetik_topla.py gratis"""
import collections, datetime, gzip, hashlib, html, json, os, re, sys, time, urllib.request
UA = "enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online/hakkinda/)"
# mağaza: ad, adres, ürün site haritaları (dizin de olabilir), okunacak sayfa sayısı, alan, ürün adresi kalıbı
M = {"gratis": ("Gratis", "https://www.gratis.com", "/sitemap/Product-tr-TRY.xml", 1500, "kozmetik", ""),
     "watsons": ("Watsons", "https://www.watsons.com.tr", "/api/v2/wtctr/sitemaps/Product-tr_TR-TRY", 500, "kozmetik", ""),
     "rossmann": ("Rossmann", "https://www.rossmann.com.tr", "/media/sitemap/sitemap.xml", 800, "kozmetik", r"-p-[a-z0-9]+$"),
     "eve": ("Eve", "https://www.eveshop.com.tr", "/sitemap.xml", 800, "kozmetik", r"^/products/"),
     "tshop": ("T-Shop", "https://tshop.com.tr", "/sitemap.xml", 800, "kozmetik", ""),
     "arcelik": ("Arçelik", "https://www.arcelik.com.tr", "/sitemap.xml", 700, "beyaz", ""),
     "vestel": ("Vestel", "https://www.vestel.com.tr", "https://statics.vestel.com.tr/vstlsitemap/product.xml", 500, "beyaz", r"-p-\d+$"),
     "ikea": ("IKEA", "https://www.ikea.com.tr", "/sitemap/urun.sitemap.xml", 800, "mobilya", r"^/urun/"),
     "apikoglu": ("Apikoğlu", "https://www.apikoglu.com.tr", "/xml/sitemap/product.xml", 100, "marka", "")}
# dayanıklı ürünlerde yalnızca bu türler okunur: aksesuar, kılıf ve yedek parça dışarıda kalır
TUR = {"beyaz": (r"aksesuar|yedek|kilif|filtre|aparat|torba|baglanti|parca|sehpa|raf\b|tepsi|hotel|poset|deterjan|kablo|kumanda|aski", (
           ("Derin dondurucu", r"dondurucu(?!lu)"), ("Buzdolabı", r"buzdolabi"), ("Kurutmalı çamaşır makinesi", r"kurutmali-camasir"), ("Çamaşır makinesi", r"camasir-makine"), ("Kurutma makinesi", r"(?<!sac-)kurutma-makine"),
           ("Bulaşık makinesi", r"bulasik-makine"), ("Mikrodalga fırın", r"mikrodalga"), ("Davlumbaz", r"davlumbaz|aspirator"), ("Fırın", r"\bfirin"), ("Ocak", r"\bocak"), ("Klima", r"\bklima"), ("Televizyon", r"\btv\b|televizyon"), ("Elektrikli süpürge", r"supurge"))),
       "mobilya": (r"kilif|kapagi|kapak|\bayak|(?<!karyola-)iskelet|minder|ortusu|carsaf|nevresim|\bray|surgu|kulp|sepet|kutu|bolme|organizer|yapay|cocuk-oyun|oyuncak|aydinlatma|lamba|baza-alti|alez|eviye|armatur|tezgah", (
           ("Yataklı kanepe", r"yatakli-kanepe|yatakli-kose"), ("Kanepe", r"kanepe"), ("Koltuk", r"koltu[kg]u?\b(?!-altligi)"), ("Karyola", r"karyola"), ("Yatak", r"\byatak\b|yatagi\b"), ("Gardırop", r"gardirop"), ("Şifonyer", r"sifonyer"), ("Komodin", r"komodin"),
           ("Kitaplık", r"kitaplik"), ("TV ünitesi", r"tv-(unitesi|sehpasi|kombinasyonu)"), ("Sehpa", r"sehpa"), ("Masa", r"yemek-masasi|\bmasa\b"), ("Çalışma masası", r"calisma-masasi"), ("Sandalye", r"sandalye")))}
BEKLE = 1.5
TR = str.maketrans("çğıöşüâîûÇĞİÖŞÜI", "cgiosuaiucgiosui")

def al(url):
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "tr", "Accept-Encoding": "gzip"}), timeout=45); b = r.read()
            return (gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429): raise SystemExit(f"mağaza isteği reddetti ({e.code}), duruyorum: eski dosya korunuyor")   # ısrar edilmez
            if e.code in (404, 410): return ""
        except Exception as e: print("tekrar", url, e)
        time.sleep(5 * (i + 1))
    return ""

def izin(metin):
    """robots.txt kuralları ("*" ve "$" dahil); en uzun eşleşen kural geçerlidir."""
    K = []; biz = grup = False
    for l in metin.splitlines():
        a, _, b = l.split("#")[0].partition(":"); a = a.strip().lower(); b = b.strip()
        if a == "user-agent": biz = (biz if grup else False) or b == "*" or b.lower() == "enflasyonmetre-bot"; grup = True
        elif a in ("allow", "disallow"):
            grup = False
            if biz and b: K.append((len(b), a == "allow", re.compile(re.escape(b).replace(r"\*", ".*").replace(r"\$", "$"))))
        elif a: grup = False
    return lambda y: max(((n, i) for n, i, r in K if r.match(y)), default=(0, True))[1]

def tur(alan, y):
    """Dayanıklı ürün adresinin türü; listede yoksa None"""
    a = y.lower()
    if alan not in TUR or re.search(TUR[alan][0], a): return None
    return next((t for t, r in TUR[alan][1] if re.search(r, a)), None)

def adresler(K, harita):
    """Site haritasındaki yollar; dizinse yalnızca ürün haritaları açılır."""
    L = [html.unescape(x).replace("<![CDATA[", "").replace("]]>", "").strip() for x in re.findall(r"<loc>\s*(.*?)\s*</loc>", al(harita if harita[:4] == "http" else K + harita))]
    alt = [x for x in L if re.search(r"\.xml(\?|$)", x)]
    if alt:
        u = [x for x in alt if re.search(r"product", x, re.I) and "image" not in x] or alt; L = []
        for x in u: time.sleep(BEKLE); L += adresler(K, x)
        return L
    return [re.sub(r"^https?://[^/]+", "", x) for x in L]

def urun(h):
    """Sayfadaki standart ürün etiketi (schema.org Product): (ad, fiyat, kategori) ya da None"""
    ad = fi = kat = None
    for s in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", h, re.S):
        try: j = json.loads(s)
        except ValueError: continue
        for x in (j if isinstance(j, list) else j.get("@graph", [j]) if isinstance(j, dict) else []):
            if not isinstance(x, dict): continue
            if x.get("@type") in ("Product", "ProductGroup") and ad is None:
                o = x.get("offers") or next((v.get("offers") for v in x.get("hasVariant") or [] if isinstance(v, dict) and v.get("offers")), {}); o = o[0] if isinstance(o, list) and o else o
                ad = x.get("name")
                if isinstance(o, dict) and o.get("priceCurrency", "TRY") == "TRY" and "OutOfStock" not in str(o.get("availability")): fi = o.get("price") or o.get("lowPrice")
            if x.get("@type") == "BreadcrumbList":
                n = [i.get("name") or (i.get("item") or {}).get("name") if isinstance(i.get("item"), dict) else i.get("name") for i in x.get("itemListElement") or []]
                n = [a for a in n if a]; kat = n[-2] if len(n) > 2 else kat
    try: fi = round(float(str(fi).replace(",", ".")), 2)
    except (TypeError, ValueError): return None
    return (re.sub(r"\s+", " ", html.unescape(ad)).strip(), fi, html.unescape(kat or "")) if ad and 1 < fi < 1000000 else None

def kelime(s): return set(w for w in re.split(r"[^a-z0-9]+", s.translate(TR).lower()) if len(w) > 1)
def sec(yollar, eski, bizim, n, alan="kozmetik"):
    """Okunacak sayfalar: dünküler, sonra bizim ürünlerle adı örtüşenler, sonra kategorilerden sırayla."""
    S = [y for y in eski if y in yollar]; var = set(S); dizin = collections.defaultdict(list)
    for k in bizim:
        for w in k: dizin[w].append(k)
    ek = []
    for y in yollar:
        if y in var: continue
        k = kelime(y); say = collections.Counter(id(b) for w in k for b in dizin.get(w, ())); es = {id(b): b for w in k for b in dizin.get(w, ())}
        if any(c >= 4 and c >= .85 * len(es[i]) for i, c in say.items()): ek.append(y)
    S += ek; var |= set(ek); G = collections.defaultdict(list)
    for y in sorted(yollar, key=lambda y: hashlib.md5(y.encode()).hexdigest()):
        if y not in var: G[tur(alan, y) or (y.split("/")[1] if y.count("/") > 1 and "/p/" not in y and "/products/" not in y else y.split("-")[0])].append(y)
    while len(S) < n and G:
        for g in list(G):
            S.append(G[g].pop())
            if not G[g]: del G[g]
            if len(S) >= n: break
    return S[:n]

def main(k):
    ad, K, harita, n, alan, kalip = M[k]; OUT = f"veri/{alan}-{k}.json"
    bugun = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime("%Y-%m-%d")
    eski = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"d": "", "u": {}}
    if eski["d"] == bugun and "--zorla" not in sys.argv: print("bugün zaten alındı"); return
    ol = izin(al(K + "/robots.txt"))
    Y = [y for y in dict.fromkeys(adresler(K, harita)) if len(y) > 1 and y[0] == "/" and re.search(kalip, y) and ol(y) and (alan not in TUR or tur(alan, y))]
    B = [kelime(u[0]) for f in ("fiyat.json", "ek.json") if os.path.exists(f) for u in json.load(open(f, encoding="utf-8"))["u"]]
    L = sec(Y, list(eski["u"]), [b for b in B if len(b) >= 4] if alan == "kozmetik" else [], n, alan); print(ad, len(Y), "ürün adresi,", len(L), "tanesi okunacak", flush=True)
    u = {}; bos = 0
    for i, y in enumerate(L):
        x = urun(al(K + y))
        if x: u[y] = [x[0], x[1], tur(alan, y) or x[2]]; bos = 0
        else:
            bos += 1
            if bos >= 60: print("art arda 60 sayfada fiyat yok, sayfa yapısı değişmiş olabilir"); break
        if i % 200 == 199: print(i + 1, "sayfa,", len(u), "fiyat", flush=True)
        time.sleep(BEKLE)
    if len(u) < min(100, .3 * len(L)) or len(u) < .6 * len(eski["u"]): raise SystemExit(f"eksik okundu ({len(u)}), eski dosya korunuyor")
    for y, x in u.items():
        e = eski["u"].get(y)
        if e and e[1] != x[1]: x.append(e[1])
    os.makedirs("veri", exist_ok=True)
    json.dump({"k": k, "ad": ad, "url": K, "d": bugun, "od": eski["d"], "u": u}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("yazıldı", len(u))
if __name__ == "__main__": main(sys.argv[1])
