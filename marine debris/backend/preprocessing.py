"""
Sonar Image Preprocessing Module
Handles image file decoding, integrity checks, and normalization for YOLOv8 model inference.
"""

import os
import cv2
import numpy as np
from backend.config import settings

class PreprocessingError(Exception):
    pass

def decode_image_file(file_bytes: bytes, filename: str) -> np.ndarray:
    """
    Decodes raw uploaded bytes into an OpenCV BGR numpy array.
    Validates file size, file extension, and decodability.
    """
    if not file_bytes:
        raise PreprocessingError("Uploaded file is empty (0 bytes).")

    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > settings.MAX_IMAGE_SIZE_MB:
        raise PreprocessingError(f"File size ({size_mb:.1f} MB) exceeds maximum allowed limit of {settings.MAX_IMAGE_SIZE_MB} MB.")

    ext = os.path.splitext(filename)[1].lower()
    if ext and ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise PreprocessingError(f"Unsupported file format '{ext}'. Allowed extensions: {', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}")

    np_arr = np.frombuffer(file_bytes, np.uint8)
    img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img_bgr is None or img_bgr.size == 0:
        raise PreprocessingError("Could not decode image. The file may be corrupted or not a valid image format.")

    h, w = img_bgr.shape[:2]
    if h < 16 or w < 16:
        raise PreprocessingError(f"Image dimensions too small ({w}x{h}). Minimum required: 16x16.")

    return img_bgr

def preprocess_for_inference(img_bgr: np.ndarray, max_dim: int = 960) -> np.ndarray:
    """
    Prepares a validated sonar image for model inference.
    Ensures 3-channel representation and caps extreme dimensions while preserving aspect ratio.
    Does NOT distort or over-process the original acoustic data.
    """
    if img_bgr is None:
        raise PreprocessingError("Null image passed to preprocessor.")

    h, w = img_bgr.shape[:2]

    if max(h, w) > max_dim:
        scale = max_dim / float(max(h, w))
        new_w = int(round(w * scale))
        new_h = int(round(h * scale))
        processed = cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
    else:
        processed = img_bgr.copy()

    return processed
