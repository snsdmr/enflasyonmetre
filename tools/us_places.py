"""US cities: free food, free stuff and free-entry places from OpenStreetMap (ODbL). Runs weekly in GitHub Actions."""
import json, math, time, urllib.request, urllib.parse, datetime, os
C = """New York, NY|40.73|-73.97;Los Angeles, CA|34.05|-118.25;Chicago, IL|41.88|-87.65;Houston, TX|29.76|-95.37;Phoenix, AZ|33.45|-112.07;Philadelphia, PA|39.96|-75.16;San Antonio, TX|29.43|-98.49;San Diego, CA|32.75|-117.13;Dallas, TX|32.79|-96.79;Jacksonville, FL|30.33|-81.66;Austin, TX|30.28|-97.74;Fort Worth, TX|32.75|-97.33;San Jose, CA|37.33|-121.89;Columbus, OH|39.97|-83.00;Charlotte, NC|35.23|-80.84;Indianapolis, IN|39.77|-86.16;San Francisco, CA|37.77|-122.42;Seattle, WA|47.61|-122.33;Denver, CO|39.74|-104.98;Oklahoma City, OK|35.47|-97.52;Nashville, TN|36.16|-86.78;Washington, DC|38.90|-77.03;El Paso, TX|31.77|-106.45;Las Vegas, NV|36.17|-115.14;Boston, MA|42.35|-71.07;Detroit, MI|42.35|-83.06;Portland, OR|45.52|-122.67;Louisville, KY|38.24|-85.75;Memphis, TN|35.14|-90.02;Baltimore, MD|39.30|-76.61;Milwaukee, WI|43.05|-87.93;Albuquerque, NM|35.09|-106.63;Tucson, AZ|32.22|-110.95;Fresno, CA|36.75|-119.78;Sacramento, CA|38.57|-121.48;Mesa, AZ|33.41|-111.82;Kansas City, MO|39.09|-94.58;Atlanta, GA|33.76|-84.39;Omaha, NE|41.26|-95.96;Colorado Springs, CO|38.84|-104.81;Raleigh, NC|35.78|-78.64;Miami, FL|25.78|-80.21;Minneapolis, MN|44.97|-93.26;Tampa, FL|27.95|-82.46;New Orleans, LA|29.96|-90.07;Cleveland, OH|41.49|-81.68;Pittsburgh, PA|40.44|-79.98;St. Louis, MO|38.63|-90.22;Salt Lake City, UT|40.76|-111.89;Honolulu, HI|21.31|-157.85"""
EP = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
OUT = "us/places.json"
old = json.load(open(OUT)) if os.path.exists(OUT) else {"cities": {}}
def ask(q):
    for n in range(6):
        try:
            r = urllib.request.Request(EP[n % 3], urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "enflasyonmetre-places/1.0 (https://enflasyonmetre.online)"})
            return json.load(urllib.request.urlopen(r, timeout=280))["elements"]
        except Exception as e:
            print("  retry", n, str(e)[:80], flush=True); time.sleep(8 + 6 * n)
KIND = ['nwr["social_facility"~"^(food_bank|soup_kitchen|clothing_bank)$"]', 'nwr["amenity"~"^(give_box|food_sharing|freeshop)$"]', 'nwr["amenity"="public_bookcase"]', 'nwr["tourism"="museum"]["fee"="no"]', 'nwr["tourism"="gallery"]["fee"="no"]', 'nwr["tourism"="zoo"]["fee"="no"]']
BOX = ["(24.4,-125,49.5,-66.9)", "(18.8,-160.4,22.3,-154.7)"]
E, FAIL = [], []
for q in KIND:
    e = ask(f"[out:json][timeout:240][maxsize:536870912];({''.join(q + b + ';' for b in BOX)});out center tags;")
    print(q, None if e is None else len(e), flush=True)
    if e: E += e
    else: FAIL.append(q)
    time.sleep(5)
if len(E) < 1000: raise SystemExit("too few places")
def km(a, b, c, d):
    p = math.pi / 180
    return 12742 * math.asin(math.sqrt(math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2))
def pos(x): c = x.get("center", x); return c["lat"], c["lon"]
res = {}
for row in C.split(";"):
    name, la, lo = row.split("|"); la, lo = float(la), float(lo)
    e = [x for x in E if abs(pos(x)[0] - la) < .2 and km(la, lo, *pos(x)) <= 14]
    L = []
    for x in e:
        t = x.get("tags", {}); sf, am = t.get("social_facility"), t.get("amenity")
        k = "food" if sf in ("food_bank", "soup_kitchen") or am == "food_sharing" else "see" if t.get("tourism") else "stuff"
        n = t.get("name") or {"food_sharing": "Community fridge or pantry", "public_bookcase": "Free book box", "give_box": "Give box", "freeshop": "Free shop"}.get(am)
        if not n: continue
        d = {"soup_kitchen": "Free meals", "food_bank": "Free groceries", "clothing_bank": "Free clothes"}.get(sf) or {"food_sharing": "Take what you need", "public_bookcase": "Free books", "give_box": "Free items", "freeshop": "Free items"}.get(am) or "Free entry"
        ad = " ".join(v for v in (t.get("addr:housenumber"), t.get("addr:street")) if v)
        c = x.get("center", x)
        o = {"i": x["type"][0] + str(x["id"]), "k": k, "n": n[:90], "d": d, "a": ad, "y": round(c["lat"], 5), "x": round(c["lon"], 5)}
        if t.get("opening_hours"): o["h"] = t["opening_hours"][:90]
        w = t.get("website") or t.get("contact:website")
        if w and w.startswith("http"): o["u"] = w[:200]
        p = t.get("phone") or t.get("contact:phone")
        if p: o["p"] = p[:30]
        L.append(o)
    lim = {"food": 40, "see": 25, "stuff": 40}; L.sort(key=lambda o: (-("h" in o) - ("u" in o) - bool(o["a"]), o["n"])); keep = []
    for o in L:
        if lim[o["k"]] > 0: lim[o["k"]] -= 1; keep.append(o)
    if FAIL:  # keep last week's places of a kind that did not answer
        have = {o["i"] for o in keep}; kinds = {"food" if "food_bank" in q else "see" if "tourism" in q else "stuff" for q in FAIL}
        keep += [o for o in old["cities"].get(name, []) if o["k"] in kinds and o["i"] not in have]
    res[name] = keep; print(name, {k: sum(o["k"] == k for o in keep) for k in lim})
assert sum(map(len, res.values())) > 200
os.makedirs("us", exist_ok=True)
json.dump({"updated": str(datetime.date.today()), "source": "OpenStreetMap contributors, ODbL", "cities": res}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
