# scripts/extract_and_save.py
import requests, re, csv, sys, os

BASE = "http://127.0.0.1:8000"

def extract(filename):
    r = requests.post(f"{BASE}/extract", json={"filename": filename}, timeout=60)
    r.raise_for_status()
    data = r.json()
    raw = data.get("raw_text", "") if isinstance(data, dict) else (r.text or "")
    # Try to find patterns
    name = None
    dob = None
    idnum = None

    m = re.search(r"Name:\s*([A-Za-z .]+)", raw)
    if m: name = m.group(1).strip()
    m = re.search(r"DOB\s*[:\-]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", raw)
    if m: dob = m.group(1).strip()
    m = re.search(r"ID\s*[:\-]?\s*([A-Za-z0-9\-_]+)", raw)
    if m: idnum = m.group(1).strip()

    return {"filename": filename, "raw_text": raw, "name": name, "dob": dob, "id": idnum}

if __name__ == "__main__":
    # Example usage: python scripts/extract_and_save.py b5e..._id_1.jpg
    if len(sys.argv) < 2:
        print("Usage: python scripts/extract_and_save.py <uploaded_filename> [more...]")
        sys.exit(1)
    out_file = "ocr_results.csv"
    rows = []
    for fn in sys.argv[1:]:
        print("Extracting:", fn)
        rows.append(extract(fn))

    # append to CSV (create header if needed)
    write_header = not os.path.exists(out_file)
    with open(out_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["filename","raw_text","name","dob","id"])
        if write_header:
            writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print("Saved to", out_file)
