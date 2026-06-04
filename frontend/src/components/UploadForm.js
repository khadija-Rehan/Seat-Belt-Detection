// =============================================
// UploadForm.js — Image upload component
// Handles: file selection, preview, API call
// =============================================

import React, { useState, useRef } from "react";
import axios from "axios";

function UploadForm({ setResult, setLoading, setUploadedImage, loading }) {
  // Stores the selected file object
  const [selectedFile, setSelectedFile] = useState(null);

  // Stores the local preview URL of selected image
  const [previewUrl, setPreviewUrl] = useState(null);

  // Stores any error message to show to user
  const [error, setError] = useState(null);

  // Reference to the hidden file input element
  const fileInputRef = useRef(null);

  // ── Called when user selects a file ──
  const handleFileChange = (e) => {
    const file = e.target.files[0];

    // Only accept image files
    if (!file || !file.type.startsWith("image/")) {
      setError("Please select a valid image file (JPG, PNG, etc.)");
      return;
    }

    setError(null);
    setSelectedFile(file);

    // Create a local preview URL so user can see the image
    const localUrl = URL.createObjectURL(file);
    setPreviewUrl(localUrl);
    setUploadedImage(localUrl); // Pass to parent App.js
  };

  // ── Called when user clicks "Detect Seat Belt" button ──
  const handleSubmit = async () => {
    if (!selectedFile) {
      setError("Please select an image first.");
      return;
    }

    setError(null);
    setLoading(true);  // Show spinner
    setResult(null);   // Clear old result

    try {
      // Create FormData to send image as multipart/form-data
      const formData = new FormData();
      formData.append("image", selectedFile);

      // Send POST request to Flask backend
      const response = await axios.post(
        "http://127.0.0.1:5000/detect",  // Flask API URL
        formData,
        {
          headers: { "Content-Type": "multipart/form-data" },
          responseType: "json",
        }
      );

      // Pass backend result up to App.js
      setResult(response.data);
    } catch (err) {
      console.error("Detection error:", err);
      setError(
        "Connection failed. Make sure the Flask backend server is running on port 5000."
      );
    } finally {
      setLoading(false); // Hide spinner
    }
  };

  // ── Drag & Drop support ──
  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setUploadedImage(URL.createObjectURL(file));
      setError(null);
    }
  };

  const handleDragOver = (e) => e.preventDefault();

  return (
    <div className="upload-section">
      <h2 className="section-title">Upload Vehicle Image</h2>

      {/* ── Drag & Drop / Click to Upload Area ── */}
      <div
        className={`drop-zone ${previewUrl ? "has-image" : ""}`}
        onClick={() => fileInputRef.current.click()}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
      >
        {previewUrl ? (
          <img src={previewUrl} alt="Preview" className="preview-image" />
        ) : (
          <div className="drop-zone-placeholder">
            <div className="upload-icon">📁</div>
            <p className="drop-text">Click here or Drag &amp; Drop image</p>
            <p className="drop-hint">Supports JPG, PNG, JPEG</p>
          </div>
        )}
      </div>

      {/* Hidden file input — triggered by drop zone click */}
      <input
        type="file"
        accept="image/*"
        ref={fileInputRef}
        onChange={handleFileChange}
        style={{ display: "none" }}
      />

      {/* Error message */}
      {error && <p className="error-msg">⚠️ {error}</p>}

      {/* File name display */}
      {selectedFile && (
        <p className="file-name">
          Selected: <strong>{selectedFile.name}</strong>
        </p>
      )}

      {/* Detect Button */}
      <button
        className={`detect-btn ${loading ? "loading" : ""}`}
        onClick={handleSubmit}
        disabled={loading || !selectedFile}
      >
        {loading ? (
          <span className="btn-loading">
            <span className="spinner"></span> Detecting...
          </span>
        ) : (
          "🔍 Detect Seat Belt"
        )}
      </button>
    </div>
  );
}

export default UploadForm;
