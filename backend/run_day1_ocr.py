# backend/run_day1_ocr.py
import requests, os, json

API = "http://127.0.0.1:8000"
SAMPLES_DIR = "../data/sample_ids"
files = sorted([f for f in os.listdir(SAMPLES_DIR) if f.startswith("id_")])
results = []

for f in files:
    path = os.path.join(SAMPLES_DIR, f)
    with open(path,'rb') as fh:
        r = requests.post(API + "/upload", files={"file": fh})
    j = r.json()
    fname = j.get("filename")
    if not fname:
        print("upload failed for", f, j)
        continue
    # call extract
    ext = requests.post(API + "/extract", json={"filename": fname})
    ej = ext.json()
    print(f"Processed {f}: text len {len(ej.get('raw_text',''))}")
    results.append({"sample_file": f, "uploaded_filename": fname, "ocr": ej})
# save all results
outp = os.path.join("..","data","extracted_samples.json")
with open(outp,"w") as o:
    json.dump(results, o, indent=2)
print("Saved extraction results to", outp)
