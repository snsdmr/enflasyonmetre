"""İstanbul çıkışlı otobüs biletleri: her hat için o gün satışta görünen seferlerin en ucuzu ve ortancası.
veri/otobus.json {"son": gün, "h": {hat: [[gün, en ucuz, ortanca, sefer], ...]}}   Günde bir kez, hat başına tek istek."""
import datetime, html, json, os, re, statistics, time
from kozmetik_topla import al, izin
K = "https://www.obilet.com"; F = "veri/otobus.json"
HAT = {"Ankara": "ankara", "İzmir": "izmir", "Bursa": "bursa", "Antalya": "antalya", "Eskişehir": "eskisehir", "Konya": "konya", "Trabzon": "trabzon", "Samsun": "samsun", "Adana": "adana", "Gaziantep": "gaziantep", "Diyarbakır": "diyarbakir", "Edirne": "edirne", "Çanakkale": "canakkale", "Kayseri": "kayseri"}
def coz(h):
    x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S)))
    return [int(float(p.replace(".", "").replace(",", "."))) for p in re.findall(r"(\d[\d.,]*) TL \d\d:\d\d \d\d:\d\d", x)]
def calis(bugun, al=al, bekle=2):
    z = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"son": "", "h": {}}
    if z["son"] == bugun: print("bugünün kaydı var"); return z
    iz = izin(al(K + "/robots.txt")); n = 0
    for ad, s in HAT.items():
        y = f"/otobus-bileti/istanbul-{s}"
        if not iz(y): print(ad, "robots izin vermiyor"); continue
        P = [p for p in coz(al(K + y)) if 100 <= p <= 10000]; time.sleep(bekle)
        if len(P) < 5: print(ad, "yetersiz sefer", len(P)); continue
        z["h"].setdefault(ad, []).append([bugun, min(P), round(statistics.median(P)), len(P)]); n += 1; print(ad, min(P), round(statistics.median(P)), len(P))
    if n < 5: raise SystemExit("yeterli hat okunamadı, kayıt yazılmadı")
    z["son"] = bugun; os.makedirs("veri", exist_ok=True); json.dump(z, open(F, "w", encoding="utf-8"), ensure_ascii=False); print(n, "hat"); return z
if __name__ == "__main__": calis((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime("%Y-%m-%d"))
