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
def fislerden(FU, yol="fisler.json"):
    try: O = json.load(open(yol, encoding="utf-8"))
    except Exception: return 0
    ad = defaultdict(set)
    for k, x in FU.items():
        c = coz(x["n"])
        if c: ad[c].add(k)
    en = {}
    for o in O if isinstance(O, list) else []:
        try: urun, market, tarih, birim = o[:4]
        except Exception: continue
        s = " " + str(market).translate(TR).lower() + " "
        m = next((b for a, b in BILINEN if a in s), None); c = coz(str(urun))
        if not m or c not in ad or len(ad[c]) != 1 or not re.fullmatch(r"20\d\d-\d\d-\d\d", str(tarih)): continue
        k = next(iter(ad[c])); f = sorted(v[1] for v in FU[k]["f"].values())
        if not f or not .6 <= birim / f[len(f) // 2] <= 1.6: continue      # yanlış okuma ya da uydurma fiş
        if (k, m) not in en or tarih > en[(k, m)][2]: en[(k, m)] = [m, round(float(birim), 2), tarih]
    for (k, _), v in en.items(): FU[k].setdefault("fis", []).append(v)
    return len(en)

# Tek zincirde bulunan geniş ürün listesi (fiş eşleştirme ve fiyat arama için) + fişlerden öğrenilen ürünler
KISA = [(r"^(Etc|ETC)\.\s*((Srt|Ksp|SB\.TAT|Ktl)\.?)?\s*", ""), (r"\bM\.\s*Suyu\b", "Meyve Suyu"), (r"\bDnk\.?\s*", "Dondurulmuş "), (r"\bUnm\.?\s*", "Unlu Mamul "), (r"\b(Imp|Inh)\.?\s+", ""), (r"\bTvk\b\.?", "Tavuk"), (r"\bPkt\b", "Paket"), (r"(?<![\d.])1/1\b", "1 Lt"), (r"(?<![\d.])1/2\b", "500 Ml"), (r"\s+", " ")]
def ekliste(D, LAST, FU, yol="fisler.json"):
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
    # fişlerden öğrenme: listede olmayan ürün en az 3 ayrı fişte görülürse eklenir
    try: F = json.load(open(yol, encoding="utf-8"))
    except Exception: F = []
    H = defaultdict(list); bil = var | {coz(o[0]) for o in O}
    for o in F if isinstance(F, list) else []:
        try: urun, market, tarih, birim = o[:4]; tur = o[5] if len(o) > 5 else ""
        except Exception: continue
        s = " " + str(market).translate(TR).lower() + " "; m = next((b for a, b in BILINEN if a in s), None); c = coz(str(urun))
        if m and c and c not in bil and len(c[1]) >= 2 and birim > 0: H[c].append((str(tarih), m, float(birim), str(urun), str(tur)))
    ogr = 0
    for c, L in H.items():
        if len({(t, m) for t, m, *_ in L}) < 3: continue
        L.sort(); en = {}
        for t, m, b, u, tu in L: en[m] = [m, round(b, 2), 0, ""]
        O.append([L[-1][3], (L[-1][4] or "Fişlerden").capitalize(), "", sorted(en.values(), key=lambda f: f[1]), ""]); ogr += 1
    print("geniş liste", len(O), "ürün, fişlerden öğrenilen", ogr)
    return O
