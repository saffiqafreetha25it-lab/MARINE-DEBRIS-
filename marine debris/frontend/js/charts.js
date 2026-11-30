/**
 * Oceanographic Analytics & Chart Visualizations
 * Detection Trend (7-Day), Confidence Donut, Scan Quality Donut
 * Supports responsive rendering inside the dedicated Analytics Suite view
 */

class OceanAnalytics {
  constructor() {
    this.trendChart = null;
    this.confChart = null;
    this.qualityChart = null;
    this.initialized = false;
  }

  initAnalyticsCharts() {
    // Destroy previous Chart instances if they exist to prevent memory leaks / canvas re-use errors
    if (this.trendChart) {
      try { this.trendChart.destroy(); } catch (e) {}
      this.trendChart = null;
    }
    if (this.confChart) {
      try { this.confChart.destroy(); } catch (e) {}
      this.confChart = null;
    }
    if (this.qualityChart) {
      try { this.qualityChart.destroy(); } catch (e) {}
      this.qualityChart = null;
    }

    this.initTrendChart();
    this.initConfidenceChart();
    this.initQualityChart();
    this.initialized = true;
  }

  initTrendChart() {
    const canvas = document.getElementById("analyticsTrendChart") || document.getElementById("trendChart");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    if (typeof Chart !== "undefined") {
      this.trendChart = new Chart(ctx, {
        type: "line",
        data: {
          labels: SURVEY_DATA.trendData.labels,
          datasets: [
            {
              label: "Total Detections",
              data: SURVEY_DATA.trendData.totalDetections,
              borderColor: "#0284c7", // Ocean blue
              backgroundColor: "rgba(2, 132, 199, 0.08)",
              borderWidth: 2.2,
              tension: 0.35,
              fill: false,
              pointRadius: (ctx) => (ctx.dataIndex === 5 ? 5 : 2),
              pointHoverRadius: 6,
              pointBackgroundColor: "#0284c7",
              pointBorderColor: "#ffffff",
              pointBorderWidth: 2
            },
            {
              label: "High Confidence",
              data: SURVEY_DATA.trendData.highConfidence,
              borderColor: "#059669", // Emerald green
              backgroundColor: "rgba(5, 150, 105, 0.08)",
              borderWidth: 2.2,
              tension: 0.35,
              fill: false,
              pointRadius: (ctx) => (ctx.dataIndex === 5 ? 5 : 2),
              pointHoverRadius: 6,
              pointBackgroundColor: "#059669",
              pointBorderColor: "#ffffff",
              pointBorderWidth: 2
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: {
            mode: "index",
            intersect: false
          },
          plugins: {
            legend: {
              display: false // Header legend in HTML
            },
            tooltip: {
              backgroundColor: "#1e293b",
              titleFont: { size: 11, family: "Inter, sans-serif" },
              bodyFont: { size: 11, family: "Inter, sans-serif" },
              padding: 8,
              cornerRadius: 6,
              boxPadding: 4
            }
          },
          scales: {
            x: {
              grid: {
                display: false
              },
              ticks: {
                font: { size: 9, family: "Inter, sans-serif" },
                color: "#64748b"
              }
            },
            y: {
              min: 0,
              max: 50,
              ticks: {
                stepSize: 10,
                font: { size: 9, family: "Inter, sans-serif" },
                color: "#94a3b8"
              },
              grid: {
                color: "#f1f5f9",
                drawBorder: false
              }
            }
          }
        }
      });
    } else {
      this.drawCanvasTrendFallback(ctx);
    }
  }

  initConfidenceChart() {
    const canvas = document.getElementById("analyticsConfChart") || document.getElementById("confChart");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    if (typeof Chart !== "undefined") {
      this.confChart = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: ["High (≥70%)", "Med (50–69%)", "Low (<50%)"],
          datasets: [
            {
              data: [76, 18, 6],
              backgroundColor: ["#059669", "#f59e0b", "#ef4444"],
              borderWidth: 0,
              hoverOffset: 4
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: "76%",
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (item) => ` ${item.label}: ${item.raw}%`
              }
            }
          }
        }
      });
    }
  }

  initQualityChart() {
    const canvas = document.getElementById("analyticsQualityChart") || document.getElementById("qualityChart");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    if (typeof Chart !== "undefined") {
      this.qualityChart = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: ["Good", "Noisy", "Reprocess"],
          datasets: [
            {
              data: [92, 5, 3],
              backgroundColor: ["#059669", "#f59e0b", "#ef4444"],
              borderWidth: 0,
              hoverOffset: 4
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: "76%",
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (item) => ` ${item.label}: ${item.raw}%`
              }
            }
          }
        }
      });
    }
  }

  drawCanvasTrendFallback(ctx) {
    const canvas = ctx.canvas;
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    ctx.font = "10px sans-serif";
    ctx.fillStyle = "#64748b";
    ctx.beginPath();
    ctx.strokeStyle = "#0284c7";
    ctx.lineWidth = 2;
    ctx.moveTo(30, h - 30);
    ctx.bezierCurveTo(w * 0.3, h * 0.7, w * 0.6, h * 0.3, w - 20, h * 0.4);
    ctx.stroke();
  }
}
