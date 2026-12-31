"""/istanbul-trafik/: canlı yoğunluk, geçmiş grafiği, ilçe ve köprü ayrıntısı. Olağan değerler İBB'nin 28 günlük saatlik kaydından (TIP)."""
import hashlib, json, os
TIP_GUN = ("2026-12-04", "2026-12-31")
TIP = [[int(x) for x in g.split()] for g in """11 6 5 5 5 7 28 60 70 61 51 45 43 42 46 52 59 70 73 56 30 20 14 7
2 1 1 1 1 4 23 57 71 64 57 52 51 51 54 59 68 78 80 69 45 31 24 13
5 3 3 3 3 5 21 52 64 58 52 49 50 50 54 60 68 79 82 68 45 30 22 13
4 2 1 2 2 3 19 47 56 53 48 46 49 51 56 63 70 80 82 71 47 29 21 12
6 3 5 5 6 6 25 52 61 56 53 51 55 46 58 69 76 84 85 76 55 38 31 26
17 7 4 4 4 4 9 14 22 30 37 43 51 58 66 73 73 73 71 63 47 38 41 34
25 13 5 4 3 4 5 7 6 6 12 16 26 37 49 55 55 57 55 46 33 33 33 23""".split("\n")]
GUN = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
def uret(page, tr_date, faq_ld, faq_html):
    v = lambda f: hashlib.md5(open(f, "rb").read()).hexdigest()[:8]
    r = open("relay_fis.txt").read().strip() if os.path.exists("relay_fis.txt") else ""
    ic = [round(sum(TIP[g][s] for g in range(5)) / 5) for s in range(24)]
    ak, sb = max(range(24), key=lambda s: ic[s]), max(range(5, 12), key=lambda s: ic[s]); og = min(range(10, 16), key=lambda s: ic[s]); top = max(((TIP[g][s], g, s) for g in range(7) for s in range(24)))
    def kare(x): a = min(1, x / 90); return f"background:rgb({255 - int(a * 112)},{250 - int(a * 250)},{250 - int(a * 246)});color:{'#fff' if x >= 42 else '#1d1d1f'}"
    isi = "<div class='kay_'><table class='isi'><tr><th></th>" + "".join(f"<th>{s:02d}</th>" for s in range(6, 24)) + "</tr>" + "".join(f"<tr><th>{GUN[g]}</th>" + "".join(f"<td style='{kare(TIP[g][s])}'>{TIP[g][s]}</td>" for s in range(6, 24)) + "</tr>" for g in range(7)) + "</table></div>"
    donem = f"{tr_date(TIP_GUN[0])} ile {tr_date(TIP_GUN[1])} arası"
    h = f"""<h1>İstanbul trafik yoğunluğu</h1><p class='lead'>Şu anki yoğunluk, olağan düzeyle farkı, ilçe ilçe ve köprü köprü durum.</p>
<div id='trf' data-r='{r}' data-h='/assets/trafik-harita.txt?v={v("assets/trafik-harita.txt")}' data-tip='{json.dumps(TIP, separators=(",", ":"))}'>
<div class='tr_ust'><div><b id='tr-n'>–</b><span id='tr-d'>yükleniyor</span></div><div><small>Avrupa</small><b id='tr-av'>–</b></div><div><small>Anadolu</small><b id='tr-an'>–</b></div><p id='tr-o'>%0 yollar boş, %100 tamamen kilitli demektir.</p></div>
<h2>Trafik geçmişi</h2><div class='cip'><button type='button' data-a='g' aria-pressed='true'>Son 24 saat</button><button type='button' data-a='h'>7 gün</button><button type='button' data-a='a'>28 gün</button><button type='button' data-a='y'>1 yıl</button></div>
<div class='trg' id='tr-g'></div><p class='kucuk' id='tr-ol'>Kırmızı çizgi gerçekleşen, kesik gri çizgi o gün ve saat için olağan yoğunluk.</p>
<h2>Boğaz geçişleri</h2><div class='tr_b' id='tr-b'></div>
<div id='tr-pk' hidden><h2 id='tr-pa'></h2><div class='trg' id='tr-p'></div></div>
<h2>İlçe ilçe trafik</h2><p class='alt_'>Ana yolların yüzde kaçı yoğun ya da çok yoğun, ortalama hız kaç? Saat <span id='tr-s'>–</span>. İlçeye bas, geçmişini gör.</p><div class='tr_i' id='tr-i'></div>
<h2>Kavşak, tünel ve viyadükler</h2><p class='alt_'>Çevresindeki yol parçalarının ortalaması. Birine bas, geçmişini gör.</p><div id='tr-y'></div></div>
<h2>Hangi saatte yola çıkmalı?</h2><p>Hafta içi en yoğun saat <b>{ak:02d}.00</b>, ortalama %{ic[ak]}. Sabah zirvesi {sb:02d}.00'de, ortalama %{ic[sb]}. İki zirve arasında en rahat saat {og:02d}.00, ortalama %{ic[og]}. Haftanın en zor anı {GUN[top[1]].lower() if GUN[top[1]] != 'Salı' else 'salı'} {top[2]:02d}.00, ortalama %{top[0]}. Pazar sabahı 10.00'a kadar yollar neredeyse boş.</p>{isi}<p class='kucuk'>Saatlere göre ortalama yoğunluk (%), {donem}. Yılbaşı haftası bu döneme dahildir.</p>"""
    qa = [("İstanbul'da trafik en çok saat kaçta yoğun?", f"Hafta içi {ak:02d}.00'de. {donem} ortalama yoğunluk %{ic[ak]} oldu. Sabah ise {sb:02d}.00'de %{ic[sb]}."), ("Trafik yoğunluğu yüzdesi ne anlama geliyor?", "İstanbul Büyükşehir Belediyesi'nin hesapladığı orandır. %0 yolların boş, %100 tamamen kilitli olduğu anlamına gelir."), ("İlçe oranı ile İstanbul oranı neden farklı?", "İstanbul oranını İBB hesaplar. İlçe oranını biz, İBB'nin yol parçası verisinden hesaplarız: ilçedeki ana yolların uzunluk olarak yüzde kaçı yoğun ya da çok yoğun. İkisi aynı ölçü değildir.")]
    h += faq_html(qa) + f"<p class='kucuk'>Veri: İstanbul Büyükşehir Belediyesi. Köprü ve kavşak adları: © OpenStreetMap katkıda bulunanlar. Hesaplama Enflasyonmetre'nindir.</p><script src='/assets/trafik.js?v={v('assets/trafik.js')}' defer></script>"
    return [page("/istanbul-trafik/", "İstanbul trafik yoğunluğu: anlık, ilçe ve köprü", f"İstanbul'da trafik şu an yüzde kaç? Son 24 saat, 7 gün ve 1 yıllık grafik; ilçe, köprü ve kavşak durumu. Hafta içi en yoğun saat {ak:02d}.00.", h, extra_ld=[faq_ld(qa)])]
