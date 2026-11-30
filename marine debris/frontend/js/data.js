/**
 * Oceanographic and Sonar Survey Dataset
 * NOAA v4.2-SCI • RV Oceanus - Sector 4B
 */

// Generate 38 cataloged debris targets
const generateFullCatalog = () => {
  // Exact Batch #892 Detections (MD-001 to MD-010) matching high-resolution telemetry & UI specification
  const batch892Items = [
    {
      id: "MD-001",
      type: "Subsea Pipe / Conduit",
      category: "Industrial Steel Conduit",
      conf: 94.2,
      location: "24.8912° N, 55.1234° E",
      lat: 24.8912,
      lng: 55.1234,
      depth: "14.2 m",
      time: "10:52 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "3.2m x 1.4m",
      swathAngle: "28° Starboard",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 310,
      mapY: 245,
      confidenceType: "high"
    },
    {
      id: "MD-002",
      type: "Subsea Debris Target",
      category: "Subsea Debris Target",
      conf: 91.8,
      location: "24.8915° N, 55.1240° E",
      lat: 24.8915,
      lng: 55.1240,
      depth: "12.4 m",
      time: "10:48 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "4.8m x 3.2m",
      swathAngle: "42° Port",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 335,
      mapY: 195,
      confidenceType: "high"
    },
    {
      id: "MD-003",
      type: "Debris Segment",
      category: "Sunken Vessel Hull Section",
      conf: 88.4,
      location: "24.8920° N, 55.1228° E",
      lat: 24.8920,
      lng: 55.1228,
      depth: "18.7 m",
      time: "10:41 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "2.1m x 1.2m",
      swathAngle: "15° Port",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 280,
      mapY: 310,
      confidenceType: "high"
    },
    {
      id: "MD-004",
      type: "Debris Cluster",
      category: "Acoustic Shadow Object",
      conf: 85.1,
      location: "24.8908° N, 55.1251° E",
      lat: 24.8908,
      lng: 55.1251,
      depth: "21.3 m",
      time: "10:35 AM",
      date: "2025-09-04",
      status: "Pending",
      statusLabel: "Pending Review",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "3.5m x 1.8m",
      swathAngle: "51° Starboard",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 260,
      mapY: 380,
      confidenceType: "medium"
    },
    {
      id: "MD-005",
      type: "Subsea Pipe / Conduit",
      category: "Corroded Drainage Pipe",
      conf: 82.6,
      location: "24.8931° N, 55.1215° E",
      lat: 24.8931,
      lng: 55.1215,
      depth: "15.8 m",
      time: "10:29 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "1.9m x 1.1m",
      swathAngle: "22° Port",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 250,
      mapY: 470,
      confidenceType: "high"
    },
    {
      id: "MD-006",
      type: "Subsea Debris Target",
      category: "Derelict Vessel Stern",
      conf: 79.3,
      location: "24.8925° N, 55.1262° E",
      lat: 24.8925,
      lng: 55.1262,
      depth: "13.6 m",
      time: "10:22 AM",
      date: "2025-09-04",
      status: "Pending",
      statusLabel: "Pending Review",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "2.4m x 1.8m",
      swathAngle: "34° Starboard",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 205,
      mapY: 220,
      confidenceType: "medium"
    },
    {
      id: "MD-007",
      type: "Debris Segment",
      category: "Crab Trap Line Fragment",
      conf: 76.9,
      location: "24.8899° N, 55.1239° E",
      lat: 24.8899,
      lng: 55.1239,
      depth: "19.5 m",
      time: "10:14 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "1.5m x 0.9m",
      swathAngle: "19° Port",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 220,
      mapY: 350,
      confidenceType: "high"
    },
    {
      id: "MD-008",
      type: "Debris Cluster",
      category: "Unidentified Submerged Clutter",
      conf: 73.5,
      location: "24.8938° N, 55.1247° E",
      lat: 24.8938,
      lng: 55.1247,
      depth: "22.1 m",
      time: "10:07 AM",
      date: "2025-09-04",
      status: "Action Req.",
      statusLabel: "Action Required",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "4.1m x 2.2m",
      swathAngle: "40° Starboard",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 290,
      mapY: 280,
      confidenceType: "priority"
    },
    {
      id: "MD-009",
      type: "Subsea Pipe / Conduit",
      category: "Submerged Dredge Pipe",
      conf: 70.1,
      location: "24.8904° N, 55.1270° E",
      lat: 24.8904,
      lng: 55.1270,
      depth: "16.4 m",
      time: "10:01 AM",
      date: "2025-09-04",
      status: "Verified",
      statusLabel: "Verified Detection",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "2.8m x 1.3m",
      swathAngle: "25° Port",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 340,
      mapY: 210,
      confidenceType: "high"
    },
    {
      id: "MD-010",
      type: "Subsea Debris Target",
      category: "Subsea Debris Target",
      conf: 68.4,
      location: "24.8918° N, 55.1209° E",
      lat: 24.8918,
      lng: 55.1209,
      depth: "25.0 m",
      time: "09:54 AM",
      date: "2025-09-04",
      status: "Pending",
      statusLabel: "Pending Review",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: "3.0m x 1.6m",
      swathAngle: "30° Starboard",
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 230,
      mapY: 360,
      confidenceType: "medium"
    }
  ];

  // Fill remaining items up to 38 cataloged items (MD-011 through MD-038)
  const types = ["Pipe", "Fishing Net", "Ship Wreck", "Cylinder", "Unknown"];
  const subCats = {
    "Pipe": ["Subsea Pipeline Segment", "Corroded Drainage Pipe", "Industrial Steel Conduit", "Submerged Dredge Pipe"],
    "Fishing Net": ["Monofilament Gillnet", "Trawl Mesh Fragment", "Crab Trap Line", "Ghost Net"],
    "Ship Wreck": ["Sunken Wooden Trawler Hull", "Submerged Steel Barge Section", "Anchor & Winch Assembly", "Derelict Vessel Stern"],
    "Cylinder": ["Subsea Gas Cylinder", "Steel Pressure Vessel", "Hydraulic Cylinder", "Compressed Air Tank"],
    "Unknown": ["Anomalous Mound", "Acoustic Shadow Object", "Unidentified Clutter"]
  };

  const fullList = [...batch892Items];
  const existingIds = new Set(batch892Items.map(d => d.id));

  for (let i = 11; i <= 38; i++) {
    const padId = `MD-${i.toString().padStart(3, '0')}`;
    if (existingIds.has(padId)) continue;

    const t = types[i % types.length];
    const catList = subCats[t];
    const cat = catList[i % catList.length];
    const conf = 65 + (i * 7) % 32;
    const lat = 24.8880 + (i * 0.0004);
    const lng = 55.1200 + (i * 0.0005);
    const depth = (10 + (i * 1.3) % 25).toFixed(1) + " m";
    const status = conf >= 85 ? "Verified" : (conf >= 75 ? "Verified" : "Pending");

    fullList.push({
      id: padId,
      type: t,
      category: cat,
      conf: conf,
      location: `${lat.toFixed(4)}° N, ${lng.toFixed(4)}° E`,
      lat: parseFloat(lat.toFixed(4)),
      lng: parseFloat(lng.toFixed(4)),
      depth: depth,
      time: `0${(7 + (i % 4))}:${(10 + (i * 3) % 50).toString().padStart(2, '0')} AM`,
      date: "2025-09-04",
      status: status,
      statusLabel: status === "Verified" ? "Verified Detection" : "Pending Review",
      acousticFreq: "500 kHz sonar cutout",
      dimensions: `${(1.2 + (i % 5) * 0.6).toFixed(1)}m x ${(0.8 + (i % 3) * 0.5).toFixed(1)}m`,
      swathAngle: `${20 + (i * 3) % 40}° ${i % 2 === 0 ? 'Port' : 'Starboard'}`,
      cutoutImage: "assets/sonar_cutout_md023.png",
      mapX: 180 + (i * 14) % 420,
      mapY: 150 + (i * 12) % 320,
      confidenceType: conf >= 85 ? "high" : "medium"
    });
  }

  return fullList;
};

const SURVEY_DATA = {
  vessel: {
    name: "RV Oceanus",
    sector: "Sector 4B Bathymetry",
    utmZone: "UTM Zone 43N • WGS 84",
    status: "System Online",
    systemVersion: "NOAA v4.2-SCI",
    pipeline: "Autonomous Acoustic Model v2.4",
    operator: "Admin (System Operator)",
    lastScan: "04 Sep 2025 10:42 AM"
  },
  metrics: {
    totalScans: 245,
    scansTrend: "+12% vs last scan",
    totalDebris: 38,
    debrisTrend: "+18% cataloged",
    highConfidence: 29,
    confidenceTrend: "+20% ≥70% threshold",
    areaSurveyed: 12.4,
    areaUnit: "km²",
    areaTrend: "+15% coverage",
    lastScanTime: "04 Sep 2025 10:42 AM",
    systemStatus: "System Online"
  },
  trendData: {
    labels: ["28 Aug", "29 Aug", "30 Aug", "31 Aug", "01 Sep", "02 Sep", "03 Sep", "04 Sep"],
    totalDetections: [18, 26, 24, 28, 33, 40, 35, 38],
    highConfidence: [12, 18, 17, 21, 26, 31, 27, 29]
  },
  confidenceBreakdown: {
    high: { percent: 76, label: "High (≥70%)", color: "#10b981" },
    med: { percent: 18, label: "Med (50–69%)", color: "#f59e0b" },
    low: { percent: 6, label: "Low (<50%)", color: "#ef4444" }
  },
  qualityBreakdown: {
    good: { percent: 92, label: "Good", color: "#10b981" },
    noisy: { percent: 5, label: "Noisy", color: "#f59e0b" },
    reprocess: { percent: 3, label: "Reprocess", color: "#ef4444" }
  },
  alerts: [
    {
      id: "MD-008",
      type: "Debris Cluster",
      conf: "73.5%",
      status: "Action Required — High Scattering",
      time: "10:07 AM",
      level: "priority",
      icon: "alert-triangle"
    },
    {
      id: "MD-001",
      type: "Subsea Pipe / Conduit",
      conf: "94.2%",
      status: "High Confidence Verified",
      time: "10:52 AM",
      level: "success",
      icon: "check-circle"
    },
    {
      id: "MD-004",
      type: "Debris Cluster",
      conf: "85.1%",
      status: "Pending Acoustic Shadow Review",
      time: "10:35 AM",
      level: "warning",
      icon: "help-circle"
    }
  ],
  detections: generateFullCatalog(),
  bathymetryContours: [
    { depth: "10m", path: "M 50,150 Q 250,110 500,160 T 800,190", labelPos: { x: 180, y: 135 } },
    { depth: "15m", path: "M 40,290 Q 280,240 520,300 T 800,340", labelPos: { x: 420, y: 280 } },
    { depth: "25m", path: "M 30,460 Q 300,410 560,450 T 800,480", labelPos: { x: 620, y: 445 } },
    { depth: "35m", path: "M 20,620 Q 310,590 580,620 T 800,640", labelPos: { x: 300, y: 610 } }
  ]
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = SURVEY_DATA;
}
