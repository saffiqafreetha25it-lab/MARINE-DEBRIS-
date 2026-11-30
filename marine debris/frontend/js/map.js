/**
 * Bathymetric Oceanographic Map Module
 * Renders NOAA Sector 4B bathymetric contours, vessel survey path, and interactive debris targets
 * Fully scoped for both Dashboard Overview and Full-Page Geo Map
 */

class BathymetricMap {
  constructor(containerId, options = {}) {
    this.containerId = containerId;
    this.container = document.getElementById(containerId);
    this.options = options;
    this.zoom = 1.0;
    this.pan = { x: 0, y: 0 };
    this.isDragging = false;
    this.startDrag = { x: 0, y: 0 };
    this.selectedId = options.initialId || "MD-023";
    this.onSelectCallback = options.onSelect || null;
    this.onViewDetailsCallback = options.onViewDetails || null;
    
    this.init();
  }

  init() {
    if (!this.container) return;
    this.render();
    this.attachEventListeners();
  }

  render() {
    const isFull = this.options.isFullMap;
    const heightClass = isFull ? "h-[520px]" : "h-full min-h-[410px]";
    const uniqueGradId = `oceanGradient_${this.containerId}`;
    const uniqueGridId = `gridPattern_${this.containerId}`;
    const uniqueGlowId = `glowRed_${this.containerId}`;

    this.container.innerHTML = `
      <div class="relative w-full ${heightClass} overflow-hidden bg-[#eaf4fb] select-none rounded-b-xl">
        <!-- SVG Bathymetric Canvas -->
        <svg class="bathy-svg w-full h-full cursor-grab active:cursor-grabbing" viewBox="0 0 800 500" preserveAspectRatio="xMidYMid slice">
          <defs>
            <!-- Ocean Depth Gradient -->
            <linearGradient id="${uniqueGradId}" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#ebf6fc" />
              <stop offset="50%" stop-color="#d9edf8" />
              <stop offset="100%" stop-color="#cbe5f6" />
            </linearGradient>
            
            <filter id="${uniqueGlowId}" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>

            <pattern id="${uniqueGridId}" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#7ebae2" stroke-width="0.3" stroke-dasharray="2,3" opacity="0.35"/>
            </pattern>
          </defs>

          <!-- Background oceanic tint -->
          <rect width="100%" height="100%" fill="url(#${uniqueGradId})" />
          <rect width="100%" height="100%" fill="url(#${uniqueGridId})" />

          <!-- Dynamic Panning/Zooming Group -->
          <g class="map-world-group" transform="translate(0, 0) scale(1)">
            <!-- Bathymetric Isobaths (Depth Contours) -->
            <g class="isobaths" opacity="0.85">
              <!-- 10m contour -->
              <path d="M -50,130 C 180,90 380,180 850,140" fill="none" stroke="#8ec8e8" stroke-width="1.4" />
              <text x="160" y="115" fill="#589bbd" font-size="9" font-family="monospace" font-weight="600">10m</text>

              <!-- 15m contour -->
              <path d="M -50,260 C 220,200 440,320 850,270" fill="none" stroke="#7bbfe4" stroke-width="1.6" />
              <text x="430" y="275" fill="#589bbd" font-size="9" font-family="monospace" font-weight="600">15m</text>

              <!-- 25m contour -->
              <path d="M -50,390 C 260,330 480,430 850,380" fill="none" stroke="#68b4de" stroke-width="1.8" />
              <text x="610" y="380" fill="#589bbd" font-size="9" font-family="monospace" font-weight="600">25m</text>

              <!-- 35m contour -->
              <path d="M -50,470 C 310,430 520,490 850,460" fill="none" stroke="#5aaad8" stroke-width="2.0" />
            </g>

            <!-- Vessel Survey Track Line -->
            <path d="M 120,460 Q 230,360 330,290 T 520,180" 
                  fill="none" 
                  stroke="#2563eb" 
                  stroke-width="2.2" 
                  stroke-dasharray="5,5" 
                  opacity="0.75" />

            <!-- Track Waypoints -->
            <circle cx="120" cy="460" r="3" fill="#2563eb" opacity="0.6"/>
            <circle cx="230" cy="360" r="3" fill="#2563eb" opacity="0.6"/>
            <circle cx="330" cy="290" r="3" fill="#2563eb" opacity="0.6"/>
            <circle cx="520" cy="180" r="3" fill="#2563eb" opacity="0.6"/>

            <!-- Debris Targets -->
            <g class="targets-group"></g>
          </g>
        </svg>

        <!-- Upper-Left Map Tool Controls -->
        <div class="absolute top-3 left-3 flex flex-col gap-1.5 z-20">
          <button class="map-zoom-in w-7 h-7 bg-white/95 hover:bg-white text-slate-700 shadow-sm rounded flex items-center justify-center font-bold text-base border border-slate-200 transition-colors cursor-pointer" title="Zoom In">
            +
          </button>
          <button class="map-zoom-out w-7 h-7 bg-white/95 hover:bg-white text-slate-700 shadow-sm rounded flex items-center justify-center font-bold text-base border border-slate-200 transition-colors cursor-pointer" title="Zoom Out">
            −
          </button>
          <button class="map-reset w-7 h-7 bg-white/95 hover:bg-white text-slate-700 shadow-sm rounded flex items-center justify-center border border-slate-200 transition-colors cursor-pointer" title="Recenter Target">
            <svg class="w-4 h-4 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="8" stroke-width="2"/>
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 2v3m0 14v3M2 12h3m14 0h3"/>
            </svg>
          </button>
        </div>

        <!-- Coordinates overlay tag -->
        <div class="absolute bottom-3 left-3 bg-white/90 backdrop-blur-xs px-2 py-0.5 rounded text-[11px] font-mono text-slate-600 border border-slate-200/80 shadow-xs flex items-center gap-1.5">
          <span class="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse"></span>
          <span class="map-cursor-coord">9.8421° N, 76.2276° E</span>
        </div>

        <!-- Interactive Popup for Selected Object (Hidden by default; appears on touch/click) -->
        <div class="map-popup absolute z-30 transition-all duration-200 ease-out hidden" style="top: 52px; left: 345px; display: none;">
          <div class="bg-white rounded-lg shadow-xl border border-slate-200/90 w-[240px] text-xs p-3.5 relative">
            <!-- Close Button -->
            <button class="map-popup-close absolute top-2 right-2 w-5 h-5 rounded-full hover:bg-slate-100 text-slate-400 hover:text-slate-700 flex items-center justify-center font-bold text-xs cursor-pointer transition-colors" title="Close">✕</button>

            <!-- Header with ID and Priority tag -->
            <div class="flex items-center justify-between pb-2 border-b border-slate-100 pr-5">
              <div class="font-bold text-slate-800 text-xs flex items-center gap-1">
                <span>Object ID:</span>
                <span class="popup-id font-mono text-slate-900">MD-023</span>
              </div>
              <span class="popup-priority-badge px-2 py-0.5 text-[10px] font-bold text-red-700 bg-red-100 rounded">
                Priority
              </span>
            </div>

            <!-- Details List -->
            <div class="mt-2.5 space-y-1.5 text-[11px] text-slate-600">
              <div class="flex justify-between">
                <span class="text-slate-400">Type:</span>
                <span class="popup-type font-medium text-slate-800">Fishing Net (Debris)</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Confidence:</span>
                <span class="popup-conf font-bold text-emerald-600">94%</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Location:</span>
                <span class="popup-loc font-mono text-slate-700 text-[10px]">9.8421° N, 76.2276° E</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Depth:</span>
                <span class="popup-depth font-medium text-slate-800">12.4 m</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Detection Time:</span>
                <span class="popup-time text-slate-700">10:42 AM</span>
              </div>
              <div class="flex justify-between items-center pt-0.5">
                <span class="text-slate-400">Status:</span>
                <span class="popup-status font-semibold text-amber-600 text-[11px]">Requires Review</span>
              </div>
            </div>

            <!-- Action Button -->
            <button class="popup-view-details-btn mt-3 w-full py-1.5 px-3 bg-blue-600 hover:bg-blue-700 text-white rounded font-medium text-center text-[11px] transition-colors shadow-xs cursor-pointer">
              View Details
            </button>

            <!-- Popup tail pointer -->
            <div class="absolute -left-2 top-8 w-0 h-0 border-t-[6px] border-t-transparent border-b-[6px] border-b-transparent border-r-[8px] border-r-white"></div>
          </div>
        </div>

        <!-- Bottom Legend & Scale Bar -->
        <div class="absolute bottom-2.5 right-4 left-36 flex items-center justify-between text-[11px] text-slate-600 pointer-events-none">
          <!-- Confidence Legend -->
          <div class="flex items-center gap-4 bg-white/85 backdrop-blur-xs px-3 py-1 rounded border border-slate-200 shadow-xs pointer-events-auto">
            <div class="flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
              <span>High Confidence</span>
            </div>
            <div class="flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
              <span>Medium Confidence</span>
            </div>
            <div class="flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-red-500"></span>
              <span>Priority / Alert</span>
            </div>
          </div>

          <!-- Scale & North Compass -->
          <div class="flex items-center gap-4 pointer-events-auto">
            <!-- Scale Bar -->
            <div class="flex flex-col items-center bg-white/80 px-2 py-0.5 rounded border border-slate-200 text-[9px] font-mono">
              <div class="flex justify-between w-24 px-0.5 text-slate-500">
                <span>0</span>
                <span>0.5</span>
                <span>1</span>
                <span>2 km</span>
              </div>
              <div class="w-24 h-1.5 flex border border-slate-500 bg-white">
                <div class="w-1/4 h-full bg-slate-700"></div>
                <div class="w-1/4 h-full bg-white"></div>
                <div class="w-1/4 h-full bg-slate-700"></div>
                <div class="w-1/4 h-full bg-white"></div>
              </div>
            </div>

            <!-- North Compass Indicator -->
            <div class="flex flex-col items-center bg-white/80 w-6 py-0.5 rounded border border-slate-200">
              <span class="font-bold text-[10px] text-blue-900 leading-none">N</span>
              <svg class="w-3 h-4 text-blue-800" viewBox="0 0 24 24" fill="currentColor">
                <polygon points="12,2 4,22 12,17 20,22" />
              </svg>
            </div>
          </div>
        </div>
      </div>
    `;

    this.renderTargets();
    this.updatePopup(this.selectedId, false);
  }

  renderTargets() {
    const targetsGroup = this.container.querySelector(".targets-group");
    if (!targetsGroup) return;

    // Fixed coords matching Sector 4B bathymetric map reference
    const coordsMap = {
      "MD-023": { x: 335, y: 195, color: "#ef4444", pulse: true }, // Red
      "MD-022": { x: 310, y: 245, color: "#10b981", pulse: false }, // Green
      "MD-021": { x: 280, y: 310, color: "#10b981", pulse: false }, // Green
      "MD-020": { x: 260, y: 380, color: "#f59e0b", pulse: false }, // Orange
      "MD-019": { x: 250, y: 470, color: "#10b981", pulse: false }, // Green
      "MD-017": { x: 205, y: 220, color: "#10b981", pulse: false }, // Green
      "MD-011": { x: 220, y: 350, color: "#f59e0b", pulse: false }  // Orange
    };

    let svgHtml = "";
    SURVEY_DATA.detections.forEach(item => {
      const pos = coordsMap[item.id] || { x: item.mapX * 0.8, y: item.mapY * 0.7, color: "#10b981" };
      const isSelected = item.id === this.selectedId;

      svgHtml += `
        <g class="target-node cursor-pointer transition-transform hover:scale-125" data-id="${item.id}" transform="translate(${pos.x}, ${pos.y})">
          ${pos.pulse ? `
            <circle cx="0" cy="0" r="10" fill="#ef4444" opacity="0.3">
              <animate attributeName="r" values="6;16;6" dur="2s" repeatCount="indefinite"/>
              <animate attributeName="opacity" values="0.6;0;0.6" dur="2s" repeatCount="indefinite"/>
            </circle>
          ` : ""}
          <circle cx="0" cy="0" r="${isSelected ? 6.5 : 5}" fill="${pos.color}" stroke="#ffffff" stroke-width="2" class="drop-shadow-sm" />
          ${isSelected ? `<circle cx="0" cy="0" r="10" fill="none" stroke="${pos.color}" stroke-width="1.5" stroke-dasharray="2,2"/>` : ""}
        </g>
      `;
    });

    targetsGroup.innerHTML = svgHtml;

    // Attach click and touch handlers to targets so touching makes Object ID popup appear
    targetsGroup.querySelectorAll(".target-node").forEach(node => {
      const handleTargetTouch = (e) => {
        e.stopPropagation();
        const id = node.getAttribute("data-id");
        this.selectTarget(id, true);
      };

      node.addEventListener("click", handleTargetTouch);
      node.addEventListener("touchend", handleTargetTouch);
    });
  }

  selectTarget(id, showPopup = false) {
    this.selectedId = id;
    this.renderTargets();
    this.updatePopup(id, showPopup);
    if (this.onSelectCallback) {
      this.onSelectCallback(id);
    }
  }

  showPopup(id = this.selectedId) {
    this.selectTarget(id, true);
  }

  hidePopup() {
    const popup = this.container.querySelector(".map-popup");
    if (popup) {
      popup.style.display = "none";
      popup.classList.add("hidden");
    }
  }

  updatePopup(id, show = false) {
    const item = SURVEY_DATA.detections.find(d => d.id === id) || SURVEY_DATA.detections[0];
    const popup = this.container.querySelector(".map-popup");
    if (!popup) return;

    // Coordinates mapping for popup positioning
    const coordsMap = {
      "MD-023": { top: 68, left: 350 },
      "MD-022": { top: 120, left: 325 },
      "MD-021": { top: 180, left: 295 },
      "MD-020": { top: 220, left: 275 },
      "MD-019": { top: 250, left: 265 },
      "MD-017": { top: 90, left: 220 },
      "MD-011": { top: 210, left: 235 }
    };

    const pos = coordsMap[item.id] || { top: 100, left: 300 };
    popup.style.top = `${pos.top}px`;
    popup.style.left = `${pos.left}px`;
    
    if (show) {
      popup.classList.remove("hidden");
      popup.style.display = "block";
    }

    // Update popup text
    const popupId = this.container.querySelector(".popup-id");
    if (popupId) popupId.textContent = item.id;

    const popupType = this.container.querySelector(".popup-type");
    if (popupType) popupType.textContent = item.category;

    const popupConf = this.container.querySelector(".popup-conf");
    if (popupConf) popupConf.textContent = `${item.conf}%`;

    const popupLoc = this.container.querySelector(".popup-loc");
    if (popupLoc) popupLoc.textContent = item.location;

    const popupDepth = this.container.querySelector(".popup-depth");
    if (popupDepth) popupDepth.textContent = item.depth;

    const popupTime = this.container.querySelector(".popup-time");
    if (popupTime) popupTime.textContent = item.time;
    
    // Status color
    const statusElem = this.container.querySelector(".popup-status");
    if (statusElem) {
      statusElem.textContent = item.statusLabel;
      if (item.status === "Priority") {
        statusElem.className = "popup-status font-semibold text-amber-600 text-[11px]";
      } else if (item.status === "Verified") {
        statusElem.className = "popup-status font-semibold text-emerald-600 text-[11px]";
      } else {
        statusElem.className = "popup-status font-semibold text-amber-500 text-[11px]";
      }
    }

    // Priority badge
    const badge = this.container.querySelector(".popup-priority-badge");
    if (badge) {
      if (item.status === "Priority") {
        badge.textContent = "Priority";
        badge.className = "popup-priority-badge px-2 py-0.5 text-[10px] font-bold text-red-700 bg-red-100 rounded";
        badge.style.display = "inline-block";
      } else if (item.conf >= 85) {
        badge.textContent = "Verified";
        badge.className = "popup-priority-badge px-2 py-0.5 text-[10px] font-bold text-emerald-700 bg-emerald-100 rounded";
        badge.style.display = "inline-block";
      } else {
        badge.textContent = "Review";
        badge.className = "popup-priority-badge px-2 py-0.5 text-[10px] font-bold text-amber-700 bg-amber-100 rounded";
        badge.style.display = "inline-block";
      }
    }

    // Cursor coordinate display
    const coordElem = this.container.querySelector(".map-cursor-coord");
    if (coordElem) coordElem.textContent = item.location;
  }

  attachEventListeners() {
    const svg = this.container.querySelector(".bathy-svg");
    if (!svg) return;

    // Zoom In
    this.container.querySelector(".map-zoom-in")?.addEventListener("click", () => {
      this.zoom = Math.min(2.5, this.zoom + 0.25);
      this.applyTransform();
    });

    // Zoom Out
    this.container.querySelector(".map-zoom-out")?.addEventListener("click", () => {
      this.zoom = Math.max(0.75, this.zoom - 0.25);
      this.applyTransform();
    });

    // Reset
    this.container.querySelector(".map-reset")?.addEventListener("click", () => {
      this.zoom = 1.0;
      this.pan = { x: 0, y: 0 };
      this.applyTransform();
    });

    // Popup "View Details" button
    this.container.querySelector(".popup-view-details-btn")?.addEventListener("click", () => {
      if (this.onViewDetailsCallback) {
        this.onViewDetailsCallback(this.selectedId);
      } else {
        const detailsSection = document.getElementById("detection-details-card");
        if (detailsSection) {
          detailsSection.scrollIntoView({ behavior: "smooth" });
          detailsSection.classList.add("ring-2", "ring-blue-400");
          setTimeout(() => detailsSection.classList.remove("ring-2", "ring-blue-400"), 1200);
        }
      }
    });

    // Drag to pan
    svg.addEventListener("mousedown", (e) => {
      if (e.target.closest(".target-node")) return;
      this.isDragging = true;
      this.startDrag = { x: e.clientX - this.pan.x, y: e.clientY - this.pan.y };
    });

    window.addEventListener("mousemove", (e) => {
      if (!this.isDragging) return;
      this.pan.x = e.clientX - this.startDrag.x;
      this.pan.y = e.clientY - this.startDrag.y;
      this.applyTransform();
    });

    // Close popup button
    this.container.querySelector(".map-popup-close")?.addEventListener("click", (e) => {
      e.stopPropagation();
      this.hidePopup();
    });

    // Close popup when clicking on empty map background
    svg.addEventListener("click", (e) => {
      if (!e.target.closest(".target-node") && !e.target.closest(".map-popup")) {
        this.hidePopup();
      }
    });

    window.addEventListener("mouseup", () => {
      this.isDragging = false;
    });
  }

  applyTransform() {
    const worldGroup = this.container.querySelector(".map-world-group");
    if (worldGroup) {
      worldGroup.setAttribute("transform", `translate(${this.pan.x}, ${this.pan.y}) scale(${this.zoom})`);
    }
  }
}
