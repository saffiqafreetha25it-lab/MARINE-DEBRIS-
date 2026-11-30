"""
Sonar Image Validation Gatekeeper Module
Validates whether an input image matches physical characteristics of side-scan sonar.

NOTE: This is a prototype acoustic feature heuristic evaluating intensity distribution,
speckle noise profile, shadow/highlight contrast ratio, and chrominance consistency.
It acts as a gatekeeper to prevent executing AI detection models on non-sonar photos.
A dedicated deep-learning binary classifier can be integrated seamlessly in the future.
"""

import numpy as np
import cv2
from typing import Dict, Any
from backend.config import settings

class SonarValidationResult:
    def __init__(self, is_sonar: bool, score: float, metrics: Dict[str, Any], message: str = ""):
        self.is_sonar = is_sonar
        self.score = round(float(score), 2)
        self.metrics = metrics
        self.message = message

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_sonar_image": self.is_sonar,
            "sonar_validation_score": self.score,
            "metrics": self.metrics,
            "message": self.message
        }

def validate_sonar_image(img_bgr: np.ndarray, threshold: float = None) -> SonarValidationResult:
    """
    Analyzes multi-feature acoustic signatures:
    1. Chrominance / color dispersion (sonar is near-monochrome or single monotonic false-color)
    2. Acoustic speckle noise (Rayleigh backscatter variance-to-mean coefficient in seabed floor)
    3. Acoustic shadow & highlight contrast (distinct nadir/shadow occlusion + reverberation floor)
    4. Micro-texture / edge granularity (spatial gradient distribution)
    
    Returns SonarValidationResult.
    """
    if threshold is None:
        threshold = settings.SONAR_VALIDATION_THRESHOLD

    if img_bgr is None or img_bgr.size == 0:
        return SonarValidationResult(
            is_sonar=False,
            score=0.0,
            metrics={"error": "Image array is empty or corrupted"},
            message="Image is empty or could not be decoded."
        )

    h, w = img_bgr.shape[:2]
    if h < 32 or w < 32:
        return SonarValidationResult(
            is_sonar=False,
            score=0.0,
            metrics={"error": f"Image dimensions too small ({w}x{h}). Minimum required: 32x32"},
            message="Image resolution is too low to be a valid sonar scan."
        )

    # Ultra-fast path: Downscale large images to max 384px for validation calculations
    if max(h, w) > 384:
        scale = 384.0 / max(h, w)
        val_img = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    else:
        val_img = img_bgr

    gray = cv2.cvtColor(val_img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(val_img, cv2.COLOR_BGR2HSV)
    h_chan, s_chan, v_chan = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    sat_mean = float(np.mean(s_chan))
    b, g, r = cv2.split(val_img.astype(np.float32))
    chroma_diff = float(np.mean(np.abs(b - g) + np.abs(g - r) + np.abs(b - r)))

    # 1. Acoustic Palette / Color Dispersion Analysis
    # Side-scan sonar is physically a 1D scalar acoustic backscatter recording.
    # It is rendered either in grayscale or mapped to a single false-color palette:
    # (Amber/Copper/Gold, Oceanic Cyan/Blue, or Emerald/Green).
    # Natural optical photos contain diverse multi-color hues across the spectrum.
    if sat_mean < 35.0:
        # Grayscale / near-monochrome sonar
        color_score = 1.0
        palette_type = "Monochrome / Grayscale Sonar"
    else:
        # Check if color is concentrated in an acoustic false-color palette
        chroma_mask = (s_chan > 35) & (v_chan > 20)
        if np.sum(chroma_mask) < 100:
            color_score = 1.0
            palette_type = "Low-chroma Acoustic Scan"
        else:
            h_chroma = h_chan[chroma_mask]
            median_hue = float(np.median(h_chroma))
            diff = np.abs(h_chroma.astype(float) - median_hue)
            diff = np.minimum(diff, 180.0 - diff)
            tight_cluster = float(np.mean(diff <= 22.0))

            # Standard oceanographic side-scan acoustic palettes:
            # - Amber / Copper / Gold / Bronze / Sepia (Klein, EdgeTech): H in [2, 35]
            # - Oceanic Cyan / Blue (Hydrographic waterfalls): H in [80, 135]
            # - Emerald / Green: H in [35, 78]
            is_sonar_palette = (
                (2 <= median_hue <= 35) or
                (80 <= median_hue <= 135) or
                (35 <= median_hue <= 78)
            )

            pixels = val_img.reshape(-1, 3).astype(float)
            corr = np.corrcoef(pixels.T)
            mean_corr = float((corr[0,1] + corr[0,2] + corr[1,2]) / 3.0)

            if is_sonar_palette and tight_cluster >= 0.78 and mean_corr >= 0.35:
                color_score = min(1.0, tight_cluster)
                palette_type = f"False-Color Sonar Palette (median hue {median_hue:.0f}, cluster {tight_cluster*100:.0f}%)"
            else:
                color_score = 0.0
                palette_type = "Multi-color Optical Photograph"

    # Early rejection for multi-color natural photographs (selfies, cars, landscapes, etc.)
    if color_score == 0.0:
        metrics = {
            "chroma_diff": round(chroma_diff, 2),
            "saturation_mean": round(sat_mean, 2),
            "color_score": 0.0,
            "palette_type": palette_type,
            "threshold": threshold
        }
        return SonarValidationResult(
            is_sonar=False,
            score=0.0,
            metrics=metrics,
            message="Non-sonar optical photograph detected (multi-color chromatic dispersion)."
        )

    # 2. Acoustic Speckle / Rayleigh Backscatter Variation
    mid_mask = (gray >= 15) & (gray <= 220)
    mid_pixels = gray[mid_mask]
    if len(mid_pixels) > 500:
        mean_val = float(np.mean(mid_pixels))
        std_val = float(np.std(mid_pixels))
        cv_val = std_val / (mean_val + 1e-5)

        if 0.15 <= cv_val <= 0.85:
            speckle_score = 1.0 - abs(cv_val - 0.45) * 1.2
        elif cv_val < 0.15:
            speckle_score = max(0.0, cv_val / 0.15 * 0.5)
        else:
            speckle_score = max(0.0, 1.0 - (cv_val - 0.85) * 2.0)
    else:
        cv_val = 0.0
        speckle_score = 0.2
    speckle_score = max(0.0, min(1.0, float(speckle_score)))

    # 3. Acoustic Shadow & Highlight Contrast Ratio
    shadow_ratio = float(np.mean(gray < 25))
    highlight_ratio = float(np.mean(gray > 220))
    reverb_ratio = float(np.mean((gray >= 25) & (gray <= 220)))

    if 0.02 <= shadow_ratio <= 0.65:
        shadow_score = 1.0 - abs(shadow_ratio - 0.25) * 1.3
    elif shadow_ratio < 0.02:
        shadow_score = max(0.0, shadow_ratio / 0.02 * 0.5)
    else:
        shadow_score = max(0.0, 1.0 - (shadow_ratio - 0.65) * 2.0)
    shadow_score = max(0.0, min(1.0, float(shadow_score)))

    # Reject text documents / presentation slides / white diagrams with dominant white and near-zero acoustic shadow
    if highlight_ratio > 0.65 and shadow_ratio < 0.05:
        metrics = {
            "chroma_diff": round(chroma_diff, 2),
            "saturation_mean": round(sat_mean, 2),
            "shadow_ratio": round(shadow_ratio, 3),
            "highlight_ratio": round(highlight_ratio, 3),
            "color_score": round(color_score, 2),
            "speckle_score": round(speckle_score, 2),
            "shadow_score": 0.0,
            "texture_score": 0.0,
            "palette_type": palette_type,
            "threshold": threshold
        }
        return SonarValidationResult(
            is_sonar=False,
            score=0.15,
            metrics=metrics,
            message="Document, diagram, or presentation slide detected (dominant white background without acoustic shadow)."
        )

    # 4. Micro-Texture / Spatial Dispersion
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    if 15.0 <= lap_var <= 4500.0:
        texture_score = 0.85
    elif lap_var < 15.0:
        texture_score = max(0.0, lap_var / 15.0 * 0.5)
    else:
        texture_score = 0.75
    texture_score = max(0.0, min(1.0, float(texture_score)))

    # Final Combined Scoring
    total_score = (
        0.35 * color_score +
        0.25 * speckle_score +
        0.25 * shadow_score +
        0.15 * texture_score
    )
    total_score = max(0.0, min(1.0, round(float(total_score), 2)))
    is_sonar = total_score >= threshold

    if is_sonar:
        reason = f"Acoustic side-scan characteristics confirmed ({palette_type})."
    else:
        reason = f"Image texture and acoustic contrast profile do not match side-scan sonar data ({palette_type})."

    metrics = {
        "chroma_diff": round(chroma_diff, 2),
        "saturation_mean": round(sat_mean, 2),
        "speckle_coef_var": round(cv_val, 3),
        "shadow_ratio": round(shadow_ratio, 3),
        "highlight_ratio": round(highlight_ratio, 3),
        "reverb_ratio": round(reverb_ratio, 3),
        "laplacian_variance": round(lap_var, 1),
        "color_score": round(color_score, 2),
        "speckle_score": round(speckle_score, 2),
        "shadow_score": round(shadow_score, 2),
        "texture_score": round(texture_score, 2),
        "palette_type": palette_type,
        "threshold": threshold
    }

    return SonarValidationResult(is_sonar=is_sonar, score=total_score, metrics=metrics, message=reason)
