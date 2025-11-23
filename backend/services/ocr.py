# backend/services/ocr.py
import easyocr, logging
reader = easyocr.Reader(['en'], gpu=False)

def extract_text(image_path):
    try:
        results = reader.readtext(image_path, detail=0)
        return " ".join(results)
    except Exception as e:
        logging.exception("OCR failed")
        return ""
