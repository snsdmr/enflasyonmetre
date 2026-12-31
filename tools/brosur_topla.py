"""Marketin kendi sitesinde PDF olarak yayımladığı güncel broşürlerin adresini okur: veri/brosur.json
Dosya kopyalanmaz: önizleme ve indirme marketin kendi adresinden yapılır. Yapı: {"d", "b": [[market, ad, tarih, adres], ...]}"""
import datetime, html, json, os, re
from kozmetik_topla import al, izin
def sok():
    K = "https://kurumsal.sokmarket.com.tr"
    if not izin(al(K + "/robots.txt"))("/tr/firsatlar"): return []
    h = al(K + "/tr/firsatlar"); O = []
    for u, ic in re.findall(r'<a[^>]+href="(/uploads/pdf/[\w.\-]+\.pdf)"[^>]*>(.*?)</a>', h, re.S):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", ic))).replace("İndir", "").replace("⬇", "").strip()
        m = re.search(r"\d{1,2}(?: \w+)? ?- ?\d{1,2} \w+(?: \d{4})?", t)
        O.append(["Şok", (t[:m.start()] if m else t).strip() or "Haftanın Fırsatları", m[0] if m else "", K + u])
    return list({x[3]: x for x in O}.values())
if __name__ == "__main__":
    B = sok()
    if not B: raise SystemExit("broşür bulunamadı, eski kayıt korunuyor")
    g = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime("%Y-%m-%d")
    os.makedirs("veri", exist_ok=True); json.dump({"d": g, "b": B}, open("veri/brosur.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(B), "broşür")
