# KYCGen — Smart AI-Driven KYC Onboarding

**Team:** VeriAI
**Hackathon:** AnitaB.org GHCI 2025 

---

## 📌 Overview

KYCGen is an AI-powered KYC onboarding framework designed to:

* Extract customer details from ID documents using OCR
* Verify identity using face matching
* Validate user intent with a pluggable LLM or local fallback engine
* Produce PASS/REVIEW/FAIL outcomes using a transparent, policy-driven decision engine
* Generate immutable audit logs for compliance

This repository contains both backend (Flask) and frontend (HTML/JS) components for a fully functional Round-2 MVP.

---

## 🏗️ Architecture

```
User → Frontend → Backend APIs → OCR → Intent Engine → Face Match → Decision Engine → Audit Logs
```

### Components

* **Frontend:** Single-page Bootstrap interface
* **Backend:** Flask REST API
* **OCR:** Tesseract / EasyOCR
* **Face Verification:** DeepFace (mockable)
* **Intent Verification:** OpenAI / Local Heuristic Fallback
* **Decision Engine:** JSON-based policy rules
* **Audit Store:** JSON logs saved in backend/audits/

---

## 🚀 Features

### ✔ Document Upload

* Supports JPG/PNG ID uploads
* Supports selfie uploads
* Local preview

### ✔ OCR Extraction

* Extracts Name / DOB / ID Number
* Editable by user

### ✔ Intent Verification

* LLM-based (OpenAI) if key provided
* Local fallback (heuristic, explainable)
* Returns intent confidence (0–1)

### ✔ Face Matching

* DeepFace comparison
* Mock mode for stable demos

### ✔ Decision Engine

Uses `docs/policy.json`:

```
{
  "rules": [
    {"name": "face_match", "weight": 0.5, "threshold_distance": 0.40},
    {"name": "ocr_confidence", "weight": 0.3, "threshold": 0.90},
    {"name": "intent_confidence", "weight": 0.2, "threshold": 0.70}
  ],
  "pass_score": 0.75
}
```

Outputs:

* PASS
* REVIEW
* FAIL

### ✔ Audits

* Every decision saved in `/backend/audits`
* Downloadable via `/audit/<filename>` endpoint

---

## 🛠️ Installation

### 1) Clone the Repository

```
git clone https://github.com/pratyushsingh8/kycgen-veriAI.git
cd kycgen-veriAI
```

### 2) Backend Setup

```
cd backend
python -m venv venv
./venv/Scripts/activate
pip install -r requirements.txt
```

### 3) Environment Variables

Create `backend/.env`:

```
OPENAI_API_KEY=        # optional
USE_LOCAL_INTENT=true  # recommended for offline demo
USE_MOCK_FACE=true      # deterministic for demos
FLASK_ENV=development
```

### 4) Run Backend

```
python app.py
```

Backend runs at: **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

### 5) Run Frontend

Open the file:

```
frontend/index.html
```

Or serve via:

```
cd frontend
python -m http.server 5500
```

---

## 📂 Project Structure

```
kycgen-veriAI/
  backend/
    app.py
    services/
      ocr.py
      face_match.py
      intent_engine.py
      decision_engine.py
    audits/
    uploads/
    scripts/
    docs/policy.json
  data/
    sample_ids/
    extracted_samples.json
    face_verify_results.json  
  frontend/
    index.html
  docs/
    metrics.csv
```

---

## 📊 Metrics (for Round 2)

Metrics CSV stored in `docs/metrics.csv` contains:

* OCR extraction accuracy
* Face verification accuracy
* Intent verification confidence distribution
* Decision classification breakdown

---

## 📞 Contact

For any technical queries:

* **Team Name:** VeriAI
* **Email:** [pratyush1275@gmail.com](mailto:pratyush1275@gmail.com)

---



