"""Ürün fiyat geçmişi: her gün fiyat.json'daki market fiyatlarını fiyat_gecmisi.json'a ekler.
Yer kazanmak için yalnızca fiyat değiştiğinde kayıt tutulur.
Yapı: {"d": [tarihler], "p": {"Ürün adı|Kalem": {"Market": [[gün_sırası, fiyat], ...]}}}"""
import json, os

DOSYA = "fiyat_gecmisi.json"


def yukle(yol=DOSYA):
    if os.path.exists(yol):
        return json.load(open(yol, encoding="utf-8"))
    return {"d": [], "p": {}}


def ekle(H, U, gun):
    """U: fiyat.json'daki 'u' listesi. Fişten gelen fiyatlar (tarihli) eklenmez; yalnızca market verisi."""
    if H["d"] and gun < H["d"][-1]:
        return 0  # geçmişe kayıt eklenmez, sıra bozulmasın
    if not H["d"] or H["d"][-1] != gun:
        H["d"].append(gun)
    di = len(H["d"]) - 1
    n = 0
    for u in U:
        k = f"{u[0]}|{u[1]}"
        for f in u[3]:
            if len(f) > 4 and f[4]:
                continue
            m, p = f[0], round(float(f[1]), 2)
            s = H["p"].setdefault(k, {}).setdefault(m, [])
            if s and s[-1][0] == di:
                s[-1][1] = p
            elif not s or s[-1][1] != p:
                s.append([di, p]); n += 1
    return n


def guncelle(U, gun, yol=DOSYA):
    H = yukle(yol)
    n = ekle(H, U, gun)
    json.dump(H, open(yol, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return n
