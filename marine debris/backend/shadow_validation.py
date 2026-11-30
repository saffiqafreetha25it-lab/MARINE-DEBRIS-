"""
Acoustic Shadow Validation Module
Performs physical acoustic shadow verification on side-scan sonar detections.
In side-scan sonar, elevated objects produce an acoustic specular highlight facing the transducer,
followed directly by an acoustic shadow zone (absorption) along the range swath away from the nadir.
"""

import cv2
import numpy as np
from typing import Dict, Any, List
from backend.config import settings

def analyze_acoustic_shadow(
    img_bgr: np.ndarray,
    box: List[float],
    ai_confidence: float
) -> Dict[str, Any]:
    """
    Analyzes the physical acoustic shadow around a detected object.
    
    Args:
        img_bgr: The decoded sonar image (OpenCV BGR numpy array).
        box: [x1, y1, x2, y2] bounding box of the detected object.
        ai_confidence: Confidence score from the YOLO AI model (0.0 to 1.0).
        
    Returns:
        Dict containing:
            - shadow_score: float (0.0 to 1.0)
            - shadow_score_percent: float (0.0 to 100.0)
            - status: str ("PASSED", "NEEDS_REVIEW", "UNVERIFIED")
            - anomaly_status: str ("VERIFIED", "NEEDS_REVIEW")
            - combined_confidence: float (0.0 to 1.0)
            - combined_confidence_percent: float (0.0 to 100.0)
            - metrics: Dict with detailed acoustic measurements
    """
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape[:2]

    x1, y1, x2, y2 = [int(round(v)) for v in box]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)

    bw = x2 - x1
    bh = y2 - y1

    if bw <= 0 or bh <= 0:
        return {
            "score": 0.0,
            "score_percent": 0.0,
            "status": "NEEDS_REVIEW",
            "anomaly_status": "NEEDS_REVIEW",
            "combined_confidence": ai_confidence,
            "combined_confidence_percent": round(ai_confidence * 100.0, 1),
            "metrics": {
                "reason": "Invalid bounding box dimensions."
            }
        }

    # 1. Object specular highlight region
    obj_roi = gray[y1:y2, x1:x2]
    obj_mean = float(np.mean(obj_roi))
    obj_max = float(np.max(obj_roi))

    # 2. Ambient seabed intensity (sampled in local perimeter around the object)
    pad_y1 = max(0, y1 - bh)
    pad_y2 = min(h, y2 + bh)
    pad_x1 = max(0, x1 - bw)
    pad_x2 = min(w, x2 + bw)
    surround_roi = gray[pad_y1:pad_y2, pad_x1:pad_x2]
    ambient_mean = float(np.median(surround_roi)) if surround_roi.size > 0 else 128.0

    # 3. Candidate shadow zones (left and right of object along range swath)
    # Range swath in side-scan sonar runs horizontally from center nadir
    cx = (x1 + x2) / 2.0
    swath_dir = -1 if cx < w / 2.0 else 1  # away from nadir

    shad_w = int(max(bw * 1.2, 16))

    # Candidate 1: away from center nadir
    if swath_dir > 0:
        sx1, sx2 = x2, min(w, x2 + shad_w)
    else:
        sx1, sx2 = max(0, x1 - shad_w), x1

    shad_roi_1 = gray[y1:y2, sx1:sx2] if sx2 > sx1 else None

    # Candidate 2: opposite side (handles edge nadirs or towfish flips)
    if swath_dir > 0:
        alt_sx1, alt_sx2 = max(0, x1 - shad_w), x1
    else:
        alt_sx1, alt_sx2 = x2, min(w, x2 + shad_w)

    shad_roi_2 = gray[y1:y2, alt_sx1:alt_sx2] if alt_sx2 > alt_sx1 else None

    # Select the candidate zone that exhibits the characteristic acoustic shadow drop
    mean_1 = float(np.mean(shad_roi_1)) if (shad_roi_1 is not None and shad_roi_1.size > 0) else 255.0
    mean_2 = float(np.mean(shad_roi_2)) if (shad_roi_2 is not None and shad_roi_2.size > 0) else 255.0

    if mean_1 <= mean_2 and shad_roi_1 is not None and shad_roi_1.size > 0:
        best_shad = shad_roi_1
        shad_mean = mean_1
    elif shad_roi_2 is not None and shad_roi_2.size > 0:
        best_shad = shad_roi_2
        shad_mean = mean_2
    else:
        best_shad = None
        shad_mean = ambient_mean

    # 4. Feature Extraction & Scoring
    # A. Highlight-to-Shadow Contrast
    # C = (I_obj - I_shad) / (I_obj + I_shad + eps)
    contrast = (obj_mean - shad_mean) / max(obj_mean + shad_mean, 1.0)
    contrast_score = float(np.clip((contrast + 0.1) / 0.55, 0.0, 1.0))

    # B. Seabed Drop: Degree to which shadow is darker than surrounding seabed
    drop = (ambient_mean - shad_mean) / max(ambient_mean, 1.0)
    drop_score = float(np.clip((drop + 0.1) / 0.45, 0.0, 1.0))

    # C. Acoustic Consistency: Percentage of shadow pixels significantly darker than seabed
    if best_shad is not None and best_shad.size > 0:
        shadow_mask = best_shad < (ambient_mean * 0.88)
        consistency_score = float(np.sum(shadow_mask)) / float(best_shad.size)
    else:
        consistency_score = 0.0

    # D. Edge Gradient: Steep acoustic drop between object highlight and shadow
    edge_diff = abs(obj_mean - shad_mean)
    edge_score = float(np.clip(edge_diff / 35.0, 0.0, 1.0))

    # 5. Composite Verification Score (0.0 to 1.0)
    shadow_score = round(
        0.35 * contrast_score +
        0.30 * drop_score +
        0.20 * consistency_score +
        0.15 * edge_score,
        4
    )

    # Status Determination based on threshold
    if shadow_score >= settings.SHADOW_SCORE_THRESHOLD:
        status = "PASSED"
        anomaly_status = "VERIFIED"
    elif shadow_score >= (settings.SHADOW_SCORE_THRESHOLD - 0.15):
        status = "NEEDS_REVIEW"
        anomaly_status = "NEEDS_REVIEW"
    else:
        status = "UNVERIFIED"
        anomaly_status = "NEEDS_REVIEW"

    # 6. Combined Confidence Calculation
    # Combined = (AI Confidence * w_ai) + (Shadow Score * w_shadow)
    # Never called "accuracy"
    w_ai = settings.SHADOW_WEIGHT_AI
    w_shadow = settings.SHADOW_WEIGHT_SHADOW
    combined_conf = round((ai_confidence * w_ai) + (shadow_score * w_shadow), 4)

    return {
        "score": shadow_score,
        "score_percent": round(shadow_score * 100.0, 1),
        "status": status,
        "anomaly_status": anomaly_status,
        "combined_confidence": combined_conf,
        "combined_confidence_percent": round(combined_conf * 100.0, 1),
        "metrics": {
            "contrast_score": round(contrast_score, 3),
            "drop_score": round(drop_score, 3),
            "consistency_score": round(consistency_score, 3),
            "edge_score": round(edge_score, 3),
            "object_mean_intensity": round(obj_mean, 1),
            "object_max_intensity": round(obj_max, 1),
            "shadow_mean_intensity": round(shad_mean, 1),
            "ambient_seabed_intensity": round(ambient_mean, 1)
        }
    }
