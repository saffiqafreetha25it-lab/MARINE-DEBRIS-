/**
 * Sonar Processing Pipeline & Inspection Modal
 * Handles interactive 3-step sonar pipeline and modal zoom inspection
 */

class SonarPipeline {
  constructor() {
    this.activeStage = 3; // AI Detection by default
    this.activeCutoutUrl = "assets/sonar_cutout_md023.png";

    this.titles = {
      1: "Step 1: Original Sonar Image (Raw Acoustic Waterfall)",
      2: "Step 2: Denoised & Normalised Acoustic Array",
      3: "Step 3: Autonomous Acoustic AI Detection & Bounding Boxes"
    };

    this.descriptions = {
      1: "Raw uncompressed side-scan sonar backscatter telemetry. Shows towfish nadir dead zone and slant-range acoustic reflection with raw speckle noise.",
      2: "Processed via Bilateral Edge-Preserving Despeckling and Contrast-Limited Adaptive Histogram Equalization (CLAHE). Normalizes signal across bathymetric depths.",
      3: "Deep neural network feature extraction using Autonomous Marine Classifier trained on subsea debris annotations. Localized acoustic targets with tactical bounding boxes."
    };

    this.images = {
      1: "assets/sonar_raw.png",
      2: "assets/sonar_enhanced.png",
      3: "assets/sonar_detection.png"
    };

    this.init();
  }

  init() {
    this.attachEventListeners();
  }

  attachEventListeners() {
    // Stage card click handlers
    document.querySelectorAll(".sonar-stage-card").forEach((card) => {
      card.addEventListener("click", () => {
        const stageNum = parseInt(card.getAttribute("data-stage"), 10);
        this.selectStage(stageNum);
        this.openInspectionModal(stageNum);
      });
    });

    // Close modal handlers
    document.getElementById("close-sonar-modal")?.addEventListener("click", () => {
      this.closeModal();
    });

    // Modal background click
    document.getElementById("sonar-modal")?.addEventListener("click", (e) => {
      if (e.target.id === "sonar-modal") {
        this.closeModal();
      }
    });

    // ESC key closes modal
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        this.closeModal();
      }
    });

    // Cutout Image zoom/download button
    document.getElementById("download-cutout-btn")?.addEventListener("click", () => {
      this.downloadCutout();
    });
    document.querySelector(".download-cutout-action")?.addEventListener("click", () => {
      this.downloadCutout();
    });
  }

  selectStage(stageNum) {
    this.activeStage = stageNum;
    document.querySelectorAll(".sonar-stage-card").forEach((card) => {
      const num = parseInt(card.getAttribute("data-stage"), 10);
      if (num === stageNum) {
        card.classList.add("ring-2", "ring-blue-500", "shadow-md");
      } else {
        card.classList.remove("ring-2", "ring-blue-500", "shadow-md");
      }
    });
  }

  openInspectionModal(stageNum) {
    const modal = document.getElementById("sonar-modal");
    if (!modal) return;

    document.getElementById("modal-title").textContent = this.titles[stageNum];
    document.getElementById("modal-desc").textContent = this.descriptions[stageNum];
    document.getElementById("modal-img").src = this.images[stageNum];

    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }

  closeModal() {
    const modal = document.getElementById("sonar-modal");
    if (!modal) return;
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  }

  downloadCutout() {
    const link = document.createElement("a");
    link.href = this.activeCutoutUrl;
    link.download = "NOAA_Sonar_Debris_Cutout.png";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  /**
   * Dynamically replace the 3-step Sonar Image Analysis Workflow
   * with the user's uploaded scan and its generated pipeline stages.
   */
  updatePipelineImages(stage1Url, stage2Url, stage3Url, meta = {}) {
    this.images[1] = stage1Url;
    this.images[2] = stage2Url;
    this.images[3] = stage3Url;

    if (meta.cutoutUrl) {
      this.activeCutoutUrl = meta.cutoutUrl;
    }

    if (meta.name) {
      this.descriptions[1] = `Raw uploaded sonar scan: ${meta.name}. Direct acoustic stream ingested for AI pipeline processing.`;
      this.descriptions[2] = `Bilateral edge-preserving filter and CLAHE contrast enhancement applied to uploaded scan ${meta.name}. Normalizes acoustic backscatter and highlights target geometries.`;
      this.descriptions[3] = `Autonomous Acoustic AI detection on uploaded scan: Identified ${meta.id || "Target"} (${meta.type || "Debris"} - ${meta.conf || 94}% confidence).`;
    }

    // Update Stage 1 in DOM across all views
    document.querySelectorAll(".sonar-stage-1-img, #sonar-stage-1-img").forEach(el => el.src = stage1Url);
    document.querySelectorAll(".sonar-stage-1-desc, #sonar-stage-1-desc").forEach(el => {
      if (meta.name) el.textContent = `Raw: ${meta.name.slice(0, 24)}`;
    });

    // Update Stage 2 in DOM across all views
    document.querySelectorAll(".sonar-stage-2-img, #sonar-stage-2-img").forEach(el => el.src = stage2Url);
    document.querySelectorAll(".sonar-stage-2-desc, #sonar-stage-2-desc").forEach(el => {
      el.textContent = "Denoised + CLAHE Target";
    });

    // Update Stage 3 in DOM across all views
    document.querySelectorAll(".sonar-stage-3-img, #sonar-stage-3-img").forEach(el => el.src = stage3Url);
    document.querySelectorAll(".sonar-stage-3-desc, #sonar-stage-3-desc").forEach(el => {
      if (meta.type) el.textContent = `Detected: ${meta.type} (${meta.conf}%)`;
    });

    // Update upload active badge across views
    document.querySelectorAll(".workflow-upload-badge, #workflow-upload-badge").forEach(badge => {
      badge.classList.remove("hidden");
    });
    document.querySelectorAll(".workflow-upload-name, #workflow-upload-name").forEach(badgeName => {
      if (meta.name) badgeName.textContent = `Uploaded Scan: ${meta.name.slice(0, 18)}`;
    });

    // Update cutout card in view-sonar-data if present
    const cutoutImg = document.getElementById("sonar-workflow-cutout-img");
    if (cutoutImg) {
      cutoutImg.src = meta.cutoutUrl || stage3Url;
    }
    const cutoutTitle = document.getElementById("cutout-workflow-title");
    if (cutoutTitle && meta.id) {
      cutoutTitle.textContent = `Sonar Cutout (Target ${meta.id}: ${meta.type || "Debris"})`;
    }

    // Trigger subtle animation to draw eye to replaced cards
    document.querySelectorAll(".sonar-stage-card").forEach((card) => {
      card.classList.add("ring-2", "ring-emerald-400");
      setTimeout(() => card.classList.remove("ring-2", "ring-emerald-400"), 1800);
    });
  }
}
