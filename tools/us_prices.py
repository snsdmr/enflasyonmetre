"""US shelf prices by product and store from Open Prices (Open Food Facts contributors, ODbL). Runs daily in GitHub Actions."""
import json, time, urllib.request, datetime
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
print(len(rows), len(out))
json.dump(out, open("us_raw.json", "w"), ensure_ascii=False)
