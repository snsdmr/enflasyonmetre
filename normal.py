"""İndirimden arındırılmış ('normal') fiyat.

Bir ürünün bir marketteki normal fiyatı: o günün önceki ve sonraki haftalarında (eldeki günler kadar) EN ÇOK GÜN geçerli olan fiyat.
Birkaç günlük kampanya ya da geçici zam bu yüzden sayılmaz; tutunan yeni fiyat normal fiyat olur.
Pencere kayıt 45 günü geçene kadar iki yana 7, sonra 14 gün. Kısa kayıtta uzun pencere bütün günleri aynı fiyata çeker ve endeksi 100'e yapıştırır. Artışa ve düşüşe aynı kural uygulanır,
yani yöntem endeksi tek yöne itmez. Eşitlikte önceki normal fiyat korunur.
Taze meyve ve sebzede fiyat hava ve hasatla gerçekten oynar: orada pencere 3 gündür.
Yeni ölçüm geldikçe son günlerin normal fiyatı geriye dönük kesinleşir."""
import datetime, math
from collections import Counter, defaultdict
_g = datetime.date.fromisoformat
TAZE_PENCERE = 3
def pencere(GD): return 14 if (_g(GD[-1]) - _g(GD[0])).days >= 45 else 7

def gunler(GD):
    """Ölçülen ilk günden son güne bütün takvim günleri ve her gün için ölçüm sırası (ölçüm yoksa önceki geçerli)."""
    a, b = _g(GD[0]), _g(GD[-1]); say = {_g(d): i for i, d in enumerate(GD)}; T, S, i = [], [], 0
    while a <= b: i = say.get(a, i); T.append(a.isoformat()); S.append(i); a += datetime.timedelta(1)
    return T, S

def raf(sr, S):
    """[[ölçüm sırası, fiyat], ...] -> her takvim günü için raf fiyatı (ilk ölçümden önce None)"""
    o, k, p = [], 0, None
    for i in S:
        while k < len(sr) and sr[k][0] <= i: p = sr[k][1]; k += 1
        o.append(p)
    return o

def normal(v, w):
    """Raf fiyatı dizisi -> normal fiyat dizisi (yürüyen tepe değer)"""
    o, once = [], None
    for t, p in enumerate(v):
        if p is None: o.append(None); continue
        c = Counter(x for x in v[max(0, t - w):t + w + 1] if x is not None); m = max(c.values()); A = [x for x, n in c.items() if n == m]
        once = once if once in A else p if p in A else min(A, key=lambda x: abs(math.log(x / p))); o.append(once)
    return o

def hesapla(GEC, FU, taze, yabanci):
    """{(ürün, kalem, market): (raf dizisi, normal dizisi)} yalnızca bugün rafta olanlar, ve takvim günleri"""
    T, S = gunler(GEC["d"]); R = {}; w = pencere(GEC["d"])
    for x in FU.values():
        if yabanci(x["i"], x["n"]): continue
        h = GEC["p"].get(f"{x['n']}|{x['i']}", {})
        for m in x["f"]:
            if h.get(m): v = raf(h[m], S); R[(x["n"], x["i"], m)] = (v, normal(v, TAZE_PENCERE if x["i"] in taze else w))
    return T, R

def carpan(T, R):
    """Kalem kalem, gün gün: normal fiyat endeksi / raf fiyatı endeksi. Zincirleme Jevons; iki gün de var olan fiyatlar."""
    G = defaultdict(list); o = {}
    for (n, i, m), s in R.items(): G[i].append(s)
    for i, L in G.items():
        k, c = 0.0, [1.0]
        for t in range(1, len(T)):
            d = [math.log(z[t] / z[t - 1]) - math.log(v[t] / v[t - 1]) for v, z in L if v[t - 1] and v[t]]
            if d: k += sum(d) / len(d)
            c.append(math.exp(k))
        o[i] = dict(zip(T, c))
    return o

def genel(series, agirlik, C, T):
    """Genel endeksin indirimden arındırılmış hali. Marketten ölçülmeyen kalemler (kira, akaryakıt, tarife) olduğu gibi kalır."""
    K = {i: {r["d"]: r["v"] for r in series.get(("kalem", i), [])} for i in agirlik}; o = []
    for r in series[("genel", "Web TÜFE (genel)")]:
        d = r["d"]; ham = duz = 0.0
        for i, w in agirlik.items():
            v = K[i].get(d)
            if v is None: continue
            ham += w * v; duz += w * v * C.get(i, {}).get(d, 1.0)
        o.append({"d": d, "v": r["v"] * duz / ham if ham else r["v"]})
    for a, b in zip([None] + o, o): b["c"] = (b["v"] / a["v"] - 1) * 100 if a else 0
    return o
