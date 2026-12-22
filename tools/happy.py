"""Happy Center'ın herkese açık fiyatlarını günde bir kez okur, veri/zincir-happy.json dosyasına yazar.
Yapay zeka kullanmaz. Üye girişi yapmaz, istekler arasında bekler. Eksik okursa eski dosyaya dokunmaz."""
import datetime, html, json, os, re, sys, time, urllib.parse, urllib.request
K = "https://www.happycenter.com.tr"
OUT = "veri/zincir-happy.json"
UA = "enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online/hakkinda/)"
bugun = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).strftime("%Y-%m-%d")
eski = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"d": "", "u": {}}
if eski["d"] == bugun and "--zorla" not in sys.argv: print("bugün zaten alındı"); sys.exit()

def al(yol):
    for i in range(3):
        try:
            r = urllib.request.Request(K + yol, headers={"User-Agent": UA, "Accept-Language": "tr"})
            return urllib.request.urlopen(r, timeout=40).read().decode("utf-8", "replace")
        except Exception as e:
            hata = e; time.sleep(5 * (i + 1))
    print("okunamadı", yol, hata); return ""
duz = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

ana = al("/")
kat = []
for h in re.findall(r'href="(/[^"?#]+/[^"?#/]+)"', ana):
    h = urllib.parse.unquote(html.unescape(h))
    if re.match(r"/(Kuru_Gıda|Taze_Ürünler|Gıda_Dışı|Bebek)/[^/]+$", h) and h not in kat: kat.append(h)
print(len(ana), "bayt,", len(kat), "reyon:", kat)
u = {}
for k in kat:
    n0 = len(u); s = 1
    while s <= 80:
        t = al(urllib.parse.quote(k) + f"?page={s}")
        yeni = 0
        for b in re.split(r'class="[^"]*desktop-product-card', t)[1:]:
            ad = re.search(r'desktop-product-name.*?</p>', b, re.S); fi = re.search(r'desktop-product-price.*?</p>', b, re.S)
            yol = re.search(r'href="(/[^"]+)"', b)
            if not (ad and fi and yol): continue
            f = re.search(r"([\d.]+,\d\d)\s*TL", duz("<" + fi.group(0)))
            if not f: continue
            f = float(f.group(1).replace(".", "").replace(",", ".")); ad = duz("<" + ad.group(0)); yol = html.unescape(yol.group(1))
            if f > 0 and ad and yol not in u: u[yol] = [ad, f, k.split("/")[2].replace("_", " ")]; yeni += 1
        if not yeni: break
        s += 1; time.sleep(1)
    print(k, s - 1, "sayfa,", len(u) - n0, "ürün", flush=True)
print("toplam", len(u))
if len(u) < 500 or len(u) < .6 * len(eski["u"]): print("eksik okundu, eski dosya korunuyor"); sys.exit(1)
for y, x in u.items():   # x[3] = önceki gün fiyatı (değiştiyse)
    e = eski["u"].get(y)
    if e and eski["d"] and e[1] != x[1]: x.append(e[1])
os.makedirs("veri", exist_ok=True)
json.dump({"k": "happy", "ad": "Happy Center", "url": K, "d": bugun, "od": eski["d"], "u": u}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
