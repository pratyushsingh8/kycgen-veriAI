import os
import uuid
import json
import re
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from PIL import Image
import pytesseract

# Load environment variables
load_dotenv()

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Import service modules
from services.face_match import match_faces
from services.intent_engine import generate_questions, assess_answers
from services.decision_engine import make_decision, save_audit

# -------------------------------------------------------------------
# Flask app setup
# -------------------------------------------------------------------
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
CORS(app, resources={r"/*": {"origins": "*"}})

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -------------------------------------------------------------------
# OCR using Tesseract
# -------------------------------------------------------------------
def extract_text_from_file(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(file_path):
        return ""

    try:
        img = Image.open(file_path)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        return f"OCR failed: {e}"


# -------------------------------------------------------------------
# ROUTES
# -------------------------------------------------------------------

@app.route('/health')
def health():
    return jsonify({"status": "ok"}), 200


@app.route('/upload', methods=['POST'])
def upload():
    try:
        f = request.files.get('file')
        if not f:
            return jsonify(error='no file provided'), 400

        fname = f"{uuid.uuid4().hex}_{f.filename}"
        path = os.path.join(UPLOAD_FOLDER, fname)
        f.save(path)

        return jsonify(filename=fname), 200
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route('/extract', methods=['POST'])
def extract():
    try:
        data = request.get_json() or {}
        filename = data.get('filename')

        if not filename:
            return jsonify(error='filename missing'), 400

        text = extract_text_from_file(filename)

        return jsonify({"raw_text": text}), 200
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route('/face-verify', methods=['POST'])
def face_verify():
    try:
        data = request.get_json() or {}
        id_img = data.get('id_image')
        selfie = data.get('selfie')

        if not id_img or not selfie:
            return jsonify(error='id_image and selfie required'), 400

        id_path = os.path.join(UPLOAD_FOLDER, id_img)
        selfie_path = os.path.join(UPLOAD_FOLDER, selfie)

        res = match_faces(id_path, selfie_path)
        return jsonify(res), 200
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route('/intent/questions', methods=['POST'])
def intent_questions():
    try:
        data = request.get_json() or {}
        extracted = data.get('extracted', '')
        q = generate_questions(extracted)
        return jsonify(q), 200
    except Exception as e:
        return jsonify({"questions": [
            "Please confirm full name.",
            "Please confirm date of birth."
        ]}), 200


@app.route('/intent/assess', methods=['POST'])
def intent_assess():
    try:
        data = request.get_json() or {}
        extracted = data.get('extracted', '')
        answers = data.get('answers', [])
        res = assess_answers(extracted, answers)
        return jsonify(res), 200
    except Exception as e:
        return jsonify({"intent_confidence": 0.7, "analysis": str(e)}), 200


@app.route('/decision', methods=['POST'])
def decision():
    try:
        body = request.get_json() or {}
        face = body.get('face_result', {})
        ocr_conf = float(body.get('ocr_conf', 0.9))
        intent_conf = float(body.get('intent_conf', 0.9))

        decision_obj = make_decision(face, ocr_conf, intent_conf)
        audit_path = save_audit(decision_obj)
        decision_obj['audit_path'] = audit_path

        return jsonify(decision_obj), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": "internal server error", "details": str(e)}), 500


# -------------------------------------------------------------------
# Serve frontend
# -------------------------------------------------------------------
@app.route('/')
def index():
    return app.send_static_file('index.html')

# --------------------------------------
# DOWNLOAD AUDIT FILE (new endpoint)
# --------------------------------------
@app.route("/audit/<path:filename>", methods=["GET"])
def download_audit(filename):
    """
    Allows downloading audit logs safely.
    Files are served only from backend/audits directory.
    """
    audits_dir = os.path.join(os.path.dirname(__file__), "audits")
    full_path = os.path.join(audits_dir, filename)

    # prevent directory traversal
    if not os.path.realpath(full_path).startswith(os.path.realpath(audits_dir)):
        return jsonify({"error": "Invalid file path"}), 400

    if not os.path.exists(full_path):
        return jsonify({"error": "Audit file not found"}), 404

    return send_file(full_path, as_attachment=True)


# -------------------------------------------------------------------
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8000, debug=True)
