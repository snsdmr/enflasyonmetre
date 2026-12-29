"""Fiyat asistanı: tarayıcının kullanacağı özet veri (asistan.json) ve /sor/ sayfası."""
import json, math, resmi
def uret(page, D, M, LAST, fr, FG, sepet, gec, gen, ITEM_GROUP, tr_date):
    bas, bit, uyg, aylar, kesin = resmi.donem(); T = resmi.T; S = resmi.SON
    b = math.prod(1 + T[k][1] / 100 for k in aylar); ys = lambda k: (int(k[:4]), 1 if int(k[5:]) <= 6 else 2)
    e, y = resmi.TOPLU.get(ys(bas)), resmi.TOPLU.get(ys(uyg))
    H = [p for p in D["products"] if p["id"].startswith("h:") and p.get("p") and p.get("u") and p.get("m") in ("Migros", "Macrocenter") and ITEM_GROUP.get(p["i"]) != "02"]
    hid = {p["id"] for p in H}
    X = [[p["n"], p["i"], p["p"], "" if not p.get("un") or p["un"] in p["n"] else "TL/" + p["un"]] for p in D["products"] if not p["id"].startswith("mf:") and p["id"] not in hid and p.get("p") and ITEM_GROUP.get(p["i"]) != "02" and p["i"] != "Akaryakıt"]
    V = {"d": LAST, "ilk": M["base"], "gen": gen["v"], "S": S, "TU": T[S], "I": {k: round(v, 6) for k, v in resmi.IX.items()},
         "Z": {"ay": resmi.ad(uyg), "kesin": kesin, "gun": resmi.gunyaz(resmi.aciklama(bit)), "e": round((b - 1) * 100, 4), "m": None if e is None or y is None else round(((1 + y / 100) * max(1, b / (1 + e / 100)) - 1) * 100, 4)},
         "KR": [resmi.ad(resmi.kay(S, 1)), round(resmi.kira(S), 4)], "F": [[r["ad"], r["b"], r["m"], r.get("l")] for r in fr], "FD": (D.get("fuel") or {}).get("d", LAST), "FG": FG,
         "LV": D.get("marketLevel") or [], "V": sepet, "GE": gec, "X": X, "MX": [[p["n"], p["i"], "", [[p["m"], p["p"], round(p["u"], 2), p.get("un") or ""]], ""] for p in H], "G01": [k for k, g in ITEM_GROUP.items() if g == "01"]}
    json.dump(V, open("asistan.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    g = """<h1>Pinti AI'a sor</h1><p class='lead'>Senin paranı senden çok düşünen fiyat asistanı. Ne kaç para, nerede ucuz, geçen hafta kaçtı, maaşın yeter mi? Yaz, sitenin güncel verisiyle hesaplayalım.</p>
<p style="margin:22px 0"><button class="btn" type="button" data-sor>Pinti'ye sor</button></p>
<h2>Neler sorabilirsin?</h2><div class='hzr so'><button type='button' data-sor>2 kg domates ve 5 litre ayçiçek yağı en ucuz nerede?</button><button type='button' data-sor>Bu ay en çok ne pahalandı?</button><button type='button' data-sor>Yumurtayı geçen hafta alsaydım ne kadar öderdim?</button><button type='button' data-sor>Peyniri 250 liraya aldım, pahalı mı?</button><button type='button' data-sor>28.000 alıyordum, 35.000 oldu, zararda mıyım?</button><button type='button' data-sor>Maaşım 45.000, 4 kişiyiz, kira 18.000, yeter mi?</button></div>
<h2 id='nasil'>Nasıl çalışır?</h2><p>Yapay zekâ yalnızca sorunun ne hakkında olduğunu anlar. Cevaptaki bütün rakamları sitenin fiyat kayıtları ve TÜİK verisi hesaplar, yapay zekâ fiyat yazmaz. Bu yüzden fiyat dışındaki sorulara cevap vermez, gelecek tahmini de yapmaz.</p><p>Net sorular hiçbir yere gönderilmeden cihazında yanıtlanır. Ötekilerde soru metni Google Gemini ya da Mistral servisine gider. Maaş gibi 1.000 ve üstü tutarlar metinden çıkarılır. Yine de adını, telefonunu ya da başka kişisel bilgini yazma. Ayrıntı <a href='/gizlilik/'>gizlilik sayfasında</a>.</p>"""
    return [page("/sor/", "Pinti AI fiyat asistanı: ne kaç para, nerede ucuz? | Enflasyonmetre", "Sorunu yaz, güncel market ve akaryakıt fiyatlarıyla anında cevap al: ne kaç para, nerede ucuz, geçen hafta kaçtı, maaşım yeter mi?", g)]
