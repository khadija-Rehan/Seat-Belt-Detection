# =============================================
# app.py — Flask Backend Server
# Routes:
#   GET  /          → health check
#   POST /detect    → receive image, run AI, return result
#   GET  /outputs/  → serve output images (static)
# =============================================

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import uuid
from detect import detect_seatbelt

# ── Initialize Flask App ──
app = Flask(__name__)

# ── Enable CORS ──
# This allows React (port 3000) to talk to Flask (port 5000)
CORS(app, resources={r"/*": {"origins": "*"}})

# ── Configuration ──
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max file size

# Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if uploaded file has an allowed image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Route 1: Health Check ──
@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "message": "AI Seat Belt Detection API is running!",
        "version": "1.0",
        "endpoints": {
            "POST /detect": "Upload image and detect seat belt",
            "GET  /outputs/<filename>": "Serve output image"
        }
    })


# ── Route 2: Main Detection Endpoint ──
@app.route("/detect", methods=["POST"])
def detect():
    """
    Receives uploaded image from React frontend.
    Runs AI detection and returns JSON result.

    Expected: multipart/form-data with field "image"
    Returns:  JSON { status, confidence, output_image }
    """

    # Check if image field is in request
    if "image" not in request.files:
        return jsonify({"error": "No image field in request"}), 400

    file = request.files["image"]

    # Check if a file was actually selected
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # Check file extension
    if not allowed_file(file.filename):
        return jsonify({
            "error": f"File type not allowed. Use: {', '.join(ALLOWED_EXTENSIONS)}"
        }), 400

    try:
        # ── Save uploaded image securely ──
        safe_name = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
        upload_path = os.path.join(UPLOAD_FOLDER, unique_name)
        file.save(upload_path)
        print(f"[INFO] Image saved: {upload_path}")

        # ── Run AI Detection ──
        result = detect_seatbelt(upload_path, OUTPUT_FOLDER)
        print(f"[INFO] Detection result: {result}")

        # ── Return JSON response to React ──
        return jsonify(result), 200

    except Exception as e:
        print(f"[ERROR] Detection failed: {str(e)}")
        return jsonify({"error": f"Detection failed: {str(e)}"}), 500


# ── Route 3: Serve Output Images ──
@app.route("/outputs/<filename>", methods=["GET"])
def serve_output(filename):
    """Serve the annotated output image to frontend."""
    return send_from_directory(OUTPUT_FOLDER, filename)


# ── Run Flask Server ──
if __name__ == "__main__":
    print("=" * 50)
    print(" AI Seat Belt Detection Backend")
    print(" Running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, host="127.0.0.1", port=5000)
