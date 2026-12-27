import gzip, json, os, re, xml.etree.ElementTree as ET
from datetime import datetime, timezone
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; HarishCartBot/1.0)"}

def parse_price_xml(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = []
    for node in root.findall(".//Item"):
        code = (node.findtext("ItemCode") or "").strip()
        name = (node.findtext("ItemName") or "").strip()
        price_txt = (node.findtext("ItemPrice") or "").strip()
        if not code or not name or not price_txt:
            continue
        try:
            price = float(price_txt)
        except ValueError:
            continue
        items.append({
            "itemCode": code,
            "itemName": name,
            "manufacturerName": (node.findtext("ManufacturerName") or "").strip(),
            "unitQty": (node.findtext("UnitQty") or node.findtext("UnitOfMeasure") or "").strip(),
            "isWeighted": (node.findtext("bIsWeighted") or "0").strip() == "1",
            "price": price,
        })
    return items

def fetch_shufersal():
    # Shufersal public price transparency list (Harish Deal / fallback to latest PriceFull)
    url = "https://prices.shufersal.co.il/FileObject/UpdateCategory?catID=2&storeId=0"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    m = re.search(r'href="(https://prices\.shufersal\.co\.il/[^"]*PriceFull[^"]*\.gz[^"]*)"', r.text)
    if not m:
        return []
    gz_url = m.group(1).replace("&amp;", "&")
    data = requests.get(gz_url, headers=HEADERS, timeout=60).content
    return parse_price_xml(gzip.decompress(data))

def main():
    os.makedirs("data", exist_ok=True)
    catalogs = {}
    errors = {}
    try:
        catalogs["shufersal"] = fetch_shufersal()
    except Exception as e:
        errors["shufersal"] = str(e)

    out = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "catalogs": catalogs,
        "errors": errors,
    }
    with open("data/prices.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print("Saved data/prices.json — counts:", {k: len(v) for k, v in catalogs.items()}, "errors:", errors)

if __name__ == "__main__":
    main()
