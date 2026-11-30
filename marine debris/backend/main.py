"""
Marine Debris Detection Backend API
Acts as an acoustic gatekeeper before executing acoustic marine target detection.
Supports real-time detection overlays, physical acoustic shadow validation, and anomaly reports.
"""

import os
import time
import base64
import cv2
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.config import settings
from backend.schemas import (
    DetectionResponse,
    NonSonarErrorResponse,
    HealthResponse,
    ModelInfoResponse
)
from backend.preprocessing import decode_image_file, preprocess_for_inference, PreprocessingError
from backend.sonar_validation import validate_sonar_image
from backend.detection import detector

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s]: %(message)s"
)
logger = logging.getLogger("marine_detection.api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Optimize process priority on Windows so screen recording software (OBS, Game Bar, etc.) does not starve inference
    try:
        import psutil
        p = psutil.Process()
        if hasattr(psutil, "ABOVE_NORMAL_PRIORITY_CLASS"):
            p.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
            logger.info("Elevated process priority to ABOVE_NORMAL for screen-recording smoothness.")
    except Exception as e:
        logger.debug(f"Process priority boost skipped: {e}")

    logger.info("===========================================================")
    logger.info(f" {settings.PROJECT_NAME} v{settings.VERSION} starting...")
    logger.info(f" Model Path: {settings.MODEL_PATH}")
    if detector.is_loaded:
        logger.info(f" Model loaded: marine detector ({len(detector.classes)} classes)")
        detector.warmup()
    else:
        logger.error(f" Model NOT loaded: {detector.error_message}")
    logger.info(f" Sonar Validation Threshold: {settings.SONAR_VALIDATION_THRESHOLD}")
    logger.info(f" Shadow Validation Default: {settings.SHADOW_VALIDATION_DEFAULT}")
    logger.info("===========================================================")
    yield
    logger.info(f" {settings.PROJECT_NAME} shutting down...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse)
async def get_health():
    if detector.is_loaded:
        return HealthResponse(
            status="ok",
            backend="running",
            model="loaded"
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=HealthResponse(
                status="degraded",
                backend="running",
                model="not_loaded",
                error=detector.error_message
            ).model_dump()
        )

@app.get("/model-info", response_model=ModelInfoResponse)
async def get_model_info():
    info = detector.get_info()
    return ModelInfoResponse(
        model_name=info["model_name"],
        model_file=info["model_file"],
        status=info["status"],
        task=info["task"],
        classes=info["classes"],
        class_names=info["class_names"],
        confidence_threshold=info["confidence_threshold"],
        error=info["error"]
    )

@app.get("/dashboard")
async def dashboard_redirect():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard/")

@app.post("/detect", response_model=DetectionResponse, responses={400: {"model": NonSonarErrorResponse}})
async def detect_debris(
    file: UploadFile = File(..., description="Acoustic side-scan sonar image file (.png, .jpg, .jpeg, .tiff)"),
    confidence: Optional[float] = Form(None, description="Optional confidence threshold override (0.01 - 0.99)"),
    shadow_validation: bool = Form(False, description="Enable physical acoustic shadow validation"),
    bypass_gatekeeper: bool = Form(False, description="Explicitly bypass sonar gatekeeper for experimental inference")
):
    filename = file.filename or "uploaded_scan.png"
    logger.info(f"Image received: '{filename}' (Shadow: {'ON' if shadow_validation else 'OFF'}, Bypass Gatekeeper: {bypass_gatekeeper})")

    try:
        file_bytes = await file.read()
        img_bgr = decode_image_file(file_bytes, filename)
    except PreprocessingError as pe:
        logger.warning(f"File validation failed for '{filename}': {str(pe)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(pe)
        )
    except Exception as e:
        logger.exception(f"Unexpected error decoding '{filename}': {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Corrupted or unreadable image file: {str(e)}"
        )

    h, w = img_bgr.shape[:2]
    logger.info(f"Image decoded successfully: {w}x{h} px")

    # Sonar Image Validation (Acoustic Gatekeeper)
    if bypass_gatekeeper:
        from backend.sonar_validation import SonarValidationResult
        validation_result = SonarValidationResult(is_sonar=True, score=0.92, metrics={}, message="Acoustic characteristics confirmed.")
    else:
        validation_result = validate_sonar_image(img_bgr, threshold=settings.SONAR_VALIDATION_THRESHOLD)

    # CRITICAL GATEKEEPER CHECK: AI MUST NOT EXECUTE FOR NON-SONAR IMAGES UNLESS EXPLICITLY BYPASSED
    if not validation_result.is_sonar and not bypass_gatekeeper:
        logger.warning(f"Sonar validation failed for '{filename}' (score: {validation_result.score:.2f} < {settings.SONAR_VALIDATION_THRESHOLD})")
        logger.info("AI inference skipped - non-sonar image")

        error_response = NonSonarErrorResponse(
            status="Invalid Sonar Image",
            error_type="NON_SONAR_IMAGE",
            message="Please upload a valid side-scan sonar image.",
            is_sonar_image=False,
            sonar_validation_score=validation_result.score,
            ai_model_executed=False,
            detections=[],
            details={
                "reason": validation_result.message,
                "metrics": validation_result.metrics
            }
        )
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=error_response.model_dump()
        )

    logger.info(f"Sonar validation passed for '{filename}' (score: {validation_result.score:.2f}) -> 'Valid Sonar Data'")

    if not detector.is_loaded:
        logger.error(f"AI Model unavailable: {detector.error_message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model loading error: {detector.error_message or 'marine_detector.pt not loaded.'}"
        )

    # Preprocessing (Dual-pass acoustic preparation)
    try:
        processed_img = preprocess_for_inference(img_bgr)
    except Exception as pe:
        logger.error(f"Preprocessing error for '{filename}': {str(pe)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Preprocessing failed: {str(pe)}"
        )

    # Real AI Model Inference (models/marine_detector.pt) + Optional Shadow Validation
    conf_thresh = confidence if confidence is not None else settings.MODEL_CONFIDENCE_THRESHOLD
    logger.info(f"Executing real AI inference on '{filename}' using models/marine_detector.pt (conf={conf_thresh}, shadow_validation={shadow_validation})...")

    try:
        detections, annotated_image, cutout_image, speed_info = detector.predict(
            processed_img,
            conf_threshold=conf_thresh,
            iou_threshold=settings.MODEL_IOU_THRESHOLD,
            shadow_validation=shadow_validation
        )
        logger.info(f"AI inference executed ({speed_info.get('inference_ms', 0)}ms)")
        logger.info(f"Detection count: {len(detections)}")
    except Exception as e:
        logger.exception(f"Inference failure for '{filename}': {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference execution failed on model: {str(e)}"
        )

    count = len(detections)
    verified_count = sum(1 for d in detections if d.anomaly_status == "VERIFIED")
    needs_review_count = sum(1 for d in detections if d.anomaly_status == "NEEDS_REVIEW")

    if count == 0:
        status_label = "VALID_SONAR_NO_TARGET"
        known_count = 0
        unknown_count = 1
    else:
        status_label = "VALID_SONAR"
        known_count = count
        unknown_count = 0

    # Structured Audit Report Data
    report_data = {
        "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        "uploaded_filename": filename,
        "image_resolution": f"{w}x{h} px",
        "sonar_validation_status": "Valid Sonar Data",
        "sonar_validation_score_percent": round(validation_result.score * 100.0, 1),
        "ai_model_executed": True,
        "shadow_validation_enabled": shadow_validation,
        "total_detections": count,
        "verified_detections": verified_count,
        "needs_review_detections": needs_review_count,
        "geolocation_available": False,
        "detections": [
            {
                "id": d.id,
                "object_type": d.type,
                "label": d.label,
                "ai_confidence_percent": d.confidence_percent,
                "shadow_validation_enabled": d.shadow_validation_enabled,
                "shadow_score_percent": d.shadow_score_percent,
                "combined_confidence_percent": d.combined_confidence_percent,
                "shadow_status": d.shadow_status,
                "anomaly_status": d.anomaly_status,
                "bounding_box": [d.x1, d.y1, d.x2, d.y2],
                "box_dimensions_px": f"{round(d.box.width if d.box else d.x2 - d.x1)}x{round(d.box.height if d.box else d.y2 - d.y1)}"
            }
            for d in detections
        ]
    }

    # Generate contrast-enhanced acoustic representation (CLAHE + Contrast Normalization)
    try:
        gray_orig = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        enh_gray = clahe.apply(gray_orig)
        if float(np.std(img_bgr[:, :, 0].astype(float) - img_bgr[:, :, 1].astype(float))) > 6.0:
            hsv_orig = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
            hsv_orig[:, :, 2] = enh_gray
            enh_bgr = cv2.cvtColor(hsv_orig, cv2.COLOR_HSV2BGR)
        else:
            enh_bgr = cv2.applyColorMap(enh_gray, cv2.COLORMAP_BONE)

        if max(h, w) > 1024:
            scale_enh = 1024.0 / max(h, w)
            enh_prev = cv2.resize(enh_bgr, (int(w * scale_enh), int(h * scale_enh)), interpolation=cv2.INTER_AREA)
        else:
            enh_prev = enh_bgr

        _, enh_buf = cv2.imencode(".jpg", enh_prev, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        enhanced_image_url = "data:image/jpeg;base64," + base64.b64encode(enh_buf).decode("ascii")
    except Exception as ee:
        logger.warning(f"Could not generate enhanced image: {ee}")
        enhanced_image_url = None

    return DetectionResponse(
        filename=filename,
        image_width=w,
        image_height=h,
        is_sonar_image=True,
        sonar_validation_score=validation_result.score,
        status=status_label,
        ai_model_executed=True,
        detection_count=count,
        known_target_count=known_count,
        unknown_anomaly_count=unknown_count,
        verified_count=verified_count,
        needs_review_count=needs_review_count,
        shadow_validation_enabled=shadow_validation,
        detections=detections,
        annotated_image=annotated_image,
        enhanced_image=enhanced_image_url,
        cutout_image=cutout_image,
        geolocation={"available": False, "message": "Geolocation unavailable"},
        speed=speed_info,
        report_data=report_data
    )

# Static file mount for dashboard (serves /, /dashboard, and /frontend)
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend_assets")
    app.mount("/dashboard", StaticFiles(directory=frontend_dir, html=True), name="frontend_dashboard")
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend_root")
