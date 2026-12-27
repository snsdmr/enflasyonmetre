"""İl il akaryakıt: fiyat geçmişi kaydı ve her ilin kendi verisinden yazılan bölümler.
Kayıt akaryakit_gecmisi.json'da durur, yalnızca fiyat değişince satır eklenir:
{"ilk": tarih, "son": tarih, "p": {"Ankara": {"b": [[tarih, fiyat], ...], "m": [...], "l": [...]}}}"""
import json, os, html
E = html.escape
DOSYA = "akaryakit_gecmisi.json"
YAKIT = (("b", "Benzin"), ("m", "Motorin"), ("l", "LPG"))

KOMSU = dict(x.split("=") for x in """Adana=Mersin,Niğde,Kayseri,Kahramanmaraş,Osmaniye,Hatay
Adıyaman=Malatya,Kahramanmaraş,Gaziantep,Şanlıurfa,Diyarbakır
Afyonkarahisar=Eskişehir,Konya,Isparta,Burdur,Denizli,Uşak,Kütahya
Ağrı=Kars,Erzurum,Muş,Bitlis,Van,Iğdır
Aksaray=Ankara,Konya,Niğde,Nevşehir,Kırşehir
Amasya=Samsun,Tokat,Yozgat,Çorum
Ankara=Eskişehir,Konya,Aksaray,Kırşehir,Kırıkkale,Çankırı,Bolu
Antalya=Muğla,Burdur,Isparta,Konya,Karaman,Mersin
Ardahan=Artvin,Erzurum,Kars
Artvin=Rize,Erzurum,Ardahan
Aydın=İzmir,Manisa,Denizli,Muğla
Balıkesir=Çanakkale,Bursa,Kütahya,Manisa,İzmir
Bartın=Zonguldak,Karabük,Kastamonu
Batman=Diyarbakır,Mardin,Siirt,Bitlis,Muş
Bayburt=Trabzon,Gümüşhane,Erzincan,Erzurum
Bilecik=Bursa,Kütahya,Eskişehir,Bolu,Sakarya
Bingöl=Erzurum,Muş,Diyarbakır,Elazığ,Tunceli,Erzincan
Bitlis=Ağrı,Muş,Batman,Siirt,Van
Bolu=Düzce,Zonguldak,Karabük,Çankırı,Ankara,Eskişehir,Bilecik,Sakarya
Burdur=Afyonkarahisar,Isparta,Antalya,Muğla,Denizli
Bursa=Balıkesir,Kütahya,Bilecik,Sakarya,Kocaeli,Yalova
Çanakkale=Balıkesir,Tekirdağ,Edirne
Çankırı=Ankara,Kırıkkale,Çorum,Kastamonu,Karabük,Bolu
Çorum=Sinop,Samsun,Amasya,Yozgat,Kırıkkale,Çankırı,Kastamonu
Denizli=Aydın,Manisa,Uşak,Afyonkarahisar,Burdur,Muğla
Diyarbakır=Bingöl,Muş,Batman,Mardin,Şanlıurfa,Adıyaman,Malatya,Elazığ
Düzce=Sakarya,Zonguldak,Bolu
Edirne=Kırklareli,Tekirdağ,Çanakkale
Elazığ=Tunceli,Bingöl,Diyarbakır,Malatya,Erzincan
Erzincan=Sivas,Giresun,Gümüşhane,Bayburt,Erzurum,Bingöl,Tunceli,Elazığ,Malatya
Erzurum=Rize,Artvin,Ardahan,Kars,Ağrı,Muş,Bingöl,Erzincan,Bayburt
Eskişehir=Bilecik,Kütahya,Afyonkarahisar,Konya,Ankara,Bolu
Gaziantep=Adıyaman,Şanlıurfa,Kilis,Hatay,Osmaniye,Kahramanmaraş
Giresun=Ordu,Sivas,Erzincan,Gümüşhane,Trabzon
Gümüşhane=Trabzon,Giresun,Erzincan,Bayburt
Hakkari=Van,Şırnak
Hatay=Adana,Osmaniye,Gaziantep
Iğdır=Kars,Ağrı
Isparta=Afyonkarahisar,Konya,Antalya,Burdur
İstanbul Anadolu=İstanbul Avrupa,Kocaeli
İstanbul Avrupa=İstanbul Anadolu,Tekirdağ,Kırklareli
İzmir=Balıkesir,Manisa,Aydın
Kahramanmaraş=Malatya,Adıyaman,Gaziantep,Osmaniye,Adana,Kayseri,Sivas
Karabük=Bartın,Kastamonu,Çankırı,Bolu,Zonguldak
Karaman=Konya,Mersin,Antalya
Kars=Ardahan,Erzurum,Ağrı,Iğdır
Kastamonu=Sinop,Çorum,Çankırı,Karabük,Bartın
Kayseri=Sivas,Kahramanmaraş,Adana,Niğde,Nevşehir,Yozgat
Kilis=Gaziantep
Kırıkkale=Ankara,Çankırı,Çorum,Yozgat,Kırşehir
Kırklareli=Edirne,Tekirdağ,İstanbul Avrupa
Kırşehir=Kırıkkale,Yozgat,Nevşehir,Aksaray,Ankara
Kocaeli=İstanbul Anadolu,Sakarya,Bursa,Yalova
Konya=Ankara,Aksaray,Niğde,Mersin,Karaman,Antalya,Isparta,Afyonkarahisar,Eskişehir
Kütahya=Bursa,Bilecik,Eskişehir,Afyonkarahisar,Uşak,Manisa,Balıkesir
Malatya=Sivas,Erzincan,Elazığ,Diyarbakır,Adıyaman,Kahramanmaraş
Manisa=İzmir,Balıkesir,Kütahya,Uşak,Denizli,Aydın
Mardin=Diyarbakır,Batman,Siirt,Şırnak,Şanlıurfa
Mersin=Antalya,Karaman,Konya,Niğde,Adana
Muğla=Aydın,Denizli,Burdur,Antalya
Muş=Erzurum,Ağrı,Bitlis,Batman,Diyarbakır,Bingöl
Nevşehir=Yozgat,Kayseri,Niğde,Aksaray,Kırşehir
Niğde=Nevşehir,Kayseri,Adana,Mersin,Konya,Aksaray
Ordu=Samsun,Tokat,Sivas,Giresun
Osmaniye=Kahramanmaraş,Gaziantep,Hatay,Adana
Rize=Trabzon,Erzurum,Artvin
Sakarya=Kocaeli,Düzce,Bolu,Bilecik,Bursa
Samsun=Sinop,Çorum,Amasya,Tokat,Ordu
Siirt=Batman,Bitlis,Van,Şırnak,Mardin
Sinop=Kastamonu,Çorum,Samsun
Şanlıurfa=Gaziantep,Adıyaman,Diyarbakır,Mardin
Şırnak=Mardin,Siirt,Van,Hakkari
Sivas=Ordu,Giresun,Erzincan,Malatya,Kahramanmaraş,Kayseri,Yozgat,Tokat
Tekirdağ=İstanbul Avrupa,Kırklareli,Edirne,Çanakkale
Tokat=Samsun,Ordu,Sivas,Yozgat,Amasya
Trabzon=Giresun,Gümüşhane,Bayburt,Rize
Tunceli=Erzincan,Bingöl,Elazığ
Uşak=Manisa,Kütahya,Afyonkarahisar,Denizli
Van=Ağrı,Bitlis,Siirt,Şırnak,Hakkari
Yalova=Kocaeli,Bursa
Yozgat=Çorum,Amasya,Tokat,Sivas,Kayseri,Nevşehir,Kırşehir,Kırıkkale
Zonguldak=Düzce,Bolu,Karabük,Bartın""".split("\n"))
KOMSU = {k: v.split(",") for k, v in KOMSU.items()}

def yukle(): return json.load(open(DOSYA, encoding="utf-8")) if os.path.exists(DOSYA) else {"ilk": "", "son": "", "p": {}}

def kaydet(H, gun, rows):
    """rows: [{ad, b, m, l}]. Aynı gün yeniden çalışırsa o günün kaydını günceller; geçmişe kayıt eklemez."""
    if not gun or gun < H["son"]: return H
    H["ilk"] = H["ilk"] or gun; H["son"] = gun
    for r in rows:
        for k, _ in YAKIT:
            if not r.get(k): continue
            s = H["p"].setdefault(r["ad"], {}).setdefault(k, [])
            if s and s[-1][0] == gun and len(s) > 1 and s[-2][1] == r[k]: s.pop()
            elif s and s[-1][0] == gun: s[-1][1] = r[k]
            elif not s or s[-1][1] != r[k]: s.append([gun, r[k]])
    return H

def yaz(H): json.dump(H, open(DOSYA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

def degisim(H, ad):
    """[(tarih, yakıt adı, eski, yeni)], yeniden eskiye."""
    r = []
    for k, y in YAKIT:
        s = H["p"].get(ad, {}).get(k, [])
        r += [(b[0], y, a[1], b[1]) for a, b in zip(s, s[1:])]
    return sorted(r, key=lambda x: x[0], reverse=True)

def bolum(H, r, fr, fmt, tr_date, slug):
    """Bir ilin sayfasına özgü bölümler: değişim geçmişi, komşu iller, Türkiye içindeki yeri."""
    ad, a = r["ad"], E(r["ad"]); by = {x["ad"]: x for x in fr}; tl = lambda x: fmt(x) + " TL"
    kr = lambda x: f"{round(abs(x) * 100)} kuruş" if abs(x) < 1 else tl(abs(x))
    isaret = lambda x: "aynı" if abs(x) < .005 else ("+" if x > 0 else "-") + tl(abs(x))
    link = lambda x: f"<a href='/akaryakit/{slug(x)}/'>{E(x)}</a>"
    g = ""
    # 1. geçmiş
    D = degisim(H, ad)
    if H["ilk"] and H["ilk"] < H["son"]:
        g += f"<h2>{a} akaryakıt fiyat geçmişi</h2>"
        if D:
            t, y, e, n = D[0]
            g += f"<p>Son değişiklik {tr_date(t)} tarihli listede: {y.lower()} {tl(e)} seviyesinden {tl(n)} seviyesine {'çıktı' if n > e else 'indi'}. 50 litrelik depoda {tl(abs(n - e) * 50)} {'fazla' if n > e else 'az'} ödeniyor.</p>"
            for k, y in YAKIT[:2]:
                s = H["p"].get(ad, {}).get(k, [])
                if len(s) > 1 and abs(s[-1][1] - s[0][1]) > .004:
                    f = s[-1][1] - s[0][1]; g += f"<p>{y}, {tr_date(H['ilk'])} gününden bu yana toplam {tl(abs(f))} (%{fmt(abs(f) / s[0][1] * 100)}) {'arttı' if f > 0 else 'azaldı'}.</p>"
            g += "<table><tr><th>Tarih</th><th>Yakıt</th><th class='mg'>Eski</th><th>Yeni</th><th>Fark</th></tr>" + "".join(f"<tr><td>{' '.join(tr_date(t).split()[:2])}<span class='mg'> {t[:4]}</span></td><td>{y}</td><td class='mg'>{tl(e)}</td><td>{tl(n)}</td><td><span class='{'up' if n > e else 'down'}'>{isaret(n - e)}</span></td></tr>" for t, y, e, n in D[:20]) + "</table>"
        else: g += f"<p>{tr_date(H['ilk'])} gününden beri {a} listesinde fiyat değişmedi.</p>"
    # 2. komşular
    K = [by[x] for x in KOMSU.get(ad, []) if x in by]
    if K:
        g += f"<h2>{a} ve komşu illerde benzin</h2>"
        uc, ph = min(K, key=lambda x: x["b"]), max(K, key=lambda x: x["b"])
        if len(K) == 1:
            f = K[0]["b"] - r["b"]
            g += f"<p>{link(K[0]['ad'])} tarafında benzin " + ("aynı fiyatta." if abs(f) < .005 else f"litrede {kr(f)} daha {'pahalı' if f > 0 else 'ucuz'}.") + "</p>"
        elif uc["b"] > r["b"] + .004: g += f"<p>Benzin, {a} listesinde bütün komşularından ucuz. En yakın fiyat {link(uc['ad'])} için {tl(uc['b'])}, en pahalı komşu ise {link(ph['ad'])}: litrede {kr(ph['b'] - r['b'])} fark var. Yola çıkacaksan depoyu burada doldurmak daha hesaplı.</p>"
        elif uc["b"] < r["b"] - .004:
            u = [x for x in K if x["b"] < r["b"] - .004]
            g += f"<p>{len(K)} komşunun {len(u)} tanesinde benzin daha ucuz. En düşüğü {link(uc['ad'])}: litrede {kr(r['b'] - uc['b'])}, 50 litrede {tl((r['b'] - uc['b']) * 50)} fark ediyor."
            g += (f" {link(ph['ad'])} ise litrede {kr(ph['b'] - r['b'])} daha pahalı.</p>" if ph["b"] > r["b"] + .004 else " Daha pahalı komşu yok.</p>")
        else: g += f"<p>Benzin, en ucuz komşusu {link(uc['ad'])} ile aynı fiyatta." + (f" {link(ph['ad'])} litrede {kr(ph['b'] - r['b'])} daha pahalı." if ph["b"] > r["b"] + .004 else "") + "</p>"
        g += "<table><tr><th>İl</th><th>Benzin</th><th>Fark</th><th>Motorin</th></tr>" + "".join(f"<tr><td>{link(x['ad'])}</td><td>{tl(x['b'])}</td><td>{isaret(x['b'] - r['b'])}</td><td>{tl(x['m'])}</td></tr>" for x in sorted(K, key=lambda x: x["b"])) + "</table>"
    # 3. Türkiye içindeki yeri
    g += f"<h2>Türkiye'de {a} ne kadar pahalı?</h2>"
    ob = sum(x["b"] for x in fr) / len(fr); f = r["b"] - ob; lo = min(fr, key=lambda x: x["b"])
    cum = [f"Benzin, iller ortalamasının {kr(f)} {'üstünde' if f > 0 else 'altında'}." if abs(f) >= .005 else "Benzin, iller ortalamasıyla aynı."]
    cum.append("Listenin en ucuz benzini burada." if lo["b"] >= r["b"] - .004 else f"En ucuz bölge olan {link(lo['ad'])} ile arasında litrede {kr(r['b'] - lo['b'])} var; ayda 100 litre alan biri için bu {tl((r['b'] - lo['b']) * 100)} eder.")
    sb, sm = (1 + sum(1 for x in fr if x[k] < r[k] - .004) for k in "bm")
    cum.append(f"Ucuzdan pahalıya sıralamada {len(fr)} bölge içinde benzinde {sb}., motorinde {sm}. sırada.")
    lp = [x["l"] for x in fr if x.get("l")]
    if r.get("l") and lp:
        fl = r["l"] - sum(lp) / len(lp); cum.append(f"LPG litresi {tl(r['l'])}, benzin fiyatının %{fmt(r['l'] / r['b'] * 100, 0)} kadarı" + (f" ve iller ortalamasından {kr(fl)} {'pahalı' if fl > 0 else 'ucuz'}." if abs(fl) >= .005 else "."))
    return g + "<p>" + " ".join(cum) + "</p>"
