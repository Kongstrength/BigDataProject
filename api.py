import os, sys, requests, pandas as pd

RESOURCE_ID = "872273ec-7610-40c5-971f-e2dcb2dd5f16"
BASE_URL = "https://data.go.th/api/3/action/datastore_search"  # Updated URL based on error message
CSV_PATH = "opend_ckan_export.csv"  # Changed to local path for Windows

API_KEY = os.getenv("OPEND_API_KEY") or "byafribvNxLslNPYUOqVwUc95C2nsmtM"  # ใส่ key

# ---- Headers เลียนแบบ Postman/เบราว์เซอร์ ----
headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://data.go.th",
    "Referer": "https://data.go.th/",
    "Authorization": API_KEY,    # Try Authorization header instead
}

params = {
    "resource_id": RESOURCE_ID,
    "limit": 1000,
    "offset": 0,
    # Removed api-key from params as it's causing the 409 error
}

all_rows = []
total = None

with requests.Session() as s:
    # ลองยิงหน้าแรก test access
    try:
        r = s.get(BASE_URL, params=params, headers=headers, timeout=(6, 30))
        print(f"Status Code: {r.status_code}")
        print(f"Response Headers: {dict(r.headers)}")
        
        if r.status_code == 403:
            print("ยัง 403 → มีโอกาสสูงว่า IP Colab ไม่ถูกอนุญาตใน API Key (Whitelist).")
            print("วิธีแก้เร็ว: ตั้งค่า Key เป็น 'Allow Any IP' ในหน้า Manage API Key ของ opend.data.go.th")
            sys.exit(1)
        elif r.status_code == 409:
            print("409 Conflict Error - This might be due to:")
            print("1. Rate limiting")
            print("2. API key restrictions")
            print("3. Server-side conflicts")
            print(f"Response text: {r.text[:500]}")
            sys.exit(1)
        
        r.raise_for_status()
        data = r.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"JSON decode failed: {e}")
        print(f"Raw response: {r.text[:500]}")
        sys.exit(1)
    if not data.get("success"):
        print("API success=False:", str(data)[:300]); sys.exit(1)

    result = data["result"]
    total = result.get("total", 0)
    all_rows.extend(result.get("records", []))

    # ทำต่อจนกว่าจะครบ total
    fetched = len(result.get("records", []))
    while fetched < total:
        params["offset"] = fetched
        try:
            r = s.get(BASE_URL, params=params, headers=headers, timeout=(6, 30))
            if r.status_code == 403:
                print("โดน 403 ระหว่างดึงหน้าเพิ่ม → คาดว่า WAF/Rate limit + IP"); break
            elif r.status_code == 409:
                print(f"409 Conflict at offset {fetched} - stopping"); break
            r.raise_for_status()
            data = r.json()
        except requests.exceptions.RequestException as e:
            print(f"Request failed at offset {fetched}: {e}"); break
        if not data.get("success"): break
        recs = data["result"].get("records", [])
        if not recs: break
        all_rows.extend(recs)
        fetched += len(recs)

# เซฟ CSV
df = pd.DataFrame(all_rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
print(f"Saved to: {CSV_PATH}, rows={len(df)} / total={total}")
print(df.head())
