"""İstanbul çıkışlı uçak bileti fiyatları: Travelpayouts (Aviasales) resmi veri servisi, günde bir kez. veri/ucak.json
Fiyatlar kullanıcıların son günlerde yaptığı aramalardan gelir, tek yön ve kişi başıdır. Anahtar: TRAVELPAYOUTS_TOKEN (GitHub gizli değişkeni).
Yapı: {"d", "u": {kod: {"YYYY-AA": [fiyat, gün, havayolu, aktarma]}}, "h": {kod: [[tarih, en düşük fiyat], ...]}}"""
import datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request
SEHIR = {"AYT": "Antalya", "IZM": "İzmir", "ANK": "Ankara", "ADA": "Adana", "TZX": "Trabzon", "BJV": "Bodrum", "DLM": "Dalaman", "GZT": "Gaziantep", "DIY": "Diyarbakır", "ASR": "Kayseri",
         "LON": "Londra", "BER": "Berlin", "AMS": "Amsterdam", "PAR": "Paris", "FRA": "Frankfurt", "DUS": "Düsseldorf", "CGN": "Köln", "BAK": "Bakü", "DXB": "Dubai", "ROM": "Roma"}
YER = "veri/ucak.json"
def aylar(b, n=4): return [f"{b.year + (b.month - 1 + i) // 12}-{(b.month - 1 + i) % 12 + 1:02d}" for i in range(n)]
def sor(kod, ay, anahtar):
    q = urllib.parse.urlencode({"origin": "IST", "destination": kod, "departure_at": ay, "one_way": "true", "currency": "try", "market": "tr", "sorting": "price", "limit": 30})
    r = urllib.request.Request("https://api.travelpayouts.com/aviasales/v3/prices_for_dates?" + q, headers={"X-Access-Token": anahtar, "User-Agent": "enflasyonmetre-bot/1.0"})
    for i in range(3):
        try:
            j = json.load(urllib.request.urlopen(r, timeout=30)); return j.get("data") or []
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): raise SystemExit(f"anahtar kabul edilmedi ({e.code})")
        except Exception as e: print("tekrar", kod, ay, type(e).__name__)
        time.sleep(10 * (i + 1))
    return []
def main():
    an = os.environ.get("TRAVELPAYOUTS_TOKEN")
    if not an: print("TRAVELPAYOUTS_TOKEN yok, uçak fiyatı alınmadı"); return
    b = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).date(); g = b.isoformat()
    E = json.load(open(YER, encoding="utf-8")) if os.path.exists(YER) else {"h": {}}; U = {}
    for k in SEHIR:
        for ay in aylar(b):
            x = [v for v in sor(k, ay, an) if isinstance(v.get("price"), (int, float)) and v["price"] > 100 and v.get("departure_at", "")[:10] >= g]
            if x: v = min(x, key=lambda v: v["price"]); U.setdefault(k, {})[ay] = [v["price"], v["departure_at"][:10], v.get("airline", ""), v.get("transfers", 0)]
            time.sleep(.5)
    if len(U) < 8: raise SystemExit(f"eksik okundu ({len(U)} şehir), eski dosya korunuyor")
    H = E["h"]
    for k, A in U.items():
        h = H.setdefault(k, []); p = min(v[0] for v in A.values())
        if h and h[-1][0] == g: h[-1][1] = p
        else: h.append([g, p])
    os.makedirs("veri", exist_ok=True); json.dump({"d": g, "u": U, "h": H}, open(YER, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("yazıldı", len(U), "şehir")
if __name__ == "__main__": main()
