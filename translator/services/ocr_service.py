import io
from typing import Tuple, Optional
import cv2
import numpy as np
from PIL import Image
import pytesseract


def preprocess_image_for_ocr(image: Image.Image) -> np.ndarray:
    try:
        image_np = np.array(image)
        if len(image_np.shape) == 3:
            gray = cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
        else:
            gray = image_np
        # Skip heavy denoising to avoid timeouts
        equalized = cv2.equalizeHist(gray)
        return equalized
    except Exception as e:
        print(f"Image preprocessing error: {e}")
        # Return simple grayscale conversion as fallback
        image_np = np.array(image)
        if len(image_np.shape) == 3:
            return cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
        return image_np


def ocr_image(image: Image.Image, lang_code: str) -> Tuple[str, Optional[float]]:
    processed = preprocess_image_for_ocr(image)
    pil_img = Image.fromarray(processed)
    data = pytesseract.image_to_data(pil_img, lang=lang_code, output_type=pytesseract.Output.DICT)
    text_parts = []
    confs = []
    for txt, conf in zip(data.get('text', []), data.get('conf', [])):
        if txt and txt.strip():
            text_parts.append(txt)
            try:
                c = float(conf)
                if c >= 0:
                    confs.append(c)
            except Exception:
                pass
    text = ' '.join(text_parts).strip()
    confidence = float(np.mean(confs)) if confs else None
    return text, confidence


def load_image_from_bytes(file_bytes: bytes) -> Image.Image:
    return Image.open(io.BytesIO(file_bytes)).convert('RGB')
