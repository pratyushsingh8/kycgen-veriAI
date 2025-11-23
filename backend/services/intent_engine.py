# backend/services/intent_engine.py
import os, json, re
from dotenv import load_dotenv
load_dotenv()

USE_LOCAL_INTENT = os.getenv("USE_LOCAL_INTENT", "false").lower() in ("1","true","yes")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Try to import OpenAI if present
_openai = None
if not USE_LOCAL_INTENT and OPENAI_API_KEY:
    try:
        import openai
        _openai = openai
        _openai.api_key = OPENAI_API_KEY
    except Exception:
        _openai = None

# --- Local utility: extract name and dob heuristically from text
def _extract_name_dob(text):
    # very simple heuristics
    name = None
    dob = None
    if not text or not isinstance(text, str):
        return name, dob

    # try to find lines like "Name: X Y"
    m = re.search(r"Name[:\s\-]*([A-Z][A-Za-z .'-]{2,})", text, re.IGNORECASE)
    if m:
        name = m.group(1).strip()

    # find DOB like YYYY-MM-DD or DD-MM-YYYY or DD/MM/YYYY
    m2 = re.search(r"(\d{4}-\d{1,2}-\d{1,2})", text)
    if not m2:
        m2 = re.search(r"(\d{1,2}[-/]\d{1,2}[-/]\d{4})", text)
    if m2:
        dob = m2.group(1).strip()

    # fallback: first two words as name
    if not name:
        words = re.findall(r"[A-Za-z]{2,}", text)
        if len(words) >= 2:
            name = f"{words[0]} {words[1]}"

    return name, dob

# --- Local question generation (fallback)
def _local_generate_questions(extracted_fields):
    # extracted_fields may be raw text or dict; handle both
    if isinstance(extracted_fields, dict):
        raw = " ".join([str(v) for v in extracted_fields.values()])
    else:
        raw = str(extracted_fields or "")
    name, dob = _extract_name_dob(raw)
    questions = []
    if name:
        questions.append(f"Please confirm full name on document.")
    if dob:
        questions.append(f"Please confirm date of birth on document.")
    # ensure exactly 2 questions
    while len(questions) < 2:
        questions.append("Please confirm the full name on the document.")
    return {"questions": questions, "source": "local-fallback"}

# --- Local assessor: simple heuristic scoring
def _local_assess(extracted_fields, answers):
    if isinstance(extracted_fields, dict):
        raw = " ".join([str(v) for v in extracted_fields.values()])
    else:
        raw = str(extracted_fields or "")
    name, dob = _extract_name_dob(raw)
    score = 0.0
    total = 0
    analysis_msgs = []

    # question 1 -> name
    if name:
        total += 1
        a0 = (answers[0] if len(answers) > 0 else "")
        # normalize
        n_clean = re.sub(r"[^A-Za-z]", "", name or "").lower()
        a_clean = re.sub(r"[^A-Za-z]", "", a0 or "").lower()
        if n_clean and a_clean and n_clean == a_clean:
            score += 1.0
            analysis_msgs.append("Name matches exactly.")
        elif n_clean and a_clean and (n_clean in a_clean or a_clean in n_clean):
            score += 0.7
            analysis_msgs.append("Name matches partially.")
        else:
            analysis_msgs.append("Name mismatch or not provided.")

    # question 2 -> dob
    if dob:
        total += 1
        a1 = (answers[1] if len(answers) > 1 else "")
        d_clean = re.sub(r"[^0-9]", "", dob)
        a1_clean = re.sub(r"[^0-9]", "", a1 or "")
        if d_clean and a1_clean and d_clean == a1_clean:
            score += 1.0
            analysis_msgs.append("DOB matches exactly.")
        else:
            # partial numeric match
            if d_clean and a1_clean and (d_clean.endswith(a1_clean) or a1_clean.endswith(d_clean)):
                score += 0.6
                analysis_msgs.append("DOB partially matches.")
            else:
                analysis_msgs.append("DOB mismatch or not provided.")

    if total == 0:
        # no extracted attributes found => return neutral confidence
        intent_confidence = 0.5
    else:
        intent_confidence = float(score) / float(total)
        # map into [0.3, 0.95] to avoid extremes
        intent_confidence = 0.3 + 0.65 * intent_confidence

    return {"intent_confidence": round(intent_confidence, 3), "analysis": " | ".join(analysis_msgs), "source": "local-fallback"}

# --- Public functions used by app
def generate_questions(extracted_fields):
    # If user forced local intent, or no OpenAI client available -> fallback
    if USE_LOCAL_INTENT or _openai is None:
        return _local_generate_questions(extracted_fields)

    # Attempt OpenAI call, but catch all errors and fall back
    try:
        prompt = f"You are a KYC assistant. Given extracted fields: {extracted_fields}\nCreate up to 2 concise verification questions and return JSON like {{\"questions\": [..]}}"
        resp = _openai.ChatCompletion.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}], max_tokens=200)
        content = resp['choices'][0]['message']['content']
        try:
            j = json.loads(content)
            if isinstance(j, dict) and "questions" in j:
                return j
        except Exception:
            # try to split lines into questions
            qs = [q.strip() for q in content.splitlines() if q.strip()]
            return {"questions": qs[:2], "source": "openai-raw"}
    except Exception as e:
        # fallback
        return _local_generate_questions(extracted_fields)

def assess_answers(extracted_fields, answers):
    if USE_LOCAL_INTENT or _openai is None:
        return _local_assess(extracted_fields, answers)

    # attempt OpenAI assessment
    try:
        prompt = f"Given extracted fields: {extracted_fields} and answers: {answers}\nReturn JSON {{\"intent_confidence\": number_between_0_and_1, \"analysis\": \"short.\"}}"
        resp = _openai.ChatCompletion.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}], max_tokens=200)
        content = resp['choices'][0]['message']['content']
        try:
            j = json.loads(content)
            if isinstance(j, dict) and "intent_confidence" in j:
                return j
        except Exception:
            # if the OpenAI output is not JSON, provide fallback result and include text
            return {"intent_confidence": 0.5, "analysis": f"openai-nonjson:{content}"}
    except Exception as e:
        # include the error text for logging, but return a safe fallback
        return {"intent_confidence": 0.5, "analysis": f"OpenAI error: {str(e)}", "error": True}
