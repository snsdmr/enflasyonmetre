"""Günlük kur ve altın kaydı: veri/piyasa.json {"t": saat, "s": {sembol: [alış, satış, değişim]}, "g": {gün: {sembol: satış}}}
Kaynak: Trunçgil Finans API (ücretsiz, anahtarsız). Günde bir kez yazılır; ekrandaki canlı rakamı assets/piyasa.js tazeler."""
import json, os, urllib.request
S = "USD EUR GBP CHF SAR GRA CEYREKALTIN YARIMALTIN TAMALTIN CUMHURIYETALTINI YIA GUMUS".split(); F = "veri/piyasa.json"
def isle(j, eski):
    t = j["meta"]["updated_at"]; s = {}
    for k in S:
        x = j["data"].get(k) or {}; a, b = x.get("buying"), x.get("selling")
        if a and b and 0 < a <= b * 1.001 and b < a * 1.2: s[k] = [a, b, x.get("change") or 0]
    if not all(k in s for k in ("USD", "EUR", "GRA", "CEYREKALTIN")): raise SystemExit("eksik veri, eski kayıt korunuyor")
    g = dict(eski.get("g", {})); g[t[:10]] = {k: v[1] for k, v in s.items()}
    return {"t": t[:16], "s": s, "g": dict(sorted(g.items())[-400:])}
if __name__ == "__main__":
    eski = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}
    r = urllib.request.Request("https://finans.truncgil.com/api/v1/rates", headers={"User-Agent": "enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)"})
    j = json.load(urllib.request.urlopen(r, timeout=30))
    if j["meta"]["updated_at"][:10] == eski.get("t", "")[:10]: print("bugünün kaydı var")
    else: json.dump(isle(j, eski), open(F, "w", encoding="utf-8"), ensure_ascii=False); print("yazıldı")
