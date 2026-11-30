import os
import cv2
import numpy as np

os.makedirs("assets", exist_ok=True)

def generate_waterfall_sonar(width=640, height=400):
    """
    Generates a realistic side-scan sonar acoustic waterfall image:
    - Central dark nadir column (water column under the towfish)
    - Slant-range acoustic backscatter on left and right ports
    - Seabed sand ripples and acoustic texture
    - Acoustic highlight and shadow of a submerged fishing net/debris
    """
    np.random.seed(42)
    img = np.zeros((height, width), dtype=np.float32)
    
    # Baseline acoustic reverberation gradient (stronger near seabed contact, dropping with slant range)
    center_x = width // 2
    nadir_width = 36
    
    for x in range(width):
        dist = abs(x - center_x)
        if dist < nadir_width:
            # Water column - low acoustic return with faint noise
            img[:, x] = np.random.normal(12, 4, height)
        else:
            # Seabed backscatter with 1/r transmission loss curve
            dist_factor = np.exp(- (dist - nadir_width) / (width * 0.45))
            base_val = 65 + 110 * dist_factor
            # Speckle noise
            noise = np.random.rayleigh(scale=18, size=height)
            img[:, x] = base_val + noise
            
    # Add horizontal scan lines characteristic of side-scan sonar swath
    for y in range(0, height, 4):
        img[y:y+2, :] *= 0.88

    # Add seabed ripple patterns (acoustically modulated ripples)
    y_coords, x_coords = np.indices((height, width))
    ripples = np.sin(x_coords * 0.08 + np.sin(y_coords * 0.03) * 3) * 12
    img += ripples

    # Add acoustic targets:
    # Target 1: MD-023 Fishing Net (tangled high-reflectivity acoustic highlight + prominent acoustic shadow behind it)
    tx, ty = int(width * 0.52), int(height * 0.48)
    # Bright highlight (specular acoustic reflection of dense tangled net & leadline)
    cv2.ellipse(img, (tx, ty), (24, 14), 25, 0, 360, 245, -1)
    # Acoustic shadow (dark zone behind target cast away from nadir)
    shadow_x = tx + 35
    cv2.ellipse(img, (shadow_x, ty + 4), (32, 16), 15, 0, 360, 8, -1)

    # Target 2: MD-021 Metal Object (bright corner reflector)
    t2x, t2y = int(width * 0.68), int(height * 0.28)
    cv2.rectangle(img, (t2x, t2y), (t2x + 18, t2y + 16), 250, -1)
    cv2.rectangle(img, (t2x + 22, t2y + 1), (t2x + 48, t2y + 18), 6, -1)

    # Target 3: MD-020 Submerged container fragment / debris
    t3x, t3y = int(width * 0.72), int(height * 0.70)
    cv2.ellipse(img, (t3x, t3y), (16, 12), -20, 0, 360, 210, -1)
    cv2.ellipse(img, (t3x + 26, t3y), (25, 14), -10, 0, 360, 10, -1)

    # Blur slightly to model acoustic beam spread and transducer response
    img = cv2.GaussianBlur(img, (3, 3), 0)
    img = np.clip(img, 0, 255).astype(np.uint8)
    
    # Apply side-scan sonar colormap
    colormap_sonar = cv2.applyColorMap(img, cv2.COLORMAP_BONE)
    return colormap_sonar

def generate_enhanced_sonar(sonar_img):
    """
    Step 2: Denoised + Normalised Target
    - Despeckling filter
    - Contrast Limited Adaptive Histogram Equalization (CLAHE)
    - Cyan-tinted normalization grid
    """
    gray = cv2.cvtColor(sonar_img, cv2.COLOR_BGR2GRAY)
    
    # Bilateral filter to reduce speckle while keeping crisp acoustic edge boundaries
    denoised = cv2.bilateralFilter(gray, 9, 75, 75)
    
    # CLAHE for dynamic range expansion across bathymetric depths
    clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    # Transform into specialized oceanic cyan/indigo normalized preview matching the UI
    h, w = enhanced.shape
    enhanced_bgr = np.zeros((h, w, 3), dtype=np.uint8)
    enhanced_bgr[:, :, 0] = np.clip(enhanced * 0.85 + 25, 0, 255).astype(np.uint8) # Blue
    enhanced_bgr[:, :, 1] = np.clip(enhanced * 0.65 + 15, 0, 255).astype(np.uint8) # Green
    enhanced_bgr[:, :, 2] = np.clip(enhanced * 0.35 + 5, 0, 255).astype(np.uint8)  # Red
    
    # Add subtle analysis reticle/grid
    for y in range(0, h, 28):
        enhanced_bgr[y:y+1, :, :] = np.clip(enhanced_bgr[y:y+1, :, :].astype(int) + 20, 0, 255)
    for x in range(0, w, 35):
        enhanced_bgr[:, x:x+1, :] = np.clip(enhanced_bgr[:, x:x+1, :].astype(int) + 20, 0, 255)

    # Target emphasis box around MD-023 target
    tx, ty = int(w * 0.52), int(h * 0.48)
    cv2.rectangle(enhanced_bgr, (tx - 35, ty - 25), (tx + 75, ty + 25), (0, 180, 255), 1, cv2.LINE_AA)
    
    return enhanced_bgr

def generate_ai_detection_sonar(enhanced_img):
    """
    Step 3: AI Detection Result (YOLO + Confidence Scores)
    Overlay styled bounding boxes for MD-023, MD-021, MD-020 matching the exact mockup
    """
    detection_bgr = enhanced_img.copy()
    h, w, _ = detection_bgr.shape
    
    # Darken background slightly to accentuate bounding boxes
    detection_bgr = (detection_bgr * 0.45).astype(np.uint8)
    
    # 1. MD-023 Fishing Net (Priority - Red/Pink Box)
    tx, ty = int(w * 0.52), int(h * 0.48)
    bx1, by1, bx2, by2 = tx - 35, ty - 25, tx + 75, ty + 25
    # Red box
    cv2.rectangle(detection_bgr, (bx1, by1), (bx2, by2), (70, 70, 255), 2, cv2.LINE_AA)
    # Red label badge on top
    cv2.rectangle(detection_bgr, (bx1, by1 - 18), (bx1 + 64, by1), (70, 70, 255), -1)
    cv2.putText(detection_bgr, "MD-023", (bx1 + 4, by1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

    # 2. MD-021 Metal Object (Blue Box)
    t2x, t2y = int(w * 0.68), int(h * 0.28)
    b2x1, b2y1, b2x2, b2y2 = t2x - 10, t2y - 10, t2x + 75, t2y + 35
    cv2.rectangle(detection_bgr, (b2x1, b2y1), (b2x2, b2y2), (255, 140, 40), 2, cv2.LINE_AA)
    cv2.rectangle(detection_bgr, (b2x1, b2y1 - 18), (b2x1 + 64, b2y1), (255, 140, 40), -1)
    cv2.putText(detection_bgr, "MD-021", (b2x1 + 4, b2y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

    # 3. MD-020 Unknown (Orange Box)
    t3x, t3y = int(w * 0.72), int(h * 0.70)
    b3x1, b3y1, b3x2, b3y2 = t3x - 15, t3y - 15, t3x + 65, t3y + 30
    cv2.rectangle(detection_bgr, (b3x1, b3y1), (b3x2, b3y2), (30, 180, 255), 2, cv2.LINE_AA)
    cv2.rectangle(detection_bgr, (b3x1, b3y1 - 18), (b3x1 + 64, b3y1), (30, 180, 255), -1)
    cv2.putText(detection_bgr, "MD-020", (b3x1 + 4, b3y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

    return detection_bgr

def generate_cutout_sonar(width=340, height=210):
    """
    Generates the high-res 500 kHz sonar cutout for the Detection Details card
    Shows MD-023 target with acoustic shadow, swirl pattern, red bounding box, and text
    """
    np.random.seed(101)
    img = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Acoustic dark background with subtle texture
    noise = np.random.normal(20, 6, (height, width)).clip(0, 255).astype(np.uint8)
    img[:, :, 0] = noise + 10
    img[:, :, 1] = noise + 12
    img[:, :, 2] = noise + 18
    
    # Faint scanlines
    for y in range(0, height, 3):
        img[y:y+1, :, :] = (img[y:y+1, :, :] * 0.85).astype(np.uint8)
        
    # Central fishing net debris acoustic reflection:
    # Tangled netting creates a distinct swirling fibrous acoustic signature
    cx, cy = width // 2, height // 2 - 8
    
    # Acoustic shadow behind the net
    cv2.ellipse(img, (cx + 38, cy + 8), (44, 22), 15, 0, 360, (5, 5, 10), -1)
    
    # Tangled fishing net acoustic highlight
    for r in range(4, 28, 4):
        angle_offset = r * 15
        cv2.ellipse(img, (cx, cy), (r, int(r*0.65)), angle_offset, 0, 290, (180, 180, 195), 2, cv2.LINE_AA)
    
    # Central acoustic core
    cv2.circle(img, (cx, cy), 6, (235, 235, 245), -1)
    
    # Red bounding box around target exactly as in mockup
    bx1, by1, bx2, by2 = cx - 55, cy - 35, cx + 70, cy + 40
    cv2.rectangle(img, (bx1, by1), (bx2, by2), (60, 60, 240), 2, cv2.LINE_AA)
    
    # MD-023 pill badge on top of box
    cv2.rectangle(img, (bx1 + 10, by1 - 12), (bx1 + 60, by1 + 2), (60, 60, 240), -1)
    cv2.putText(img, "MD-023", (bx1 + 14, by1 - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    
    # Corner label: "500 kHz sonar cutout"
    cv2.putText(img, "500 kHz sonar cutout", (width - 152, height - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (140, 140, 160), 1, cv2.LINE_AA)
    
    return img

print("Generating sonar assets...")
raw_sonar = generate_waterfall_sonar(600, 380)
cv2.imwrite("assets/sonar_raw.png", raw_sonar)

enhanced_sonar = generate_enhanced_sonar(raw_sonar)
cv2.imwrite("assets/sonar_enhanced.png", enhanced_sonar)

ai_sonar = generate_ai_detection_sonar(enhanced_sonar)
cv2.imwrite("assets/sonar_detection.png", ai_sonar)

cutout_sonar = generate_cutout_sonar(340, 210)
cv2.imwrite("assets/sonar_cutout_md023.png", cutout_sonar)

print("Generated all sonar assets successfully in ./assets/!")
