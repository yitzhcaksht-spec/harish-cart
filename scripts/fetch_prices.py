import gzip, io, json, os, re, zipfile, xml.etree.ElementTree as ET
from datetime import datetime, timezone
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Accept": "*/*",
}

def decode_maybe_compressed(raw_bytes):
    if len(raw_bytes) >= 2 and raw_bytes[0] == 0x1F and raw_bytes[1] == 0x8B:
        return gzip.decompress(raw_bytes)
    if len(raw_bytes) >= 2 and raw_bytes[0:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            xml_name = [n for n in zf.namelist() if n.lower().endswith(".xml")][0]
            return zf.read(xml_name)
    return raw_bytes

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
    # Shufersal serves PriceFull gz links on pricesprodpublic.blob.core.windows.net
    url = "https://prices.shufersal.co.il/FileObject/UpdateCategory?catID=2&storeId=0"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    links = re.findall(r'href=["\'](https://[^"\']*pricefull[^"\']*\.gz[^"\']*)["\']', r.text, re.I)
    if not links:
        # fallback: any blob.core.windows.net .gz link
        links = re.findall(r'href=["\'](https://[^"\']*blob\.core\.windows\.net[^"\']*\.gz[^"\']*)["\']', r.text, re.I)
    if not links:
        raise RuntimeError(f"No PriceFull link found (status {r.status_code}, len {len(r.text)})")
    gz_url = links[0].replace("&amp;", "&")
    data = requests.get(gz_url, headers=HEADERS, timeout=90).content
    return parse_price_xml(decode_maybe_compressed(data))

def fetch_kt():
    # BinaProjects JSON API (WFileType=4 => PriceFull)
    api = "https://ktshivuk.binaprojects.com/MainIO_Hok.aspx?WStore=0&WFileType=4"
    r = requests.get(api, headers=HEADERS, timeout=30)
    r.raise_for_status()
    files = r.json()
    if not isinstance(files, list) or not files:
        raise RuntimeError("KT MainIO_Hok returned empty list")
    fname = files[0].get("FileNm") or ""
    if not fname:
        raise RuntimeError(f"KT missing FileNm in {str(files[0])[:120]}")
    dl = f"https://ktshivuk.binaprojects.com/Download.aspx?FileNm={fname}"
    data = requests.get(dl, headers=HEADERS, timeout=90).content
    return parse_price_xml(decode_maybe_compressed(data))

def fetch_victory():
    url = "https://laibcatalog.co.il/"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    m = re.search(r'href=["\']([^"\']*7290696200003[^"\']*PriceFull[^"\']*)["\']', r.text, re.I)
    if not m:
        raise RuntimeError("No Victory PriceFull link found")
    dl = m.group(1)
    if not dl.startswith("http"):
        dl = "https://laibcatalog.co.il/" + dl.lstrip("/")
    data = requests.get(dl, headers=HEADERS, timeout=60).content
    return parse_price_xml(decode_maybe_compressed(data))

def main():
    os.makedirs("data", exist_ok=True)
    catalogs, errors = {}, {}
    for cid, fn in [("shufersal", fetch_shufersal), ("kt", fetch_kt), ("victory", fetch_victory)]:
        try:
            items = fn()
            catalogs[cid] = items
            print(f"[OK] {cid}: {len(items)} items")
        except Exception as e:
            errors[cid] = str(e)
            print(f"[ERR] {cid}: {e}")

    out = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "catalogs": catalogs,
        "errors": errors,
    }
    with open("data/prices.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print("Saved data/prices.json")

if __name__ == "__main__":
    main()
