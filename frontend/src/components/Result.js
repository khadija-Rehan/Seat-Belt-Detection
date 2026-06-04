// =============================================
// Result.js — Shows detection output
// Displays: original image, detected image,
//           confidence score, status badge
// =============================================

import React from "react";

function Result({ result, uploadedImage }) {
  // Determine if seat belt was detected
  const isDetected = result.status === "Detected";

  // Choose color based on detection status
  const statusColor = isDetected ? "#22c55e" : "#ef4444"; // green / red

  // Round confidence to 2 decimal places
  const confidence = result.confidence
    ? (result.confidence * 100).toFixed(2)
    : "0.00";

  return (
    <div className="result-section">
      <h2 className="section-title">Detection Results</h2>

      {/* ── Status Badge ── */}
      <div
        className="status-badge"
        style={{ backgroundColor: statusColor }}
      >
        {isDetected ? "✅ Seat Belt Detected" : "❌ No Seat Belt Detected"}
      </div>

      {/* ── Confidence Score Bar ── */}
      <div className="confidence-box">
        <p className="confidence-label">Confidence Score</p>
        <div className="confidence-bar-bg">
          <div
            className="confidence-bar-fill"
            style={{
              width: `${confidence}%`,
              backgroundColor: isDetected ? "#22c55e" : "#ef4444",
            }}
          ></div>
        </div>
        <p className="confidence-value">{confidence}%</p>
      </div>

      {/* ── Image Comparison ── */}
      <div className="images-row">
        {/* Original uploaded image */}
        <div className="image-card">
          <h3 className="image-title">Original Image</h3>
          <img
            src={uploadedImage}
            alt="Uploaded"
            className="result-image"
          />
        </div>

        {/* AI detected image from backend */}
        <div className="image-card">
          <h3 className="image-title">Detected Image (AI Output)</h3>
          <img
            src={`http://127.0.0.1:5000/${result.output_image}`}
            alt="Detected"
            className="result-image"
          />
        </div>
      </div>

      {/* ── Extra Info Box ── */}
      <div className="info-box">
        <div className="info-item">
          <span className="info-label">Status</span>
          <span className="info-value" style={{ color: statusColor }}>
            {result.status}
          </span>
        </div>
        <div className="info-item">
          <span className="info-label">Confidence</span>
          <span className="info-value">{confidence}%</span>
        </div>
        <div className="info-item">
          <span className="info-label">Model</span>
          <span className="info-value">YOLOv8</span>
        </div>
        <div className="info-item">
          <span className="info-label">Enhancement</span>
          <span className="info-value">Low-Light CLAHE</span>
        </div>
      </div>
    </div>
  );
}

export default Result;
