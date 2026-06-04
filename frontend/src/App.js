// =============================================
// App.js — Main component of the React app
// This is the root file that renders everything
// =============================================

import React, { useState } from "react";
import UploadForm from "./components/UploadForm";
import Result from "./components/Result";
import "./App.css";

function App() {
  // State to store the detection result from backend
  const [result, setResult] = useState(null);

  // State to track loading (while backend is processing)
  const [loading, setLoading] = useState(false);

  // State to store the original uploaded image preview
  const [uploadedImage, setUploadedImage] = useState(null);

  return (
    <div className="app-container">
      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-icon">🛡️</div>
        <h1 className="app-title">AI Seat Belt Detection</h1>
        <p className="app-subtitle">
          AI-Based Seat Belt Compliance Recognition in Low-Light &amp; Night-Time Conditions
        </p>
      </header>

      {/* ── Main Content ── */}
      <main className="app-main">
        {/* Upload Section */}
        <UploadForm
          setResult={setResult}
          setLoading={setLoading}
          setUploadedImage={setUploadedImage}
          loading={loading}
        />

        {/* Result Section — only shows after detection */}
        {result && (
          <Result
            result={result}
            uploadedImage={uploadedImage}
          />
        )}
      </main>

      {/* ── Footer ── */}
      <footer className="app-footer">
        <p>BSCS Final Year Project &copy; 2026 — Seat Belt Compliance Detection</p>
      </footer>
    </div>
  );
}

export default App;
