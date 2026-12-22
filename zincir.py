"""Kendi topladığımız zincirleri (veri/*.json) günlük ürün listesine ekler.
Eşleşme katıdır: miktar ve addaki bütün anlamlı kelimeler aynı olmalı. Şüpheli ürün eklenmez.
Fiyat dosyası bir günden eskiyse o zincir o gün hiç gösterilmez."""
import datetime, glob, json, re
from collections import defaultdict
TR = str.maketrans("çğıöşüâîûÇĞİÖŞÜI", "cgiosuaiucgiosui")
DOLGU = set("adet paket uht pet sise kutu cam teneke kavanoz poset ve yeni urun lu li lik luk tane the folyo pouch kurukahveci dokme".split())
ES = {"cikolatali": "cikolata", "kakaolu": "kakao", "cilekli": "cilek", "muzlu": "muz", "sutlu": "sut", "deterjani": "deterjan", "yagi": "yag", "cayi": "cay", "suyu": "su", "peyniri": "peynir", "unu": "un", "makarnasi": "makarna",
      "salcasi": "salca", "biskuvisi": "biskuvi", "makinasi": "makine", "makinesi": "makine", "camasir": "camasir", "sampuani": "sampuan", "sekeri": "seker", "recel": "receli", "aycicegi": "aycicek", "kahvesi": "kahve", "ekmegi": "ekmek", "zeytini": "zeytin", "naturel": "natural", "spaghetti": "spagetti"}
BR = {"kg": ("g", 1000), "gr": ("g", 1), "g": ("g", 1), "lt": ("ml", 1000), "l": ("ml", 1000), "litre": ("ml", 1000), "ml": ("ml", 1), "cl": ("ml", 10), "cc": ("ml", 1)}
ALTERN = "kg|gr|g|litre|lt|l|ml|cl|cc"
def coz(ad):
    s = ad.translate(TR).lower().replace("’", "'")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    say = lambda x: float(x)
    m = None; carp = 1
    k = re.search(rf"(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*({ALTERN})\b", s)
    k2 = re.search(rf"(\d+(?:\.\d+)?)\s*({ALTERN})\s*x\s*(\d+)\b", s)
    t = re.search(rf"(?<![\d.])(\d+(?:\.\d+)?)\s*({ALTERN})\b", s)
    if k: m = (BR[k[3]][0], round(float(k[1]) * float(k[2]) * BR[k[3]][1], 1), int(k[1])); s = s.replace(k[0], " ")
    elif k2: m = (BR[k2[2]][0], round(float(k2[3]) * float(k2[1]) * BR[k2[2]][1], 1), int(k2[3])); s = s.replace(k2[0], " ")
    elif t: m = (BR[t[2]][0], round(float(t[1]) * BR[t[2]][1], 1), 1); s = s.replace(t[0], " ")
    a = re.search(r"\b(\d+)\s*('?\s*l[iu]\b|adet)", s)
    if a:
        s = s.replace(a[0], " ")
        if m is None: m = ("adet", float(a[1]), 1)
        elif int(a[1]) > 1: m = m + (int(a[1]),)
    if m is None:
        if re.search(r"\bkg\b", s): m = ("g", 1000.0, 1); s = re.sub(r"\bkg\b", " ", s)
        else: return None
    k = frozenset(ES.get(w, w) for w in re.findall(r"%?\d+(?:\.\d+)?|[a-z]+", s.replace("-", " ").replace("'", "")) if w not in DOLGU)
    return (m, k)
def ekle(D, LAST):
    """D['products'] listesine zincir kayıtlarını ekler, eklenen zincirlerin adlarını döndürür."""
    gun = lambda s: datetime.date.fromisoformat(s)
    var = {}
    for p in D["products"]:
        if p["id"].startswith("mf:") and p.get("p") and p.get("city") == "İstanbul": var.setdefault(p["id"].split("|")[0], []).append(p)
    biz = defaultdict(set)
    for k, ps in var.items():
        c = coz(ps[0]["n"])
        if c and len(c[1]) >= 2: biz[c].add(k)
    zincir = []
    for yol in sorted(glob.glob("veri/zincir-*.json")):
        z = json.load(open(yol, encoding="utf-8"))
        if abs((gun(z["d"]) - gun(LAST)).days) > 1: print("eski, atlandı:", yol, z["d"]); continue
        aday = defaultdict(list)
        for u, x in z["u"].items():
            c = coz(x[0])
            if c in biz and len(biz[c]) == 1: aday[next(iter(biz[c]))].append(x)
        n = 0
        for k, xs in aday.items():
            if len({x[1] for x in xs}) > 1: continue          # aynı ada iki fiyat: belirsiz
            x, ps = xs[0], var[k]; fs = sorted(p["p"] for p in ps); orta = fs[len(fs) // 2]
            if not .45 < x[1] / orta < 2.2: continue           # muhtemelen farklı ürün
            o = ps[0]; ch = 0
            if len(x) > 3 and x[3] and z.get("od") and (gun(z["d"]) - gun(z["od"])).days <= 3: ch = round((x[1] / x[3] - 1) * 100, 4)
            D["products"].append({**o, "id": f"{k}|{z['k']}|İstanbul", "m": z["ad"], "p": x[1], "u": round(x[1] * o["u"] / o["p"], 4) if o.get("u") and o["p"] else 0,
                                  "url": z["url"], "src": z["ad"] + " internet sitesi", "note": "", "fd": z["d"], "vd": "", "st": "olcum", "ch": ch, "pd": z.get("od", "")}); n += 1
        print(z["ad"], len(z["u"]), "üründen", n, "eşleşti")
        if n >= 20: zincir.append(z["ad"])
        else: D["products"] = [p for p in D["products"] if p["m"] != z["ad"]]
    return zincir

# Fişlerden gelen gerçek fiyatlar: yalnızca bilinen zincirler ve birebir eşleşen ürünler. Karşılaştırma ve endekse karışmaz.
BILINEN = [("bim", "BİM"), ("a101", "A101"), ("a 101", "A101"), ("yeni magazacilik", "A101"), ("sok market", "Şok"), ("migros", "Migros"), ("carrefour", "CarrefourSA"), ("tarim kredi", "Tarım Kredi"), ("hakmar", "Hakmar"), ("happy", "Happy Center"), ("mopas", "Mopaş"), ("anpa", "Anpa Gross"), ("cagri", "Çağrı"), ("gurmar", "Gürmar"), ("bizim toptan", "Bizim Toptan"), ("onur market", "Onur"), ("file market", "File"), ("metro gross", "Metro"), ("showmar", "Showmar"), ("groseri", "Groseri"), ("yunus market", "Yunus"), ("sariyer market", "Sarıyer Market"), ("altunbilekler", "Altunbilekler"), ("ozhan", "Özhan"), ("pehlivanoglu", "Pehlivanoğlu")]
FIS_GUN = 14   # bu kadar gün içindeki fişin fiyatı güncel sayılır
def _fis_oku(yol="fisler.json"):
    try: O = json.load(open(yol, encoding="utf-8"))
    except Exception: return []
    R = []
    for o in O if isinstance(O, list) else []:
        try: urun, market, tarih, birim = str(o[0]), str(o[1]), str(o[2]), float(o[3])
        except Exception: continue
        s = " " + market.translate(TR).lower() + " "; m = next((b for a, b in BILINEN if a in s), None); c = coz(urun)
        if m and c and birim > 0 and re.fullmatch(r"20\d\d-\d\d-\d\d", tarih): R.append((c, m, tarih, round(birim, 2), urun, str(o[5]) if len(o) > 5 else "", str(o[6]) if len(o) > 6 and re.fullmatch(r"[A-ZÇĞİÖŞÜa-zçğıöşü]{2,20}", str(o[6])) else ""))
    return sorted(R, key=lambda r: r[2])
SON = []   # son okutulanlar: (tarih, market, şehir, ürün, fiyat, bugünkü en ucuz market, fiyatı)
def fis_kat(U, LAST, alt=.6, ust=1.6):
    """Fişlerdeki fiyatları [ad, kalem, resim, fiyatlar, ...] listesine market fiyatı olarak katar.
    Marketin fiyatını zaten her gün topluyorsak o kalır; toplamıyorsak fişteki fiyat tarihiyle eklenir."""
    ad = defaultdict(list)
    for i, u in enumerate(U):
        c = coz(u[0])
        if c: ad[c].append(i)
    n = 0; bas = (datetime.date.fromisoformat(LAST) - datetime.timedelta(days=FIS_GUN)).isoformat()
    for c, m, t, p, _, _, il in _fis_oku():
        if t < bas or len(ad.get(c, ())) != 1: continue
        f = U[ad[c][0]][3]; g = sorted(x[1] for x in f if len(x) < 5) or sorted(x[1] for x in f)
        if not alt <= p / g[len(g) // 2] <= ust: continue      # yanlış okuma ya da uydurma fiş
        k = min((x for x in f if len(x) < 5), key=lambda x: x[1], default=None)
        SON.append((t, m, il, U[ad[c][0]][0], p, k[0] if k else "", k[1] if k else 0))
        e = next((x for x in f if x[0] == m), None)
        if e is None: f.append([m, p, 0, "", t, il]); n += 1
        elif len(e) > 4: e[1], e[4], e[5] = p, t, il                     # aynı marketten daha yeni fiş
        f.sort(key=lambda x: x[1])
    return n

# Tek zincirde bulunan geniş ürün listesi (fiş eşleştirme ve fiyat arama için) + fişlerden öğrenilen ürünler
KISA = [(r"^(Etc|ETC)\.\s*((Srt|Ksp|SB\.TAT|Ktl)\.?)?\s*", ""), (r"\bM\.\s*Suyu\b", "Meyve Suyu"), (r"\bDnk\.?\s*", "Dondurulmuş "), (r"\bUnm\.?\s*", "Unlu Mamul "), (r"\b(Imp|Inh)\.?\s+", ""), (r"\bTvk\b\.?", "Tavuk"), (r"\bPkt\b", "Paket"), (r"(?<![\d.])1/1\b", "1 Lt"), (r"(?<![\d.])1/2\b", "500 Ml"), (r"\s+", " ")]
def ekliste(D, LAST, FU):
    var = {coz(x["n"]) for x in FU.values()}; O = []; gun = datetime.date.fromisoformat
    for y in sorted(glob.glob("veri/zincir-*.json")):
        z = json.load(open(y, encoding="utf-8"))
        if abs((gun(z["d"]) - gun(LAST)).days) > 1: continue
        G = defaultdict(list); R = {}
        for x in z["u"].values():
            n = x[0].strip()
            for a, b in KISA: n = re.sub(a, b, n)
            n = n.strip(" .*"); r = x[2]
            if r == "Manav" and not re.search(r"\d|adet|demet|paket|pkt|kavanoz", n, re.I): n = re.sub(r"\s*\bkg\b\.?", "", n, flags=re.I).strip() + " 1 Kg"
            elif re.search(r"\bkg\b\.?$", n, re.I) and not re.search(r"\d\s*kg\b\.?$", n, re.I): n = re.sub(r"\s*\bkg\b\.?$", " 1 Kg", n, flags=re.I)
            if len(n) < 4 or (coz(n) and coz(n) in var): continue
            G[n].append(x[1]); R[n] = r
        for n, f in G.items(): f.sort(); O.append([n, R[n], "", [[z["ad"], f[len(f) // 2], 0, ""]], ""])
    kat = fis_kat(O, LAST, .4, 1.8)
    # fişlerden öğrenme: listede olmayan ürün en az 2 ayrı fişte görülürse eklenir
    H = defaultdict(list); bil = var | {coz(o[0]) for o in O}
    for r in _fis_oku():
        if r[0] not in bil and len(r[0][1]) >= 2: H[r[0]].append(r)
    ogr = 0
    for c, L in H.items():
        if len({(r[1], r[2]) for r in L}) < 2: continue
        en = {r[1]: [r[1], r[3], 0, "", r[2], r[6]] for r in L}
        O.append([L[-1][4], (L[-1][5] or "Fişlerden").capitalize(), "", sorted(en.values(), key=lambda f: f[1]), ""]); ogr += 1
    print("geniş liste", len(O), "ürün, fişten katılan fiyat", kat, "öğrenilen ürün", ogr)
    return O

def son_okutulan(n=12):
    """En yeni fişlerden satırlar: bir fiş listeyi doldurmasın diye aynı fişten en çok 3 ürün."""
    say = defaultdict(int); O = []
    for s in sorted(SON, key=lambda s: s[0], reverse=True):
        if len(O) < n and say[s[:3]] < 3: say[s[:3]] += 1; O.append(s)
    return O
