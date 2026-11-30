from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class DetectionBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    width: float
    height: float

class DetectionItem(BaseModel):
    id: Optional[str] = None
    type: str = Field(description="Detected object class name (e.g., shipwreck, crab_pot, submarine_pipeline, ghost_net, mine_cylinder)")
    label: Optional[str] = None
    confidence: float = Field(description="AI confidence ratio between 0.0 and 1.0")
    confidence_percent: Optional[float] = Field(default=None, description="AI confidence percentage e.g. 87.0")
    x1: float
    y1: float
    x2: float
    y2: float
    box: Optional[DetectionBox] = None
    class_id: Optional[int] = None
    center: Optional[Dict[str, float]] = None
    area_px: Optional[float] = None
    
    # Shadow Validation attributes
    shadow_validation_enabled: bool = False
    shadow_score: Optional[float] = Field(default=None, description="Physical acoustic shadow verification score (0.0 to 1.0)")
    shadow_score_percent: Optional[float] = Field(default=None, description="Shadow score percentage e.g. 82.0")
    combined_confidence: Optional[float] = Field(default=None, description="Weighted combination of AI confidence and shadow score")
    combined_confidence_percent: Optional[float] = Field(default=None, description="Combined confidence percentage e.g. 85.0")
    shadow_status: Optional[str] = Field(default=None, description="'PASSED', 'NEEDS_REVIEW', 'UNVERIFIED', or 'OFF'")
    anomaly_status: Optional[str] = Field(default="VERIFIED", description="'VERIFIED', 'NEEDS_REVIEW', 'UNKNOWN_ANOMALY', or 'NO_KNOWN_TARGET'")
    shadow_metrics: Optional[Dict[str, Any]] = None

class DetectionResponse(BaseModel):
    filename: str
    image_width: int
    image_height: int
    is_sonar_image: bool = True
    sonar_validation_score: float
    status: str = Field(description="'VALID_SONAR' or 'VALID_SONAR_NO_TARGET'")
    ai_model_executed: bool = True
    detection_count: int
    known_target_count: int
    unknown_anomaly_count: int
    verified_count: int = 0
    needs_review_count: int = 0
    shadow_validation_enabled: bool = False
    detections: List[DetectionItem]
    annotated_image: Optional[str] = Field(default=None, description="Base64 Data URL of annotated image with tactical bounding boxes")
    enhanced_image: Optional[str] = Field(default=None, description="Base64 Data URL of contrast-enhanced acoustic image")
    cutout_image: Optional[str] = Field(default=None, description="Base64 Data URL of primary target cutout")
    geolocation: Dict[str, Any] = Field(default_factory=lambda: {"available": False, "message": "Geolocation unavailable"})
    speed: Optional[Dict[str, float]] = None
    report_data: Optional[Dict[str, Any]] = None

class NonSonarErrorResponse(BaseModel):
    status: str = "Invalid Sonar Image"
    error_type: str = "NON_SONAR_IMAGE"
    message: str = "Please upload a valid side-scan sonar image."
    is_sonar_image: bool = False
    sonar_validation_score: float
    ai_model_executed: bool = False
    detections: List[Any] = []
    details: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    status: str = Field(description="'ok' when model loaded, 'degraded' otherwise")
    backend: str = "running"
    model: str = Field(description="'loaded' or 'not_loaded'")
    error: Optional[str] = None

class ModelInfoResponse(BaseModel):
    model_name: str = "Marine Detector"
    model_file: str = "marine_detector.pt"
    status: str = Field(description="'loaded' or 'not_loaded'")
    task: str = "detect"
    classes: Optional[Dict[int, str]] = None
    class_names: Optional[List[str]] = None
    confidence_threshold: Optional[float] = None
    error: Optional[str] = None
