"""US shelf prices by product and store from Open Prices (Open Food Facts contributors, ODbL). Runs daily in GitHub Actions."""
import json, time, urllib.request, datetime, re, sys, os, math
from collections import defaultdict
OUT = "us/prices.json"
def fetch():
    since = (datetime.date.today() - datetime.timedelta(days=180)).isoformat()
    def get(p):
        for n in range(5):
            try:
                r = urllib.request.Request(f"https://prices.openfoodfacts.org/api/v1/prices?currency=USD&date__gte={since}&order_by=-date&size=100&page={p}", headers={"User-Agent": "enflasyonmetre-prices/1.0 (https://enflasyonmetre.online)"})
                return json.load(urllib.request.urlopen(r, timeout=60))
            except Exception as e: print("retry", p, str(e)[:80]); time.sleep(5 + 5 * n)
        raise SystemExit("Open Prices did not answer")
    rows, p = [], 1
    while True:
        j = get(p); rows += j["items"]
        if p >= j["pages"]: break
        p += 1; time.sleep(.4)
    out = []
    for i in rows:
        l, q = i.get("location") or {}, i.get("product") or {}
        if l.get("osm_address_country_code") != "US" or i.get("duplicate_of"): continue
        disp = [x.strip() for x in (l.get("osm_display_name") or "").split(",")]
        out.append([i["date"], i["type"], i.get("product_name") or "", q.get("product_name") or "", q.get("brands") or "", q.get("product_quantity"), q.get("product_quantity_unit"), i.get("category_tag") or "", (q.get("categories_tags") or [])[-4:], i["price"], i.get("price_per"), i.get("price_is_discounted"), l.get("osm_brand") or l.get("osm_name"), l.get("osm_address_city"), disp[-4:], i.get("product_code") or ""])
    return out
R = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
STATES = set("Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington Wisconsin Wyoming".split()) | {"New York", "New Jersey", "New Mexico", "New Hampshire", "North Carolina", "North Dakota", "South Carolina", "South Dakota", "West Virginia", "Rhode Island", "District of Columbia"}
SIZE = re.compile(r"(\d+(?:\.\d+)?)\s*-?\s*(fl\.?\s*oz|oz|ounces?|0z|lbs?|pounds?|gal(?:lon)?|ct|count|dozen|dz|kg|g|ml|l|liters?|qt)\b", re.I)
LB, FO = 453.592, 29.5735
def size(n, q, u):
    """(kind, amount): grams, millilitres or pieces."""
    m = list(SIZE.finditer(n))
    if m:
        v, k = float(m[-1][1]), m[-1][2].lower().replace(".", "").replace(" ", "")
        if v <= 0 or v > 5000: return None
        if k == "floz": return "ml", v * FO
        if k in ("oz", "0z") or k.startswith("ounce"): return "g", v * LB / 16
        if k.startswith("lb") or k.startswith("pound"): return "g", v * LB
        if k.startswith("gal"): return "ml", v * 3785.41
        if k == "qt": return "ml", v * 946.35
        if k in ("ct", "count"): return "pc", v
        if k in ("dozen", "dz"): return "pc", v * 12
        return {"kg": ("g", v * 1000), "g": ("g", v), "ml": ("ml", v)}.get(k, ("ml", v * 1000))
    if re.search(r"\bdozen\b", n, re.I): return "pc", 12
    if re.search(r"\bhalf gallon\b", n, re.I): return "ml", 1892.7
    if re.search(r"\bgallon\b", n, re.I): return "ml", 3785.41
    try: q = float(q)
    except (TypeError, ValueError): return None
    return ("g" if u == "g" else "ml", q) if q > 0 and u in ("g", "ml") else None
# key: (must match, must not match, category tags, unit kind, amount in one unit of the national price, low, high)
STAPLE = {
 "bread": (r"\bbread\b", r"flour|crumb|garlic|banana|pudding|mix|ginger|stick|corn|naan|pita|flat|short|sweet|raisin|cinnamon|dough|pizza|gluten|keto|brioche", ("breads", "sliced-breads", "white-breads", "wheat-breads", "wholemeal-breads"), "g", LB, .7, 12),
 "flour": (r"\bflour\b", r"tortilla|almond|coconut|cassava|oat|rice|tapioca|chickpea|corn|gluten|bread|spelt|rye|buckwheat|mix|cake|besan|gram|potato|banana", (), "g", LB, .3, 6),
 "rice": (r"\brice\b", r"cake|cracker|vinegar|noodle|pudding|krisp|crisp|puff|cauliflower|milk|flour|bowl|pilaf|mix|wine|chex|roni|paper|bran|fried|snack|bar\b|treat|seasoned|sauce|seaweed|chicken|bean|cereal|ready|microwav|cup|candy|chip|dessert|syrup|cook", ("rices", "white-rices", "long-grain-rices", "jasmine-rice"), "g", LB, .5, 8),
 "pasta": (r"\b(pasta|spaghetti|penne|rotini|fusilli|linguine|rigatoni|macaroni|farfalle|fettuccine)\b", r"sauce|salad|cheese|chickpea|lentil|gluten|meat|ring|rice|protein|bean|edamame|soup|dinner|alfredo|fresh|ravioli|squash|hearts|bowl|marinara|tomato|roni", ("pastas", "dry-pastas", "spaghetti"), "g", LB, .5, 9),
 "beef": (r"\bground beef\b|\bbeef.*ground\b", r"plant|impossible|beyond|taco|season|jerky|dog|lasagna|soup", (), "g", LB, 3, 16),
 "breast": (r"chicken breasts?\b", r"nugget|strip|bread|deli|lunch|sausage|canned|can\b|chunk|tender|patt|cooked|grilled|plant|sliced|soup|dog|smoked|roasted|jerky|chip|stuffed|salad|dumpling", (), "g", LB, 1.5, 14),
 "legs": (r"chicken (legs?|drumsticks?|thighs?)\b", r"cooked|nugget|bread|grilled|plant|korma|soup", (), "g", LB, .7, 10),
 "eggs": (r"\beggs?\b", r"noodle|roll|nog|bite|white|liquid|chocolate|candy|plant|just|salad|plastic|mayo|patt|quail|dye|sandwich|kinder|waffle|muffin|benedict|tart|bagel|bread|pasta|easter|surprise|boiled|dumpling|duck|drop|cream|reese|cadbury|fried|egglife|wrap", ("eggs", "chicken-eggs", "free-range-chicken-eggs"), "pc", 12, 1.2, 14),
 "milk": (r"\bmilk\b", r"chocolate|almond|oat|soy|coconut|condensed|evaporated|powder|dry|butter|cashew|goat|rice|bar\b|tea|strawberry|vanilla|plant|malt|shake|cookie|cereal|candy|coffee|cream|protein|bread|thistle|kefir|yogurt|cheese|macadamia|pea|flax|banana|biscuit|lactose|honey|caramel|formula|frother|lotion|soap|bath|truffle|bun|hemp|walnut|pistachio|drink|latte", ("milks", "whole-milks", "pasteurised-milks"), "ml", 3785.41, 2, 16),
 "cheddar": (r"\bcheddar\b", r"cracker|popcorn|chip|soup|mac|sauce|puff|goldfish|bunn|broccoli|bacon|snack|crisp|pretzel|dip|spread|sour|potato|bagel|vegan|plant|jalape|stick|sausage|biscuit|bread|egg|cheez|ritz|combo|rice|pasta|burger|dog|ruffle|kettle|corn|bites|smoked almond|crunch|salsa", (), "g", LB, 3, 26),
 "american": (r"\bamerican\b.*\b(cheese|slices|singles)\b|\bcheese\b.*\bamerican\b", r"plant|vegan|mac|dog", (), "g", LB, 2, 16),
 "bananas": (r"^(fresh |organic )*bananas?\b(?!.*(bread|chip|pudding|cereal|milk|flavor|muffin|snack|nut|split|cream|dried|puree|sauce|ketchup|smoothie))", r"$^", ("bananas",), "g", LB, .15, 2),
 "tomatoes": (r"^(fresh |organic )*(roma|vine|beefsteak|red|slicing)?\s*tomato(es)?\b(?!.*(sauce|paste|soup|dice|crush|can|dried|ketchup|puree|juice|peeled|stewed|whole|salsa|sun|basil))", r"$^", (), "g", LB, .5, 7),
 "potatoes": (r"\b(russet|gold|red|yukon|white) potato(es)?\b", r"chip|mash|fries|salad|crisp|instant|frozen|hash|soup|bread|bun|roll|sweet", (), "g", LB, .2, 5),
 "sugar": (r"\b(granulated|cane|white|pure)\b.*\bsugar\b", r"free|brown|powder|confection|snap|cookie|no sugar|coconut|syrup|soda|cola|zero|cub|raw|turbinado|packet|vanilla|scrub|jaggery|candy|gum|less", (), "g", LB, .4, 5),
 "coffee": (r"\bcoffee\b|\bground\b.*\broast\b", r"instant|pod|k-cup|kcup|creamer|filter|candy|ice|cold|latte|bottle|drink|cake|decaf|bar\b|mate|rtd|concentrate|canned|chocolate|liqueur|mug|syrup|flavor|yogurt|capsule|single|espresso can|packet|stick|3 in 1|mix", (), "g", LB, 4, 40),
}
NOT = re.compile(r"pierog|burrito|pizza|energy|monster|vanilla|frnch|honey|quesadilla|ravioli|wrap|sandwich|taquito|frozen meal|flavou?r", re.I)
MIN = {"flour": 400, "rice": 400, "sugar": 400, "bread": 300, "pasta": 200, "coffee": 200, "beef": 300, "cheddar": 150, "american": 150, "milk": 900, "eggs": 6}
SMALL = {"Of", "And", "With", "In", "The", "For", "A", "Or", "Ct", "Oz"}
def tidy(n):
    n = re.sub(r"\s+", " ", re.sub(r"[<>]", "", n)).strip(" ,.-")
    if n.upper() == n: n = " ".join(w.capitalize() for w in n.lower().split(" "))
    return n[:80]
JUNK = re.compile(r"^(unknown|undefined|n/?a|none|test|\?+|\d+)$", re.I)
stores, SI, prods, PI, off = [], {}, [], {}, {}
bad = 0
for d, ty, pn, on, br, q, u, cat, tags, price, per, disc, st, city, disp, code in sorted(R, key=lambda x: x[0], reverse=True):
    st = {'Aldi': 'ALDI', 'Wal-Mart': 'Walmart'}.get(st, st)
    if not st or not price or price <= 0 or price > 500: continue
    state = next((x for x in reversed(disp) if x in STATES), ""); zip_ = next((x for x in disp if re.fullmatch(r"\d{5}(-\d+)?", x)), "")
    raw = pn or on or cat.split(":")[-1].replace("-", " ").capitalize()
    n = tidy(on if on and (len(pn) < 4) else raw)
    if len(n) < 3 or JUNK.match(n): bad += 1; continue
    sk = (st, city or "", state, zip_)
    if sk not in SI: SI[sk] = len(stores); stores.append([st[:40], (city or "")[:40], state, zip_])
    pk = code or cat + "|" + str(per)
    if pk not in PI:
        sz = size(raw, q, u) if ty == "PRODUCT" else None
        PI[pk] = len(prods); b = br.split(",")[0].strip()[:40]
        prods.append({"n": n, "b": "" if b.lower() in n.lower() else b, "z": sz, "t": [t.split(":")[-1].lower() for t in tags], "c": cat.split(":")[-1], "per": per, "raw": raw + " " + (on or "")})
    k = (PI[pk], SI[sk])
    if k not in off: off[k] = [round(price * (LB / 1000 if per == 'KILOGRAM' else 1), 2), d, 1 if disc else 0]
by = defaultdict(list)
for (p, s), o in off.items(): by[p].append((s, o))
# staples: price in the unit that the national average uses
best = defaultdict(list)
for i, p in enumerate(prods):
    txt = p["raw"].lower()
    if NOT.search(txt): continue
    for k, (yes, no, tg, kind, amt, lo, hi) in STAPLE.items():
        ok = (re.search(yes, txt) or p["c"] in tg) and not re.search(no, txt)
        if not ok: continue
        for s, o in by[i]:
            if p["per"] == "KILOGRAM": up = o[0] * amt / LB if kind == "g" else None
            elif p["per"] == "UNIT" or not p["z"] or p["z"][0] != kind or p["z"][1] < MIN.get(k, 0): up = None
            else: up = o[0] / p["z"][1] * amt
            if up and lo <= up <= hi: best[k].append([round(up, 2), i, s])
        break
S = {}
for k, a in best.items():
    a.sort(); seen, keep = set(), []
    for x in a:
        c = stores[x[2]][0]
        if c in seen: continue
        seen.add(c); keep.append(x)
    S[k] = keep[:6]
# chain price level on identical barcodes: each chain against the average of the chains that sell it
lv = defaultdict(list)
for i, a in by.items():
    ch = defaultdict(list)
    for s, o in a:
        if o[1] >= max(r[0] for r in R)[:4] + "-01-01": ch[stores[s][0]].append(o[0])
    if len(ch) < 2: continue
    m = {c: sum(v) / len(v) for c, v in ch.items()}
    if max(m.values()) > 3 * min(m.values()): continue
    g = sum(map(math.log, m.values())) / len(m)
    for c, v in m.items(): lv[c].append(math.log(v) - g)
L = sorted(([c, round(100 * math.exp(sum(v) / len(v)), 1), len(v)] for c, v in lv.items() if len(v) >= 40), key=lambda x: x[1])
def sz(z):
    if not z: return ""
    k, v = z
    if k == "pc": return f"{v:g} ct"
    if k == "g": return f"{v / LB:.3g} lb" if v >= LB else f"{v / LB * 16:.3g} oz"
    return f"{v / 3785.41:.3g} gal" if v >= 1800 else f"{v / FO:.3g} fl oz"
P = [[p["n"], p["b"], "per lb" if p["per"] == "KILOGRAM" else "each" if p["per"] == "UNIT" else "" if SIZE.search(p["n"]) else sz(p["z"]), [[s, *o] for s, o in sorted(by[i], key=lambda x: x[1][0])]] for i, p in enumerate(prods)]
if len(P) < 2000: raise SystemExit(f"too few products: {len(P)}")
last = max(r[0] for r in R)
os.makedirs("us", exist_ok=True)
json.dump({"updated": min(last, str(datetime.date.today())), "source": "Open Prices, Open Food Facts contributors, ODbL", "stores": stores, "products": P, "staples": S, "levels": L}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(R), "prices", len(P), "products", len(stores), "stores", "skipped", bad, "multi", sum(len({stores[s][0] for s, _ in a}) > 1 for a in by.values()), os.path.getsize(OUT))
for k in STAPLE: print(k, [(x[0], prods[x[1]]["n"], stores[x[2]][0]) for x in S.get(k, [])])
print(L)
