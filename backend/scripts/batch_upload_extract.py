# scripts/batch_upload_extract.py
import os, requests, csv, re, time

BASE = "http://127.0.0.1:8000"
data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..","..", "data", "sample_ids"))

def upload(path):
    with open(path,"rb") as f:
        r = requests.post(f"{BASE}/upload", files={"file": f}, timeout=60)
    r.raise_for_status()
    return r.json().get("filename")

def extract(filename):
    r = requests.post(f"{BASE}/extract", json={"filename": filename}, timeout=60)
    r.raise_for_status()
    return r.json()  # expected to contain raw_text

def parse(raw):
    name = None
    dob = None
    idnum = None
    m = re.search(r"Name:\s*([A-Za-z .]+)", raw)
    if m: name = m.group(1).strip()
    m = re.search(r"DOB\s*[:\-]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", raw)
    if m: dob = m.group(1).strip()
    m = re.search(r"ID\s*[:\-]?\s*([A-Za-z0-9\-_]+)", raw)
    if m: idnum = m.group(1).strip()
    return name, dob, idnum

out_csv = os.path.abspath("ocr_batch_results.csv")
with open(out_csv, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["local_file","uploaded_filename","name","dob","id","raw_text"])
    for fname in os.listdir(data_dir):
        if not fname.lower().endswith(('.jpg','.png')): continue
        local = os.path.join(data_dir, fname)
        print("Uploading", fname)
        upfn = upload(local)
        print("Uploaded as", upfn)
        time.sleep(0.5)
        res = extract(upfn)
        raw = res.get("raw_text") if isinstance(res, dict) else str(res)
        name, dob, idnum = parse(raw)
        writer.writerow([fname, upfn, name or "", dob or "", idnum or "", raw])
        print("Saved row for", fname)
print("Done. CSV:", out_csv)
