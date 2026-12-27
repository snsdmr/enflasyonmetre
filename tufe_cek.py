#!/usr/bin/env python3
"""TÜFE aylık ve yıllık değişim oranlarını Merkez Bankası'nın tablosundan alır (kaynak veri: TÜİK).
Tablo okunamazsa eldeki tufe.json olduğu gibi kalır; site bozulmaz."""
import json, os, re, subprocess, sys
URL = "https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Istatistikler/Enflasyon+Verileri/Tuketici+Fiyatlari"

def oku(html):
    t = re.sub(r"<[^>]+>", " ", html).replace("&nbsp;", " ")
    return {f"{y}-{a}": [float(yl), float(ay)] for a, y, yl, ay in re.findall(r"\b(0[1-9]|1[0-2])-(20\d\d)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)", t)}

def main():
    eski = json.load(open("tufe.json", encoding="utf-8")) if os.path.exists("tufe.json") else {}
    h = subprocess.run(["curl", "-sL", "--retry", "3", "-m", "60", URL], capture_output=True).stdout.decode("utf-8", "replace")
    yeni = oku(h)
    if len(yeni) < 260 or max(yeni) < max(eski or ["0"]):
        print("TÜFE tablosu okunamadı, eldeki veri kullanılıyor:", len(yeni), "satır"); return 0
    if eski and sum(yeni.get(k) != v for k, v in eski.items()) > 24:
        print("TÜFE tablosu beklenenden çok farklı, eldeki veri kullanılıyor"); return 0
    if yeni != eski:
        json.dump(dict(sorted(yeni.items())), open("tufe.json", "w", encoding="utf-8"), separators=(",", ":"))
    print("TÜFE:", len(yeni), "ay, son", max(yeni), yeni[max(yeni)]); return 0

if __name__ == "__main__": sys.exit(main())
