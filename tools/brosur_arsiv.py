"""Broşür arşivi. Her gün firmaların kendi sitelerinde PDF olarak yayımladığı broşürlere bakar; yenisi varsa kaydeder.
PDF ve sayfa görselleri bu deponun GitHub "Releases" bölümünde (brosur-...), kapaklar assets/brosur/ altında durur.
Kayıt: veri/brosur.json {"k": {firma: son başarılı kontrol}, "b": [{id, m, ad, t, ilk, son, s: sayfa, mb, pdf, u: [kaynak adresler]}]}"""
import datetime, glob, hashlib, html, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from kozmetik_topla import al, izin, UA
DEPO = os.environ.get("GITHUB_REPOSITORY", "snsdmr/enflasyonmetre"); F = "veri/brosur.json"
duz = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
TARIH = r"\d{1,2}(?: ?[A-Za-zÇĞİÖŞÜçğıöşü]+)?(?: \d{4})? ?[-–] ?\d{1,2} [A-Za-zÇĞİÖŞÜçğıöşü]+(?: \d{4})?"
def sayfa(u):
    p = urllib.parse.urlsplit(u)
    if not izin(al(f"{p.scheme}://{p.netloc}/robots.txt"))(p.path): raise SystemExit("robots.txt izin vermiyor")
    return al(u)
def sok():
    k = "https://kurumsal.sokmarket.com.tr"; O = []
    for u, ic in re.findall(r'<a[^>]+href="(/uploads/pdf/[\w.\-]+\.pdf)"[^>]*>(.*?)</a>', sayfa(k + "/tr/firsatlar"), re.S):
        t = duz(ic).replace("İndir", "").replace("⬇", "").strip(); m = re.search(TARIH, t)
        O.append(((t[:m.start()] if m else t).strip() or "Haftanın Fırsatları", m[0] if m else "", k + u))
    return O
def hakmar():
    h = sayfa("https://hakmarexpress.com.tr/kataloglar").replace('\\"', '"')
    return [(duz(g), duz(t), u) for t, g, u in re.findall(r'"id":\d+,"header":"([^"]*)","description":"[^"]*","sequence":\d+,"groupId":\d+,"groupName":"([^"]*)".{0,400}?"targetUrl":"(https://[^"]+\.pdf)"', h)]
def watsons():
    h = html.unescape(sayfa("https://katalog.watsons.com.tr/")).replace("\\/", "/")
    t = duz((re.findall(r"<title>([^<]*)", h) or [""])[0]).replace("Watsons - ", ""); t = re.sub(r" - Sayfa.*", "", t)
    return [(t or "Katalog", "", u) for u in re.findall(r"https://view\.publitas\.com/[\w/\-]+/pdfs/[\w\-]+\.pdf", h)[:1]]
FIRMA = {"Şok": sok, "Hakmar Express": hakmar, "Watsons": watsons}
def indir(u, yol):
    """Dosya sunucusunun robots.txt'i varsa ona uyulur; hiç yoksa (4xx) kısıt yok sayılır."""
    p = urllib.parse.urlsplit(u)
    try: k = urllib.request.urlopen(urllib.request.Request(f"{p.scheme}://{p.netloc}/robots.txt", headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code >= 500 or e.code == 429: raise
        k = ""
    if not izin(k)(p.path): raise ValueError("robots.txt izin vermiyor")
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=180).read(150_000_000)
    if b[:5] != b"%PDF-": raise ValueError("PDF değil")
    open(yol, "wb").write(b); return hashlib.sha256(b).hexdigest()
def isle(pdf, id_, d):
    """Kapak (depoda) ve bütün sayfalar (Releases'e gidecek)"""
    from PIL import Image
    subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=92", "-scale-to", "1500", "-l", "80", pdf, f"{d}/x"], check=True)
    L = sorted(glob.glob(f"{d}/x-*.jpg"))
    if not L: raise ValueError("sayfa çıkmadı")
    os.makedirs("assets/brosur", exist_ok=True); O = []
    for i, f in enumerate(L, 1):
        im = Image.open(f).convert("RGB")
        if i == 1: k = im.copy(); k.thumbnail((640, 900)); k.save(f"assets/brosur/{id_}.webp", quality=78, method=6)
        im.save(f"{d}/s{i:02d}.webp", quality=72, method=5); O.append(f"{d}/s{i:02d}.webp"); os.remove(f)
    return O
def yukle(etiket, baslik, not_, dosyalar):
    a = ["-R", DEPO]
    if subprocess.run(["gh", "release", "create", etiket, *dosyalar, *a, "--title", baslik, "--notes", not_, "--latest=false"]).returncode:
        subprocess.run(["gh", "release", "upload", etiket, *dosyalar, *a, "--clobber"], check=True)
def calis(bugun, FIRMA=FIRMA, indir=indir, yukle=yukle):
    z = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}
    if not isinstance((z.get("b") or [{}])[0], dict): z = {}
    z = {"k": z.get("k", {}), "b": z.get("b", [])}; yeni = 0
    for m, oku in FIRMA.items():
        try: L = oku()
        except (Exception, SystemExit) as e: print(m, "okunamadı:", e); continue
        if not L: print(m, "PDF bulunamadı, eski kayıt duruyor"); continue
        z["k"][m] = bugun
        for ad, t, u in L:
            v = next((x for x in z["b"] if u in x["u"]), None)
            if v: v["son"] = bugun; continue
            d = "/tmp/brosur"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            try:
                h = indir(u, f"{d}/ham.pdf"); v = next((x for x in z["b"] if x["h"] == h[:16]), None)
                if v: v["u"].append(u); v["son"] = bugun; continue       # aynı dosya, yeni adres
                kisa = {"Şok": "sok", "Hakmar Express": "hakmar", "Watsons": "watsons"}.get(m, "firma"); id_ = f"{kisa}-{bugun}-{h[:6]}"
                S = isle(f"{d}/ham.pdf", id_, d); pdf = f"{d}/{id_}.pdf"; os.rename(f"{d}/ham.pdf", pdf); mb = round(os.path.getsize(pdf) / 1e6, 1)
                yukle(f"brosur-{id_}", f"{m}: {ad} {t}".strip(), f"{m} tarafından yayımlanan broşür. Hakları {m} firmasına aittir. Kaynak: {u}", [pdf] + S)
                z["b"].append({"id": id_, "m": m, "ad": ad, "t": t, "ilk": bugun, "son": bugun, "s": len(S), "mb": mb, "h": h[:16], "pdf": f"https://github.com/{DEPO}/releases/download/brosur-{id_}/{id_}.pdf", "u": [u]}); yeni += 1
                print("yeni:", m, "|", ad, "|", t, "|", len(S), "sayfa", mb, "MB")
                os.makedirs("veri", exist_ok=True); json.dump(z, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            except Exception as e: print("alınamadı:", m, ad, u, e)
            time.sleep(2)
    os.makedirs("veri", exist_ok=True); json.dump(z, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(z["b"]), "broşür arşivde,", yeni, "yeni"); return z
if __name__ == "__main__": calis((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime("%Y-%m-%d"))
