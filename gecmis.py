"""Sepetin geçmişteki tahmini tutarı için TÜİK gıda endeksi. Yeni ay açıklanınca kendini günceller."""
import json, re, datetime, urllib.request
AY = "ocak subat mart nisan mayis haziran temmuz agustos eylul ekim kasim aralik".split()
AD = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
def ekle(m, n):
    y, a = map(int, m.split("-")); t = y * 12 + a - 1 + n
    return f"{t // 12}-{t % 12 + 1:02d}"
def bul(html):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).replace("&#038;", "&")
    m = re.search(r"gıda ve alkolsüz içeceklerde aylık\s*%\s*(\d+,\d+)\s*(arttı|azaldı)", t)
    return None if not m else float(m[1].replace(",", ".")) * (1 if m[2] == "arttı" else -1)
def cek(m):
    y, a = map(int, m.split("-")); v = []
    for u in (f"https://teksif.org.tr/tuketici-fiyat-endeksi-{AY[a-1]}-{y}/", f"https://toprakisveren.org.tr/index.php/duyurular/tuketici-fiyat-endeksi-{AY[a-1]}-{y}/"):
        try:
            h = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (enflasyonmetre.online)"}), timeout=20).read().decode("utf-8", "replace")
            x = bul(h)
            print("TÜFE gıda", m, u.split("/")[2], x)
            if x is not None: v.append(x)
        except Exception as e: print("TÜFE gıda", m, u.split("/")[2], str(e)[:60])
    return v[0] if v and max(v) == min(v) and -6 < v[0] < 15 else None
def satirlar(bugun):
    d = json.load(open("tufe_gida.json", encoding="utf-8")); A = d["aylik"]
    son = max(A); yeni = ekle(son, 1); b = datetime.date.fromisoformat(bugun)
    if (b.isoformat()[:7] > yeni) and (b.isoformat()[:7] > ekle(yeni, 1) or b.day >= 3):
        x = cek(yeni)
        if x is not None:
            A[yeni] = x; son = yeni
            json.dump(d, open("tufe_gida.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    S = {son: 1.0}; m = son                       # düzey: son ay = 1
    while m in A: S[ekle(m, -1)] = S[m] / (1 + A[m] / 100); m = ekle(m, -1)
    for y in sorted(d["yillik"], reverse=True):
        if y in S: S.setdefault(ekle(y, -12), S[y] / (1 + d["yillik"][y] / 100))
    r = [(f"{n} ay önce", S[ekle(son, -n)]) for n in (1, 3, 6)] + [("1 yıl önce", S[ekle(son, -12)])]
    for k in sorted((k for k in S if k < ekle(son, -12) and k <= "2024-11"), reverse=True):
        n = (int(son[:4]) - int(k[:4]))
        r.append((f"{n} yıl önce" if ekle(son, -12 * n) == k else f"{AD[int(k[5:]) - 1]} {k[:4]}", S[k]))
    return [[a, round(v, 5)] for a, v in r], f"{AD[int(son[5:]) - 1]} {son[:4]}"
if __name__ == "__main__":
    print(satirlar(str(datetime.date.today()))); cek(max(json.load(open("tufe_gida.json", encoding="utf-8"))["aylik"]))
