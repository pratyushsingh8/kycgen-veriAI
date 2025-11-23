# backend/run_day1_face_verify.py
import requests, os, json

API = "http://127.0.0.1:8000"
SAMPLES_DIR = "../data/sample_ids"
pairs = []
for i in range(1,11):
    idf = f"id_{i}.jpg"
    sff = f"selfie_{i}.jpg"
    # Upload id image
    with open(os.path.join(SAMPLES_DIR,idf),'rb') as fh:
        r1 = requests.post(API + "/upload", files={"file": fh})
    j1 = r1.json(); fname1=j1.get("filename")
    # Upload selfie
    with open(os.path.join(SAMPLES_DIR,sff),'rb') as fh:
        r2 = requests.post(API + "/upload", files={"file": fh})
    j2 = r2.json(); fname2=j2.get("filename")
    # call face-verify
    res = requests.post(API + "/face-verify", json={"id_image": fname1, "selfie": fname2})
    print(i, res.json())
    pairs.append({"id": idf, "selfie": sff, "result": res.json()})

outp = os.path.join("..","data","face_verify_results.json")
with open(outp,"w") as o:
    json.dump(pairs, o, indent=2)
print("Saved face verify results to", outp)
