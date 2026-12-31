"""Hangi firma broşürünü PDF olarak yayımlıyor? Yalnızca bakar, dosya indirmez."""
import html, re, sys, urllib.parse
sys.path.insert(0, "."); from katalog import FIRMA as K
from kozmetik_topla import al, izin
EK = {"Şok": ["https://kurumsal.sokmarket.com.tr/tr/firsatlar"]}
for _, ad, _, u in K:
    for a in [u] + EK.get(ad, []):
        try:
            p = urllib.parse.urlsplit(a); kok = f"{p.scheme}://{p.netloc}"
            if not izin(al(kok + "/robots.txt"))(p.path): print(ad, "| robots izin vermiyor"); continue
            h = html.unescape(al(a)).replace("\\/", "/")
            P = list(dict.fromkeys(urllib.parse.urljoin(a, x) for x in re.findall(r"""[^"'\s<>()=]+\.pdf""", h, re.I)))
            print(ad, "|", len(h), "karakter |", len(P), "pdf"); [print("   ", x) for x in P[:12]]
            if not P: print("    bağlantılar:", [x for x in dict.fromkeys(re.findall(r'(?:href|src)="([^"]*(?:katalog|catalog|insert|afis|brosur|bulten|dergi|flip|issuu)[^"]*)"', h, re.I))][:10])
        except SystemExit as e: print(ad, "|", e)
        except Exception as e: print(ad, "| hata", str(e)[:120])
