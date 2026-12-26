"""Rehber yazıları ve kullanım koşulları. Rakamlar yazının üstündeki tarihe aittir, sonradan değişmez."""
import html, json
E = html.escape
T = "2026-12-26"
Y = []
def yazi(slug, baslik, ozet, govde): Y.append((slug, baslik, ozet, govde))

yazi("en-ucuz-market-hangisi", "En ucuz market hangisi? 132 üründe karşılaştırdık", "Aynı marka ve gramajdaki 132 ürünü en az üç zincirde karşılaştırdık. Tek bir ucuz market yok: hangi zincir kaç üründe önde, fark ne kadar?", """
<p class='lead'>Tek cümlelik cevap BİM. Ama 132 ürünün 95'inde en ucuz fiyat BİM'de değildi. Asıl kazanç marketi değil, ürünü seçmekten geliyor.</p>
<h2>Nasıl karşılaştırdık?</h2>
<p>26 Aralık 2026 fiyatlarında, aynı marka ve aynı gramajla en az üç zincirde satılan 132 ürünü aldık. Market markalı ürünleri dışarıda bıraktık, çünkü bir zincirin kendi makarnasıyla ötekininki aynı ürün sayılmaz. Fiyatlar İstanbul Kadıköy çevresindeki şubelerden.</p>
<h2>Hangi zincir kaç üründe en ucuz?</h2>
<table><tr><th>Zincir</th><th>Karşılaştırmaya giren ürün</th><th>En ucuz olduğu ürün</th></tr><tr><td>BİM</td><td>52</td><td>34</td></tr><tr><td>A101</td><td>71</td><td>29</td></tr><tr><td>CarrefourSA</td><td>106</td><td>23</td></tr><tr><td>Tarım Kredi</td><td>61</td><td>22</td></tr><tr><td>Şok</td><td>61</td><td>18</td></tr><tr><td>Hakmar</td><td>48</td><td>10</td></tr><tr><td>Migros</td><td>92</td><td>9</td></tr></table>
<p>İki zincir en düşük fiyatı paylaşıyorsa ikisine de yazdık. 6 üründe fiyat bütün zincirlerde aynı olduğu için o ürünler sayıma girmedi.</p>
<p>Tabloyu okurken bir şeye dikkat et: her zincir her ürünü satmıyor. BİM'in rafında bu markaların yalnızca 52'si var, ama girdiği her üç üründen ikisinde en ucuz o. CarrefourSA ise 106 ürünle en geniş rafa sahip ve kampanyaları sayesinde 23 üründe öne geçiyor. Migros 92 üründen 9'unda en ucuz.</p>
<h2>Fark sandığından büyük</h2>
<p>En ucuz ve en pahalı zincir arasındaki fark, ürünlerin yarısında %35'i geçiyor. 101 üründe fark en az %20, 44 üründe en az %50. Birkaç örnek:</p>
<table><tr><th>Ürün</th><th>En ucuz</th><th>En pahalı</th></tr><tr><td>Pınar Denge Laktozsuz Süt 1 Lt</td><td>BİM, 52,50 TL</td><td>CarrefourSA, 107,95 TL</td></tr><tr><td>Lipton Yellow Label Bardak Poşet Çay 25 Adet</td><td>Şok ve CarrefourSA, 85,00 TL</td><td>Migros, 154,95 TL</td></tr><tr><td>Öncü Domates Salçası 1.65 Kg</td><td>CarrefourSA, 160,00 TL</td><td>Migros, 239,95 TL</td></tr><tr><td>Yayla Basmati Pirinç 1 Kg</td><td>Tarım Kredi, 109,90 TL</td><td>Migros, 199,95 TL</td></tr></table>
<p>Bu 132 üründen birer tane, hep en pahalı zincirden alınsaydı 16.108 TL tutardı. Hep en ucuzdan alınsaydı 11.426 TL. Aradaki fark %29.</p>
<h2>Peki ne yapmalı?</h2>
<p>Her ürün için ayrı markete gitmek gerçekçi değil. İşe yarayan yöntem iki market seçmek: temel gıdayı düzenli olarak ucuz olandan al, pahalı ve uzun ömürlü ürünleri (deterjan, bebek bezi, salça, çay) kampanyaya göre öbüründen. Evine yakın iki zinciri <a href='/karsilastir/'>karşılaştırma sayfasında</a> yan yana görebilirsin. Güncel sıralama ise <a href='/market/'>market sayfasında</a> her gün yenileniyor.</p>
""")

yazi("kampanya-bitince-fiyat", "İndirim bitince ne oluyor? 3.016 fiyatı 10 gün izledik", "10 günde 3.016 market fiyatını izledik. Fiyatların %82'si hiç değişmedi, değişenlerin bir kısmı birkaç gün sonra eski yerine döndü.", """
<p class='lead'>Bir ürünün %50 zamlandığını gördüğünde bunun iki açıklaması olabilir: gerçek bir zam ya da biten bir kampanya. İkisi raf etiketinde aynı görünür. Farkı ancak geçmişe bakınca anlarsın.</p>
<h2>Ne izledik?</h2>
<p>17-26 Aralık 2026 arasında sekiz zincirde 3.016 ürün fiyatını kaydettik. Bunların 2.462'si, yani %82'si bu sürede hiç değişmedi. Market fiyatlarının her gün oynadığı izlenimi, az sayıda ürünün sık değişmesinden geliyor.</p>
<h2>Büyük değişimler nerede?</h2>
<p>Bir seferde en az %10 oynayan 606 değişim saydık: 264 artış, 342 düşüş. Yarısından fazlası iki zincirden geldi: Migros 178, CarrefourSA 171. Bu zincirler kısa süreli kampanyayı daha çok kullanıyor. Hakmar'da aynı dönemde yalnızca 10 büyük değişim vardı, Tarım Kredi'de 25.</p>
<h2>İnip geri çıkan fiyatlar</h2>
<p>36 üründe fiyat en az %10 düştü, sonra bir ila altı gün içinde eski yerine döndü. Dönüş günü ürün "zamlanmış" görünüyor ama aslında bir hafta önceki fiyatında:</p>
<table><tr><th>Ürün</th><th>Önce</th><th>Kampanya</th><th>Sonra</th><th>Süre</th></tr><tr><td>Ariel Toz Deterjan 4 Kg (A101)</td><td>470,00 TL</td><td>299,90 TL</td><td>470,00 TL</td><td>6 gün</td></tr><tr><td>Koska Karışık Çerezli Lokum 500 Gr (CarrefourSA)</td><td>402,95 TL</td><td>250,00 TL</td><td>402,95 TL</td><td>5 gün</td></tr><tr><td>Becel Kase Margarin 250 Gr (A101)</td><td>90,00 TL</td><td>45,00 TL</td><td>90,00 TL</td><td>3 gün</td></tr><tr><td>Fitnut Fıstık Ezmesi 360 Gr (Migros)</td><td>299,95 TL</td><td>179,97 TL</td><td>299,95 TL</td><td>1 gün</td></tr></table>
<h2>Bundan ne çıkar?</h2>
<ul><li>Uzun ömürlü bir ürün %30'dan fazla ucuzladıysa bekleme. Eski fiyatına dönen örneklerde kampanya en çok altı gün sürdü. (On gün izlediğimiz için daha uzun kampanyalar bu sayıma giremedi.)</li><li>Kampanya fiyatını "normal" sanma. Asıl fiyat, ürünün çoğu gün satıldığı fiyattır.</li><li>Bir ürün aniden zamlandıysa önce geçmişine bak. <a href='/fiyatlar/'>Fiyat arama sayfasında</a> bir ürünün önceki günlerdeki fiyatını görebilirsin.</li></ul>
<h2>Sitede nasıl gösteriyoruz?</h2>
<p><a href='/zamlananlar/'>Zamlananlar</a> listesinde, eski fiyatına dönen ürünlerin yanına "kampanya bitti" yazıyoruz. Daha önce görmediğimiz, %40'tan büyük bir değişimi ise ertesi günkü ölçüm de doğrulayana kadar listeye almıyoruz.</p>
<p>Bu yazının sınırı da belli: on gün kısa bir süre. Bir kampanyanın haftalar sonra dönüp dönmediğini söylemek için daha uzun bir arşiv gerekiyor, o arşivi biriktiriyoruz.</p>
""")

yazi("buyuk-paket-ucuz-mu", "Büyük paket gerçekten daha mı ucuz?", "Aynı markanın küçük ve büyük boyunu 44 üründe karşılaştırdık. Çoğunda büyük paket ucuz, ama dördünde küçük paket kazandı.", """
<p class='lead'>Çoğunlukla evet. Aynı markette, aynı markanın iki boyunu karşılaştırdığımız 44 ürünün 40'ında büyük boyun kilo ya da litre fiyatı daha düşüktü. Tipik kazanç %10 civarında. Dördünde ise tersi oldu.</p>
<h2>Küçük paketin kazandığı ürünler</h2>
<table><tr><th>Ürün</th><th>Küçük boy</th><th>Büyük boy</th></tr><tr><td>Carrefour Buğday Unu</td><td>5 kg: 22,00 TL/kg</td><td>10 kg: 30,00 TL/kg</td></tr><tr><td>Reis Osmancık Pirinç (CarrefourSA)</td><td>1 kg: 99,95 TL/kg</td><td>2 kg: 124,98 TL/kg</td></tr><tr><td>Tarım Kredi Tel Şehriye</td><td>500 g: 45,00 TL/kg</td><td>5 kg: 49,98 TL/kg</td></tr><tr><td>Bağdat Nane (CarrefourSA)</td><td>30 g: 1.298,67 TL/kg</td><td>70 g: 1.342,14 TL/kg</td></tr></table>
<p>Pirinçte nedeni biliyoruz: 1 kilogramlık paket kampanyadaydı, 2 kilogramlık değildi. Kampanya genelde tek bir boya yapılıyor. Büyük boyun avantajı o hafta için ortadan kalkıyor.</p>
<h2>Büyük boyun açık ara kazandığı ürünler</h2>
<p>En büyük fark içeceklerde. A101'de 330 ml kutu Pepsi'nin litresi 157,58 TL'ye geliyor, 1,5 litrelik şişenin litresi 50,67 TL. Migros'ta Eker sütlacın 150 gramlık kabı kilo başına 410 TL, 500 gramlığı 210 TL. Burada büyük boy ürünün değil, ambalajın fiyatını düşürüyor.</p>
<h2>Etiketi nasıl okumalı?</h2>
<ol><li>Raf etiketinde büyük yazan satış fiyatına değil, altındaki birim fiyata bak. TL/kg, TL/litre ya da TL/adet olarak yazar.</li><li>İki ürünün birimi aynı mı kontrol et. Biri TL/kg, diğeri TL/100 g yazıyorsa ikinciyi 10 ile çarp.</li><li>Tuvalet kâğıdı ve bebek bezinde paket fiyatı değil, adet fiyatı anlamlıdır.</li><li>Bitiremeyeceğin büyük boyu alma. Yarısını attığın 1 kilogramlık yoğurt, 500 gramlıktan pahalıdır.</li></ol>
<h2>Gramaj küçülmesine dikkat</h2>
<p>Fiyatı aynı kalıp gramajı azalan ürün de zamlanmış demektir. 100 TL'ye satılan 1 kg ürün 900 grama inerse kilo fiyatı 111 TL olur, yani %11 artar. Birim fiyat bunu hemen gösterir. Biz de endeksi paket fiyatıyla değil birim fiyatla hesaplıyoruz, ayrıntısı <a href='/metodoloji/'>metodoloji sayfasında</a>.</p>
<p>Karşılaştırma 26 Aralık 2026 fiyatlarıyla yapıldı. Çoklu paketleri ve "çeşitleri" diye geçen karışık ürünleri dışarıda bıraktık.</p>
""")

yazi("hissedilen-enflasyon", "Hissedilen enflasyon neden açıklanandan farklı?", "Açıklanan enflasyon ortalama bir hanenin oranıdır. Senin sepetin farklıysa oranın da farklıdır. Kendi enflasyonunu üç adımda hesapla.", """
<p class='lead'>TÜİK Kasım 2026'da yıllık tüketici enflasyonunu %30,08, yıllık gıda enflasyonunu %31,50 açıkladı. Markete giden çoğu kişi ise artışın daha yüksek olduğunu düşünüyor. Bunun bir kısmı ölçümle, bir kısmı algıyla ilgili.</p>
<h2>Ortalama hane diye bir hane yok</h2>
<p>Resmi sepette gıdanın payı %24,44, ulaştırmanın %16,62, konutun %11,40. Gelirinin yarısını kiraya veren biri için konutun payı bu değil. Arabası olmayan biri akaryakıt zammını doğrudan yaşamıyor. Harcaman ortalamadan ne kadar uzaksa, senin enflasyonun da açıklanandan o kadar uzaktır.</p>
<p>Basit bir örnek: gıda %40, geri kalan her şey %25 artsın. Bütçesinin %24'ünü gıdaya ayıranın enflasyonu %28,6 olur. %45'ini ayıranınki %31,8. Aynı fiyatlar, iki ayrı enflasyon.</p>
<h2>Algı neden yukarı çekiyor?</h2>
<ul><li><b>Sık aldığımızı hatırlarız.</b> Ekmeğin fiyatını her gün görürüz, buzdolabınınkini on yılda bir.</li><li><b>Artış akılda kalır, düşüş kalmaz.</b> 17-26 Aralık arasında izlediğimiz marketlerde en az %10 oynayan fiyatların 342'si indi, 264'ü çıktı. Çoğu kişi o on günü "her şey zamlandı" diye hatırlar.</li><li><b>Geçmişle kıyas uzundur.</b> Yıllık oran 12 ayı ölçer. Biz çoğu zaman fiyatı iki üç yıl öncesiyle karşılaştırırız.</li></ul>
<h2>Kendi enflasyonunu hesapla</h2>
<ol><li>Geçen ayki harcamanı gruplara böl: gıda, kira ve faturalar, ulaşım, diğer. Her birinin yüzdesini bul.</li><li>Her grup için resmi yıllık artışı al. TÜİK bunları her ay yayımlıyor. Kirada kendi zammını yaz.</li><li>Yüzdeyle artışı çarp, hepsini topla. Örneğin gıda %40 pay ve %31,5 artış: 0,40 × 31,5 = 12,6 puan.</li></ol>
<p>Market fişlerinle daha ayrıntılı bakmak istersen <a href='/fis/'>fiş analizi</a> aldığın ürünleri tek tek karşılaştırıyor.</p>
<h2>Enflasyonmetre bu tabloda nerede?</h2>
<p>Bizim endeksimiz resmi oranın yerine geçmez. TÜİK çok daha geniş bir sepeti, bütün illerde ölçer ve ayda bir açıklar. Biz daha dar bir sepeti, ağırlıkla İstanbul'daki zincir marketlerden, her gün ölçüyoruz. Biri fotoğraf, öteki günlük nabız. Farklı harcama biçimlerine göre günlük endeksleri <a href='/sosyal/'>sosyal gruplar</a> sayfasında bulabilirsin.</p>
<p>Kaynak: TÜİK Tüketici Fiyat Endeksi, Kasım 2026.</p>
""")

yazi("emekli-zammi-mutfak", "Emekli zammı mutfağa yetiyor mu? Ocak 2027 hesabı", "Beş aylık enflasyon %9,49. Aynı dönemde gıda ne kadar arttı, emekli sepetinde hangi harcamalar ağır basıyor? Zammı mutfakla karşılaştırdık.", """
<p class='lead'>SSK ve Bağ-Kur emeklisinin Ocak 2027 zammı, 2026'nın ikinci yarısındaki enflasyona bağlı. İlk beş ayın birikimli oranı %9,49. Kesin oran, TÜİK aralık verisini ocak başında açıklayınca belli olacak.</p>
<h2>Zam oranı nasıl oluşuyor?</h2>
<table><tr><th>Ay (2026)</th><th>Tüketici enflasyonu</th><th>Gıda enflasyonu</th></tr><tr><td>Temmuz</td><td>%1,78</td><td>%1,61</td></tr><tr><td>Ağustos</td><td>%1,84</td><td>%0,22</td></tr><tr><td>Eylül</td><td>%1,84</td><td>-%0,20</td></tr><tr><td>Ekim</td><td>%2,58</td><td>%3,50</td></tr><tr><td>Kasım</td><td>%1,11</td><td>%2,24</td></tr></table>
<p>Oranlar toplanmaz, üst üste çarpılır. Bu yüzden beş ayın toplamı değil, birikimlisi %9,49 çıkıyor. Aynı hesap gıda için %7,54 veriyor. Yani yaz aylarında gıda genel enflasyonun gerisinde kaldı, ekim ve kasımda öne geçti.</p>
<h2>O zaman zam mutfağa yetiyor mu?</h2>
<p>Yalnızca bu beş aya bakarsan evet, birikimli oran gıda artışının üzerinde. Ama üç noktayı atlamamak gerek:</p>
<ul><li><b>Zam geriden geliyor.</b> Temmuzdaki fiyat artışı maaşa ocakta yansıyor. Aradaki aylarda farkı emekli cebinden karşılıyor.</li><li><b>Son iki ay hızlı.</b> Ekim ve kasımda gıda toplam %5,8 arttı. Zam geldiği gün mutfak hâlâ hızlanıyorsa fark çabuk erir.</li><li><b>Mutfak tek gider değil.</b> Kira, fatura ve ilaç da aynı maaştan çıkıyor.</li></ul>
<h2>Emeklinin sepeti neden farklı?</h2>
<p>Emekli endeksimizde gıdaya %30, konuta %18, sağlığa %7 ağırlık veriyoruz. Resmi sepette bu paylar %24,44, %11,40 ve %2,79. Emekli ağırlıkları resmi bir veri değil, bizim varsayımımız. Kendi harcaman farklıysa sonucun da farklı olur.</p>
<p>16-26 Aralık 2026 arasında emekli endeksi 100'den 99,28'e indi. Düşüşün kaynağı marketlerdeki kampanyalar. On günlük bir düşüşten "fiyatlar geriliyor" sonucu çıkmaz. Güncel değeri <a href='/sosyal/emekli/'>emekli enflasyonu sayfasında</a> her gün görebilirsin.</p>
<h2>Mutfakta en çok ne kazandırır?</h2>
<p>Zam oranını değiştiremezsin ama alışveriş yerini değiştirebilirsin. En az üç zincirde satılan 132 aynı ürünü karşılaştırdığımızda, hep en ucuzdan alanla hep en pahalıdan alan arasındaki fark %29 çıktı. Bu, beş aylık enflasyonun yaklaşık üç katı. Ayrıntısı <a href='/yazilar/en-ucuz-market-hangisi/'>market karşılaştırması yazımızda</a>.</p>
<p>Kaynak: TÜİK Tüketici Fiyat Endeksi. Gıda sütunu "gıda ve alkolsüz içecekler" grubudur. Bu yazı bilgi amaçlıdır; kesin zam oranı için resmi açıklamayı bekle.</p>
""")

yazi("akaryakit-il-farki", "Benzin neden her ilde farklı fiyata satılıyor?", "26 Aralık 2026'da benzinin litresi İstanbul Anadolu'da 77,20 TL, Bitlis, Elazığ ve Hakkari'de 80,10 TL. Fark nereden geliyor, depoda ne kadar tutuyor?", """
<p class='lead'>26 Aralık 2026'da benzinin litresi İstanbul Anadolu yakasında 77,20 TL, Bitlis, Elazığ ve Hakkari'de 80,10 TL. Litrede 2,90 TL fark, 50 litrelik bir depoda 145 TL ediyor.</p>
<h2>Harita ne gösteriyor?</h2>
<table><tr><th>Bölge</th><th>Benzin</th><th>Motorin</th></tr><tr><td>İstanbul Anadolu</td><td>77,20 TL</td><td>89,10 TL</td></tr><tr><td>Kocaeli</td><td>77,80 TL</td><td>89,50 TL</td></tr><tr><td>Ankara</td><td>78,40 TL</td><td>90,30 TL</td></tr><tr><td>İzmir</td><td>78,70 TL</td><td>90,60 TL</td></tr><tr><td>Trabzon</td><td>79,10 TL</td><td>91,00 TL</td></tr><tr><td>Antalya</td><td>79,60 TL</td><td>91,60 TL</td></tr><tr><td>Van</td><td>80,00 TL</td><td>91,90 TL</td></tr><tr><td>Hakkari</td><td>80,10 TL</td><td>92,00 TL</td></tr></table>
<p>İllerin ortalaması 79,14 TL. En ucuz fiyatlar Marmara'da, en pahalılar Doğu ve Güneydoğu'da toplanıyor.</p>
<h2>Fark nereden geliyor?</h2>
<p>Pompa fiyatının büyük kısmı ürün bedeli ve vergidir, bunlar ülke genelinde aynı kalır. İlden ile değişen kısım taşıma ve dağıtım maliyetidir. Yakıt rafineriden ya da dolum tesisinden istasyona tankerle gider, mesafe uzadıkça litre başına maliyet artar. İstanbul ve Kocaeli'nin en ucuz bölgeler olması da bununla uyumlu: Türkiye'nin en büyük rafinerilerinden biri Kocaeli'de.</p>
<p>İkinci etken rekabet. Büyük şehirlerde istasyon çok, satış hacmi yüksek. Az istasyonlu yerlerde indirim baskısı daha zayıf.</p>
<h2>Yola çıkarken işe yarar mı?</h2>
<p>100 kilometrede 7 litre yakan bir otomobille 1.000 kilometre için 70 litre benzin gerekir. Tamamını en ucuz bölgeden almak 5.404 TL, en pahalıdan almak 5.607 TL tutar. Aradaki 203 TL için yol değiştirmek anlamsız, ama uzun yolda depoyu ucuz ilde doldurmak bedava bir kazanç.</p>
<h2>Asıl farkı ne yaratır?</h2>
<ul><li>Lastik basıncını ayda bir kontrol etmek.</li><li>Otoyolda hızı düşürmek. Hava direnci hızın karesiyle artar.</li><li>Aynı şehirde markalar arasındaki farka bakmak.</li></ul>
<p>Buradaki fiyatlar Petrol Ofisi'nin illere göre yayımladığı listeden. İlçeye ve markaya göre küçük farklar olabilir. İlinin güncel fiyatı <a href='/akaryakit/'>akaryakıt sayfasında</a>.</p>
""")

yazi("fiyat-endeksi-nasil-okunur", "Fiyat endeksi nasıl okunur? 99,56 ne demek?", "Endeks 100'ün altındaysa fiyatlar düşmüş mü demek? Baz günü, günlük değişim ve ağırlık kavramlarını sitedeki gerçek rakamlarla anlattık.", """
<p class='lead'>26 Aralık 2026'da genel endeksimiz 99,56. Bu "enflasyon %99" demek değil. Endeks, başlangıç gününe göre nerede olduğumuzu gösterir: 16 Aralık'ta 100 TL tutan sepet, on gün sonra 99,56 TL tutuyor.</p>
<h2>100 nereden çıktı?</h2>
<p>Endekste bir gün başlangıç seçilir ve o günün değeri 100 kabul edilir. Buna baz denir. Bizim bazımız 16 Aralık 2026. Baz seçimi yüzde değişimi etkilemez, sadece ölçeği belirler. TÜİK'in endeksinde 2025 yılının ortalaması 100'dür, bu yüzden iki endeksin rakamları yan yana konup karşılaştırılamaz. Karşılaştırılabilecek olan, aynı dönemdeki yüzde değişimdir.</p>
<h2>Puan ile yüzde aynı şey değil</h2>
<p>Endeks 120'den 126'ya çıkarsa 6 puan artmıştır ama yüzde olarak artış %5'tir (6 ÷ 120). Endeks 100'e yakınken ikisi neredeyse aynıdır, uzaklaştıkça ayrılır. Haberlerde bu ikisi sık karıştırılır.</p>
<h2>Bütün ürünler eşit sayılmaz</h2>
<p>Sakızın %50 zamlanması ile ekmeğin %50 zamlanması aynı şey değil. Bu yüzden her harcama grubunun bir ağırlığı var. 16-26 Aralık arasında dört grup şöyle hareket etti:</p>
<table><tr><th>Grup</th><th>Resmi ağırlık</th><th>Endeks</th><th>Genele etkisi</th></tr><tr><td>Gıda ve alkolsüz içecekler</td><td>%24,44</td><td>98,55</td><td>-0,35 puan</td></tr><tr><td>Mobilya ve ev eşyası</td><td>%7,92</td><td>98,25</td><td>-0,14 puan</td></tr><tr><td>Kişisel bakım ve çeşitli</td><td>%4,49</td><td>97,86</td><td>-0,10 puan</td></tr><tr><td>Ulaştırma</td><td>%16,62</td><td>101,16</td><td>+0,19 puan</td></tr></table>
<p>Kişisel bakım en çok düşen gruptu ama payı küçük olduğu için etkisi gıdanın üçte birinden az kaldı. Etkiyi bulmak için ağırlıkla değişimi çarpman yeterli: 0,2444 × (98,55 − 100) = −0,35.</p>
<h2>On günlük düşüş neyi göstermez?</h2>
<p>Fiyatların kalıcı olarak gerilediğini göstermez. İzlediğimiz on günde indirim sayısı zam sayısını geçti, bu kampanyaların bir kısmı bitince fiyatlar geri çıkacak. Kısa dönemli endeks bu dalgayı olduğu gibi yansıtır. Yön hakkında konuşmak için en az birkaç aylık seriye bakmak gerekir, bizim serimiz henüz yeni.</p>
<p>Hesabın ayrıntısı <a href='/metodoloji/'>metodoloji</a> sayfasında, grupların günlük değerleri <a href='/gruplar/'>harcama grupları</a> sayfasında.</p>
""")

KOSUL = """<h1>Kullanım koşulları</h1><p class='lead'>Siteyi kullanırken bilmen gerekenler. Son değişiklik: 26 Aralık 2026.</p>
<h2>Bilgi amaçlıdır</h2><p>Enflasyonmetre bağımsız bir fiyat takip sitesidir. Yayımlanan endeksler resmi istatistik değildir; yatırım, hukuk veya sözleşme hesabında kullanılacak resmi oran TÜİK'in açıkladığı orandır.</p>
<h2>Fiyatların doğruluğu</h2><p>Fiyatlar otomatik toplanır ve günde bir kez yenilenir. Şubeye, saate ve stoka göre değişebilir. Alışverişte geçerli olan, marketin kasadaki fiyatıdır. Site ürün satmaz ve sipariş almaz.</p>
<h2>Markalar ve kaynaklar</h2><p>Sitede geçen market, marka ve ürün adları sahiplerine aittir ve yalnızca ürünü tanımlamak için kullanılır. Sitenin bu şirketlerle ortaklığı yoktur. Hak sahibi olduğun bir içeriğin kaldırılmasını <a href='/iletisim/'>iletişim formundan</a> isteyebilirsin.</p>
<h2>Fişler ve yorumlar</h2><p>Yüklediğin fişin sana ait olması ve başkasının kişisel bilgisini içermemesi gerekir. Yayınlanması için gönderilen fişler ve yorumlar onaydan geçer. Hakaret, reklam ve kişisel bilgi içerenler yayınlanmaz.</p>
<h2>Alıntı</h2><p>Sitedeki yazı ve hesaplardan kaynak göstererek ve bağlantı vererek alıntı yapabilirsin.</p>
<h2>Kişisel veriler</h2><p>Hangi verilerin işlendiği <a href='/gizlilik/'>gizlilik sayfasında</a> anlatılır.</p>"""

def uret(page, tr_date, SITE):
    urls = []
    for i, (s, b, o, g) in enumerate(Y):
        dig = [Y[(i + k) % len(Y)] for k in (1, 2, 3)]
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": b, "description": o, "datePublished": T, "dateModified": T, "inLanguage": "tr",
              "image": SITE + "/assets/og.png", "mainEntityOfPage": f"{SITE}/yazilar/{s}/", "author": {"@type": "Organization", "name": "Enflasyonmetre", "url": SITE + "/hakkinda/"},
              "publisher": {"@type": "Organization", "name": "Enflasyonmetre", "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon-512.png"}}}
        urls.append(page(f"/yazilar/{s}/", b + " | Enflasyonmetre", o, f"<h1>{E(b)}</h1>{g.strip()}<p><small>Yayın tarihi: {tr_date(T)}. Yazıdaki fiyatlar bu tarihe aittir.</small></p><h2>Diğer yazılar</h2><ul>" + "".join(f"<li><a href='/yazilar/{x[0]}/'>{E(x[1])}</a></li>" for x in dig) + "</ul>", [("Yazılar", "/yazilar/")], [ld], tarih=T))
    urls.append(page("/yazilar/", "Fiyat ve enflasyon yazıları | Enflasyonmetre", "Kendi topladığımız market fiyatlarıyla hazırlanan yazılar: en ucuz market, kampanyalar, büyük paket, hissedilen enflasyon ve emekli zammı.",
        "<h1>Fiyat ve enflasyon yazıları</h1><p class='lead'>Her gün topladığımız fiyatlardan çıkan sonuçlar ve alışverişte işe yarayacak hesaplar.</p>" + "".join(f"<h2><a href='/yazilar/{s}/'>{E(b)}</a></h2><p>{E(o)}</p>" for s, b, o, _ in Y), tarih=T))
    urls.append(page("/kullanim-kosullari/", "Kullanım koşulları | Enflasyonmetre", "Enflasyonmetre kullanım koşulları: fiyatların kapsamı, sorumluluk, markalar, fiş ve yorum yayını, alıntı kuralları.", KOSUL, tarih=T))
    return urls
