"""Ürün çizimleri: hepsi bu site için çizildi. Tek dosyada durur (assets/ikon.svg), fotoğraf saklanmaz.
Her ürün kaleminden bir çizime bağlanır; yeni kalem gelirse en yakın genel çizimi alır."""
import re
R, K, T, Y, G, I, W, B, P, O = "#e30a17", "#143fa6", "#1cc5c0", "#ffd21f", "#12a35f", "#14161f", "#fff", "#8a4b1f", "#ff9fc6", "#f29100"
def y(d, f, s=""): return f'<path d="{d}" fill="{f}"{s}/>'
def c(x, yy, r, f): return f'<circle cx="{x}" cy="{yy}" r="{r}" fill="{f}"/>'
def cz(d, r, w): return f'<path d="{d}" fill="none" stroke="{r}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
CIZ = {
"sut": ("#8fe3f5", y("M20 24h24v32H20z", W) + y("M20 24l5-13h14l5 13z", K) + y("M20 36h24v10H20z", K)),
"yogurt": ("#c9b6ff", y("M15 24h34l-5 30H20z", W) + y("M12 17h40v8H12z", K) + y("M18 34h28l-2 10H20z", T)),
"peynir": ("#ffb3ab", y("M8 40L44 16q12 8 12 24z", Y) + y("M8 40h48v12H8z", O) + c(38, 32, 4, O) + c(24, 46, 3, Y) + c(44, 46, 3, Y)),
"yag": ("#b9f0d3", y("M27 8h10v8H27z", G) + y("M27 16h10l7 11v29H20V27z", Y) + y("M20 34h24v13H20z", W) + y("M32 36q5 6 0 9-5-3 0-9z", O)),
"margarin": ("#ffc27a", y("M10 28h44l-4 22H14z", Y) + y("M8 20h48v9H8z", R) + y("M20 35h24v8H20z", W)),
"yumurta": ("#8fe3f5", y("M23 14q9 0 9 15t-9 13-9-13 9-15z", W) + y("M41 14q9 0 9 15t-9 13-9-13 9-15z", "#ffe3c2") + y("M7 38h50l-4 14H11z", K)),
"et": ("#b9f0d3", y("M12 34q0-18 20-19t21 14-10 21-31-2z", R) + y("M20 34q1-9 13-10t12 6-8 11-17-1z", "#ff8a80") + c(27, 32, 5, W)),
"tavuk": ("#ffc27a", y("M14 27q4-15 20-13t16 15-14 17-15-2z", O) + cz("M37 41L48 52", W, 7) + c(47, 55, 4, W) + c(52, 50, 4, W)),
"balik": ("#c9b6ff", y("M8 32q17-20 36-4l12-9v26l-12-9Q25 52 8 32z", K) + c(20, 29, 3, W) + cz("M29 25q5 7 0 14", T, 3)),
"ekmek": ("#ffd9a8", y("M8 36q0-17 24-17t24 17v10q0 4-4 4H12q-4 0-4-4z", "#c9791f") + cz("M20 27l6 9M31 25l6 9M42 27l5 8", "#ffe3c2", 4)),
"tahil": ("#ffd9a8", y("M17 14h30l3 42H14z", W) + y("M17 14h30l1 9H16z", R) + cz("M32 50V32M32 38l-7-6M32 38l7-6M32 46l-7-6M32 46l7-6", O, 3.5)),
"makarna": ("#ffb3ab", y("M20 8h24v48H20z", K) + y("M25 19h14v28H25z", Y) + cz("M29 21v24M35 21v24", O, 2)),
"sos": ("#a9e36f", y("M22 22h20v6l4 5v23H18V33l4-5z", R) + y("M20 12h24v11H20z", I) + y("M18 37h28v11H18z", W) + c(32, 42.5, 4, R)),
"baharat": ("#ffd9a8", y("M20 24h24l2 32H18z", W) + y("M20 24q0-14 12-14t12 14z", I) + c(27, 18, 1.7, W) + c(32, 15, 1.7, W) + c(37, 18, 1.7, W) + y("M19 36h26l1 12H18z", O)),
"sebze": ("#ffb3ab", y("M25 20q18-3 20 7L25 58q-12-10-7-32z", O, ' transform="rotate(18 32 36)"') + cz("M37 20l-3-10M39 20l8-9M35 20l-10-6", G, 5)),
"domates": ("#b9f0d3", c(32, 36, 19, R) + y("M32 25l-13-5 10-3 3-8 3 8 10 3z", G)),
"yesillik": ("#ffd9a8", c(22, 26, 11, G) + c(42, 26, 11, G) + c(32, 19, 12, "#36c47f") + y("M26 32h12l3 24H23z", "#a9e36f") + y("M23 42h18v5H23z", R)),
"meyve": ("#c9b6ff", y("M32 22c-8-6-19 0-18 13s10 21 18 17c8 4 17-4 18-17s-10-19-18-13z", R) + cz("M32 22q0-7 4-11", B, 3.5) + y("M36 15q6-7 13-4-4 8-13 4z", G)),
"patlican": ("#ffd9a8", y("M40 18q14 10 6 25T20 57 12 38q3-9 12-12t16-8z", "#5b2a86") + y("M34 16q8-6 15 0t2 12q-6-1-9-4t-8-8z", G) + cz("M45 14l5-7", G, 5)),
"salatalik": ("#ffb3ab", y("M47 9q9 2 8 11-3 22-25 35-12 6-18 0t0-18Q25 13 47 9z", G) + cz("M44 18Q26 24 19 44M49 24Q40 40 25 49", "#a9e36f", 3)),
"muz": ("#8fe3f5", y("M44 9q6 1 5 6-1 33-33 38-5 0-5-5 24-6 29-34 0-5 4-5z", Y) + y("M44 9q6 1 5 6l-6-1q0-4 1-5z", B) + y("M16 53q-5 0-5-5l5-1z", B)),
"patates": ("#b9f0d3", y("M13 36q-2-15 13-19t23 6 2 23-23 8-15-18z", "#c9905a") + c(26, 30, 2, B) + c(38, 27, 2, B) + c(33, 41, 2, B) + c(43, 38, 2, B)),
"sogan": ("#c9b6ff", y("M32 10q3 9 11 14 11 7 8 19-4 11-19 11T13 43q-3-12 8-19 8-5 11-14z", "#d98a35") + cz("M32 20q-10 14-4 32M32 20q10 14 4 32", "#ffe3c2", 2.5)),
"narenciye": ("#8fe3f5", c(32, 34, 20, O) + c(32, 34, 15.5, "#ffe08a") + cz("M32 20v28M20 27l24 14M44 27L20 41", O, 2.6)),
"cikolata": ("#ffb3ab", y("M17 10h30v46H17z", B) + cz("M32 12v20M19 21h26M19 32h26", "#c9791f", 2.5) + y("M14 32h36v26H14z", K) + y("M20 40h24v8H20z", Y)),
"biskuvi": ("#8fe3f5", c(32, 33, 20, "#d99a4e") + c(25, 26, 3, B) + c(38, 25, 3, B) + c(41, 38, 3, B) + c(28, 40, 3, B) + c(33, 33, 2.4, B)),
"cips": ("#a9e36f", y("M16 10h32l-3 23 3 23H16l3-23z", Y) + y("M16 10h32l-1 7H17zM17 49h30l1 7H16z", R) + y("M23 33q9-10 18 0-9 9-18 0z", O)),
"kuruyemis": ("#b9f0d3", y("M32 12q17 6 17 23T32 56 15 35t17-23z", B) + y("M15 31q17-13 34 0 0-13-17-20-17 7-17 20z", "#c9791f") + cz("M32 40v9", "#c9791f", 3)),
"bal": ("#ffb3ab", y("M17 21h30q5 3 5 9v18q0 8-8 8H20q-8 0-8-8V30q0-6 5-9z", Y) + y("M16 11h32v10H16z", R) + y("M20 32h24v14H20z", W) + y("M32 34l5 3v5l-5 3-5-3v-5z", O)),
"cay": ("#ffc27a", y("M21 14h22q-6 11-1 21t-3 17H25q-8-7-3-17t-1-21z", W, ' fill-opacity=".65"') + y("M23 22h18q-3 7 0 13t-3 14H26q-6-7-3-14t0-13z", "#b3261e") + y("M14 53h36v4H14z", K)),
"kahve": ("#b9f0d3", y("M12 24h32v18q0 10-10 10H22q-10 0-10-10z", W) + cz("M44 28q10-1 9 8t-10 8", W, 5) + y("M16 28h24v4H16z", B) + cz("M22 19q-3-4 0-9M33 19q-3-4 0-9", B, 3)),
"icecek": ("#ffd98a", y("M27 6h10v7H27z", R) + y("M27 13h10q0 8 5 13v31H22V26q5-5 5-13z", "#5a2a12") + y("M22 31h20v14H22z", R) + y("M22 36q10 6 20 0v4q-10 6-20 0z", W)),
"su": ("#c9b6ff", y("M27 6h10v7H27z", K) + y("M27 13h10q0 7 5 11v33H22V24q5-4 5-11z", "#d8f6ff") + y("M22 31h20v13H22z", K) + y("M32 32q5 6 0 10-5-4 0-10z", W)),
"dondurma": ("#8fe3f5", y("M21 32h22L32 59z", O) + c(24, 26, 9, P) + c(40, 26, 9, W) + c(32, 17, 10, B)),
"tatli": ("#a9e36f", y("M10 30h44v20H10z", W) + y("M10 30q22-22 44 0v7H10z", P) + y("M10 42h44v4H10z", R) + c(32, 15, 5, R)),
"donuk": ("#ffb3ab", y("M12 14h40v38H12z", "#d8f6ff") + y("M12 14h40v9H12z", K) + cz("M32 28v20M23 33l18 10M41 33L23 43", K, 3.2)),
"pizza": ("#8fe3f5", y("M9 18q23-12 46 0L32 57z", "#c9791f") + y("M14 22q18-8 36 0L32 52z", Y) + c(26, 27, 4, R) + c(38, 28, 4, R) + c(32, 38, 4, R)),
"konserve": ("#ffc27a", y("M16 14h32v40H16z", "#cfd6e4") + y("M16 22h32v24H16z", G) + y("M22 28h20v12H22z", W) + y("M14 11h36v6H14zM14 51h36v6H14z", "#9aa3b5")),
"bebek": ("#ffd9a8", y("M22 28h20v24q0 5-5 5H27q-5 0-5-5z", W) + y("M20 20h24v8H20z", T) + y("M26 20q0-6 4-7 0-6 2-6t2 6q4 1 4 7z", O) + cz("M34 35h8M34 42h8M34 49h8", T, 2.6)),
"bez": ("#8fe3f5", y("M9 18h46v13q-12 2-13 17H22Q21 33 9 31z", W) + y("M9 18h10v8H9zM45 18h10v8H45z", P) + c(32, 28, 4, Y)),
"deterjan": ("#ffd98a", y("M17 24h26l4 6v27H13V30z", K) + y("M22 12h16v12H22z", R) + cz("M46 32q8 2 8 9t-7 8", K, 5) + y("M19 36h22v13H19z", W) + c(27, 42, 4, T) + c(35, 43, 3, T)),
"sprey": ("#b9f0d3", y("M22 28h20l3 29H19z", T) + y("M27 18h10v10H27z", W) + y("M20 9h22v9H28l-8 5z", R) + y("M22 38h20l1 10H21z", W)),
"kagit": ("#c9b6ff", y("M12 18h28v36H12z", W) + '<ellipse cx="40" cy="36" rx="12" ry="18" fill="#e6e9f2"/><ellipse cx="40" cy="36" rx="4.5" ry="7" fill="#8a4b1f"/>' + cz("M18 26h10M18 34h10M18 42h10", "#c9cfdd", 2.5)),
"evgerec": ("#a9e36f", y("M10 22h44v12H10z", Y) + y("M10 34h44v14H10z", G) + c(20, 28, 2.5, O) + c(33, 27, 2.5, O) + c(45, 29, 2.5, O)),
"sampuan": ("#ffb3ab", y("M20 26h24q3 2 3 6v25H17V32q0-4 3-6z", "#7b3fe4") + y("M27 14h10v12H27z", W) + y("M20 9h20v6H20z", W) + y("M22 36h20v13H22z", W) + y("M32 37q5 6 0 10-5-4 0-10z", T)),
"sabun": ("#ffd98a", y("M10 32q0-6 6-6h32q6 0 6 6v14q0 6-6 6H16q-6 0-6-6z", P) + y("M20 34h24v8H20z", W) + c(20, 18, 5, W) + c(31, 13, 7, W) + c(42, 19, 4, W)),
"dis": ("#8fe3f5", y("M10 38h44v8H10z", R) + y("M36 25h18v13H36z", W) + cz("M41 26v11M46 26v11M51 26v11", T, 2.6)),
"krem": ("#ffc27a", y("M14 30h36v22q0 4-4 4H18q-4 0-4-4z", W) + y("M11 19h42v12H11z", P) + y("M20 38h24v9H20z", T)),
"makyaj": ("#c9b6ff", y("M23 32h18v24H23z", I) + y("M25 25h14v8H25z", Y) + y("M26 25V14l12-6v17z", R)),
"tiras": ("#a9e36f", y("M12 12h40v11H12z", K) + y("M16 23h32v4H16z", "#cfd6e4") + cz("M32 28v26", K, 7)),
"evcil": ("#ffd9a8", c(32, 42, 11, B) + c(16, 30, 6, B) + c(26, 19, 6, B) + c(38, 19, 6, B) + c(48, 30, 6, B)),
"giyim": ("#8fe3f5", y("M24 8h18v26l-5 6q-10 13-22 13-6-3-3-9l12-12z", R) + y("M24 8h18v7H24z", W) + y("M12 44q5 8 15 6-6 4-12 3-5-3-3-9z", W)),
"kirtasiye": ("#ffb3ab", y("M16 10h32v46H16z", W) + y("M16 10h8v46h-8z", K) + cz("M29 21h13M29 30h13M29 39h8", T, 3)),
"elektrik": ("#c9b6ff", y("M32 8q17 0 17 17 0 8-7 15v5H22v-5q-7-7-7-15Q15 8 32 8z", Y) + y("M23 47h18v9H23z", "#9aa3b5") + cz("M27 26l5 5 5-5M32 31v12", O, 3)),
"saglik": ("#ffd98a", y("M10 18h44v36H10z", W) + cz("M24 18v-7h16v7", I, 4) + y("M28 26h8v7h7v8h-7v7h-8v-7h-7v-8h7z", R)),
"beyaz": ("#8fe3f5", y("M18 8h28v48H18z", W) + y("M18 24h28v3H18z", "#c9cfdd") + cz("M24 14v5M24 32v9", K, 3)),
"koltuk": ("#ffd98a", y("M16 16h32q4 0 4 4v16H12V20q0-4 4-4z", G) + y("M8 30q0-4 4-4t4 4v6h32v-6q0-4 4-4t4 4v18H8z", T) + y("M12 48h5v7h-5zM47 48h5v7h-5z", B)),
"sepet": ("#8fe3f5", y("M8 26h48l-6 28H14z", R) + cz("M18 26l9-15M46 26l-9-15", I, 4) + cz("M23 33v14M32 33v14M41 33v14", W, 3)),
}
# (çizim, kalem adında aranan parça): ilk uyan kazanır
KURAL = [(a, re.compile(b)) for a, b in (
 ("bez", r"bezi büyük|bebek bezi|hijyen bez|ped[i]?$|kadın pedi"), ("kagit", r"kağıt|kağıdı|havlu|peçete|mendil|pamuk|kulak çubuğu"), ("bebek", r"bebek|devam sütü"),
 ("evcil", r"kedi|köpek|kuş yemi|evcil|pet -"), ("dis", r"diş"), ("tiras", r"tıraş|berber"), ("makyaj", r"ruj|oje|makyaj|kozmetik|parfüm"), ("krem", r"el kremi|güneş kremi|maske"),
 ("sampuan", r"saç|şampuan|duş|jöle|kişisel|tarak|tırnak"), ("sabun", r"sabun"), ("saglik", r"yara|vitamin|kolonya|ilaç$"),
 ("sprey", r"cam temiz|kireç|yüzey|böcek|koku|lavabo"), ("deterjan", r"deterjan|yumuşatıcı|çamaşır suyu|^temizlik$"), ("evgerec", r"sünger|temizlik|bezi$|eldiven|poşet|folyo|streç|kürdan|bardak|tabak|kabı|tava|çakmak|kibrit|kömür|mum"),
 ("elektrik", r"ampul|pil$|elektrik|kulaklık|kart"), ("kirtasiye", r"defter|kalem|silgi|a4|yapıştır"), ("giyim", r"çorap|çamaşır|tişört|tekstil"),
 ("peynir", r"peynir"), ("yogurt", r"yoğurt|kaymak|krema"), ("cay", r"sallama çay|bitki çayı|yeşil çay|çay"), ("kahve", r"kahve(?!alt)|kakao"),
 ("dondurma", r"dondurma"), ("donuk", r"dondurulmuş"), ("pizza", r"pizza"), ("sut", r"^süt$|sütlük|ayran|kefir"), ("margarin", r"margarin|tereyağ"), ("yumurta", r"yumurta"),
 ("bal", r"^bal$|reçel|pekmez|tahin|helva|ezmesi|kahvaltılık$"), ("yag", r"yağ|sirke|limon sosu"), ("balik", r"balık|balığı|hamsi"), ("tavuk", r"tavuk"), ("et", r"^et$|kırmızı et|sucuk|salam|sosis|pastırma|köfte|şarküter|kasap"),
 ("cips", r"cips|atıştırmalık"), ("kuruyemis", r"leblebi|çekirde|fındık|ceviz|badem|fıstığı|kuruyemiş|kuru üzüm|kuru kayısı|hurma|incir|pestil"),
 ("cikolata", r"çikolata|gofret|lokum|şekerleme"), ("biskuvi", r"bisküvi|kraker|galeta"), ("tatli", r"tatlı$|baklava"), ("ekmek", r"ekmek|ekmeği|simit|bazlama|lavaş|unlu|hamur|yufka|milföy"),
 ("makarna", r"makarna|şehriye|erişte|mantı|kuskus"), ("sos", r"salça|ketçap|mayonez|hardal|^sos$"), ("konserve", r"konserve|turşu|közlen|çorba|bulyon|zeytin"),
 ("baharat", r"tuz$|biber$|kimyon|nane|kekik|sumak|tarçın|baharat|vanilin|kabartma|maya$"), ("tahil", r"un$|pirinç|bakliyat|gevrek|yulaf|nişasta|irmik|barbunya|şeker|tatlandırıcı"),
 ("su", r"su$|suyu$"), ("icecek", r"içecek|içeceği|gazoz|kola|şalgam|limonata|bira|şarap|rakı|viski|suyu"),
 ("narenciye", r"limon|portakal|mandalina|greyfurt"), ("yesillik", r"marul|taze soğan|ıspanak|maydanoz|dereotu|roka|pırasa|brokoli|karnabahar|lahana|kereviz"), ("domates", r"domates"), ("sogan", r"soğan"),
 ("patlican", r"patlıcan"), ("salatalik", r"salatalık|kabak"), ("patates", r"patates"), ("sebze", r"havuç"), ("muz", r"\bmuz\b"), ("meyve", r"\belma\b"))]
OZEL = {"Pul biber": "baharat", "Karabiber": "baharat", "Biber": "sepet", "Biber salçası": "sos", "Tuvalet kağıdı": "kagit", "Çay ve kahve": "cay", "Yeşil zeytin": "konserve", "Soğuk çay": "icecek", "Meyve suyu": "icecek"}
# Geniş kalemlerde ("Taze meyve", "Manav") çizim ürünün kendi adından seçilir; emin değilsek nötr sepet çizimi kalır
AD_KURAL = [(a, re.compile(b)) for a, b in (("sepet", r"popkek|\bbar\b|kefir|quark|dilim patates|cips"), ("muz", r"\bmuz\b"), ("domates", r"domates"), ("patates", r"patates"), ("sogan", r"soğan"), ("narenciye", r"portakal|mandalina|limon|greyfurt"),
 ("yesillik", r"marul|maydanoz|dereotu|roka|ıspanak|brokoli|lahana|karnabahar"), ("patlican", r"patlıcan"), ("salatalik", r"salatalık|kabak"), ("sebze", r"havuç"), ("meyve", r"\belma\b"))]
KURU_KURAL = [(a, re.compile(b)) for a, b in (("kahve", r"kahve"), ("cay", r"\bçay"), ("makarna", r"makarna|şehriye|noodle|erişte"), ("tahil", r"\bun\b|\bunu\b|pirinç|bulgur|mercimek|nohut|fasulye|şeker\b|şekeri"), ("cikolata", r"çikolata|gofret"), ("biskuvi", r"bisküvi|kraker"), ("cips", r"cips"),
 ("sos", r"salça|ketçap|mayonez"), ("ekmek", r"ekmek|ekmeği"), ("konserve", r"konserve|turşu|zeytin"), ("yumurta", r"yumurta"), ("tavuk", r"tavuk|piliç"), ("peynir", r"peynir"), ("et", r"sucuk|salam|sosis|pastırma|dana|kuzu"))]
GENIS = {"Taze meyve": AD_KURAL, "Taze sebze": AD_KURAL, "Manav": AD_KURAL, **{k: KURU_KURAL for k in ("Atıştırmalık", "Çay - Şeker - Bakliyat - Un - Makarna", "Konserve - Soslar - Unlu Mamüller", "Kasap - Şarküter - Açık Bakliyat", "Tekstil - Kitap - Pet - Oyuncak", "Hazır gıda")}}
def sec(kalem, ad=""):
    if ad and kalem in GENIS:
        a = ad.replace("I", "ı").replace("İ", "i").lower()
        return next((c_ for c_, b in GENIS[kalem] if b.search(a)), "sepet")
    if kalem in OZEL: return OZEL[kalem]
    k = kalem.replace("I", "ı").replace("İ", "i").lower()
    return next((a for a, b in KURAL if b.search(k)), "sepet")
def dosya():
    return '<svg xmlns="http://www.w3.org/2000/svg">' + "".join(f'<symbol id="{k}" viewBox="0 0 64 64"><path d="M0 0h64v64H0z" fill="{z}"/>{s}</symbol>' for k, (z, s) in CIZ.items()) + "</svg>"
