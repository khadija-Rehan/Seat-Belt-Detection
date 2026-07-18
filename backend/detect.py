# =============================================
# detect.py — AI Detection Logic
# Contains:
#   1. Low-light image enhancement (CLAHE)
#   2. YOLOv8 seat belt detection
#   3. Confidence score extraction
# =============================================

import cv2
import numpy as np
import os
import uuid
from ultralytics import YOLO

# ── Load YOLOv8 Model ──
# Using pretrained YOLOv8 nano model.
# Replace "yolov8n.pt" with your custom trained model if available.
# Model will auto-download on first run (requires internet).
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best.pt")

# Use custom model if it exists, otherwise use pretrained
if os.path.exists(MODEL_PATH):
    model = YOLO(MODEL_PATH)
    print("[INFO] Custom model loaded:", MODEL_PATH)
else:
    model = YOLO("yolov8n.pt")  # Pretrained COCO model (fallback)
    print("[INFO] Using pretrained YOLOv8 model (yolov8n.pt)")


def enhance_low_light(image):
    """
    Enhance a dark / low-light image using CLAHE (Contrast Limited AHE).

    Steps:
      1. Convert BGR -> LAB color space
      2. Apply CLAHE only to the L (lightness) channel
      3. Convert back to BGR

    This improves visibility without over-brightening.
    """
    # Convert to LAB color space
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    # Split into L, A, B channels
    l_channel, a_channel, b_channel = cv2.split(lab)

    # Create CLAHE object (clip limit controls contrast amplification)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))

    # Apply CLAHE to lightness channel only
    l_enhanced = clahe.apply(l_channel)

    # Merge channels back
    lab_enhanced = cv2.merge([l_enhanced, a_channel, b_channel])

    # Convert back to BGR
    enhanced_bgr = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)

    return enhanced_bgr


def detect_seatbelt(image_path, output_folder):
    """
    Main detection function.

    Arguments:
        image_path   : full path to the uploaded image
        output_folder: folder where annotated output image will be saved

    Returns a dict:
        {
          "status"      : "Detected" or "Not Detected",
          "confidence"  : float (0.0 to 1.0),
          "output_image": "outputs/filename.jpg"  (relative path for Flask)
        }
    """

    # ── Step 1: Read image ──
    image = cv2.imread(image_path)
    if image is None:
        return {
            "status": "Error",
            "confidence": 0.0,
            "output_image": ""
        }

    # ── Step 2: Enhance low-light ──
    enhanced = enhance_low_light(image)

    # ── Step 3: Run YOLOv8 inference ──
    print(f"[DEBUG] Model classes: {model.names}")  # Dekho model kya classes use karta hai
    results = model.predict(
        source=enhanced,
        conf=0.10,          # Lower threshold to catch more detections
        iou=0.45,           # NMS IoU threshold
        verbose=False       # Don't print per-frame logs
    )

    # ── Step 4: Parse detection results ──
    detected = False
    best_confidence = 0.0
    annotated_image = enhanced.copy()

    for result in results:
        boxes = result.boxes  # All detected bounding boxes
        print(f"[DEBUG] Total boxes detected: {len(boxes)}")  # Kitne boxes mila

        for box in boxes:
            confidence = float(box.conf[0])  # Confidence score
            class_id = int(box.cls[0])       # Class ID
            label = model.names[class_id]    # Class name
            print(f"[DEBUG] Detected: label='{label}', confidence={confidence:.2f}")  # Kya detect hua

            # Seatbelt detected classes — model uses "seat-belt detected"
            seatbelt_classes = [
                "seatbelt", "seat_belt", "with_seatbelt", "belt",
                "wearing_seatbelt", "with belt", "seat-belt detected",
                "seat belt detected", "belted"
            ]
            if label.lower() in seatbelt_classes:
                detected = True
                if confidence > best_confidence:
                    best_confidence = confidence

            # ── Draw bounding box ──
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            is_belt = label.lower() in seatbelt_classes
            color = (0, 255, 0) if is_belt else (0, 0, 255)  # green / red

            # Short clean label text
            if is_belt:
                label_text = f"Belt: {confidence:.0%}"
            else:
                label_text = f"No Belt: {confidence:.0%}"

            # Draw rectangle
            cv2.rectangle(annotated_image, (x1, y1), (x2, y2), color, 2)

            # Draw label background
            (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
            cv2.rectangle(annotated_image, (x1, y1 - th - 10), (x1 + tw + 6, y1), color, -1)

            # Draw label text
            cv2.putText(
                annotated_image,
                label_text,
                (x1 + 3, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                1,
                cv2.LINE_AA
            )

    # ── Step 5: Add status overlay on image ──
    status_text = "SEAT BELT: DETECTED" if detected else "SEAT BELT: NOT DETECTED"
    status_color = (0, 220, 0) if detected else (0, 0, 220)

    cv2.putText(
        annotated_image,
        status_text,
        (10, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        status_color,
        2,
        cv2.LINE_AA
    )

    # ── Step 6: Save output image ──
    output_filename = f"output_{uuid.uuid4().hex[:8]}.jpg"
    output_path = os.path.join(output_folder, output_filename)
    cv2.imwrite(output_path, annotated_image)

    return {
        "status": "Detected" if detected else "Not Detected",
        "confidence": round(best_confidence, 4),
        "output_image": f"outputs/{output_filename}"
    }
