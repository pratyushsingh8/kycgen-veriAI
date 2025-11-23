# backend/services/decision_engine.py
import json, os, datetime
POLICY_PATH = 'docs/policy.json'
AUDIT_DIR = 'audits'
os.makedirs(AUDIT_DIR, exist_ok=True)

def load_policy():
    with open(POLICY_PATH,'r') as f:
        return json.load(f)

def compute_face_score(distance):
    try:
        return max(0.0, 1.0 - float(distance))
    except:
        return 0.0

def make_decision(face_result, ocr_conf, intent_conf):
    policy = load_policy()
    weights = {r['name']: r['weight'] for r in policy['rules']}
    face_score = compute_face_score(face_result.get('distance', 1.0)) if face_result else 0.0
    score = face_score*weights.get('face_match',0) + ocr_conf*weights.get('ocr_confidence',0) + intent_conf*weights.get('intent_confidence',0)
    pass_score = policy.get('pass_score', 0.75)
    decision = 'PASS' if score >= pass_score else 'REVIEW'
    explanation = f"Score {score:.3f} (face:{face_score:.3f}, ocr:{ocr_conf:.3f}, intent:{intent_conf:.3f}) thr={pass_score}"
    out = {"decision": decision, "score": score, "explanation": explanation, "face_score": face_score}
    return out

def save_audit(decision_obj):
    filename = f"audit_{datetime.datetime.utcnow().isoformat().replace(':','_')}.json"
    path = os.path.join(AUDIT_DIR, filename)
    with open(path,'w') as f:
        json.dump(decision_obj, f, indent=2)
    return path
