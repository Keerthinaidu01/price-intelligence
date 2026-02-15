# ================= IMPORTS =================
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid
from PIL import Image, ImageFilter
import numpy as np

# ================= APP INIT =================
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend-backend communication

# ================= CONFIG =================
UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Create folders if not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# ================= HELPER FUNCTIONS =================

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def preprocess_image(input_path, output_path):
    """
    Image preprocessing pipeline:
    - Convert to RGB
    - Resize to 224x224
    - Apply Gaussian Blur
    - Normalize pixel values
    """
    img = Image.open(input_path).convert("RGB")

    # Resize
    img = img.resize((224, 224))

    # Noise reduction
    img = img.filter(ImageFilter.GaussianBlur(radius=1))

    # Normalize
    img_array = np.array(img) / 255.0
    img = Image.fromarray((img_array * 255).astype("uint8"))

    img.save(output_path)


def predict_price_category(image_path):
    """
    Dummy AI Model:
    Classifies price category based on image brightness
    """
    img = Image.open(image_path)
    img_array = np.array(img)

    avg_pixel_value = np.mean(img_array)

    if avg_pixel_value > 170:
        return "High Price", "85%"
    elif avg_pixel_value > 100:
        return "Medium Price", "78%"
    else:
        return "Low Price", "82%"


# ================= ROUTES =================

@app.route("/")
def home():
    return "Backend Running Successfully"


@app.route("/api/upload-image", methods=["POST"])
def upload_image():

    # Check if image exists
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file format"}), 400

    # File size validation
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > MAX_FILE_SIZE:
        return jsonify({"error": "File size exceeds 10MB"}), 400

    # Save original image
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    upload_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    file.save(upload_path)

    # Preprocess image
    processed_path = os.path.join(PROCESSED_FOLDER, unique_filename)
    preprocess_image(upload_path, processed_path)

    # AI Prediction
    prediction, confidence = predict_price_category(processed_path)

    return jsonify({
        "message": "Image uploaded, processed and analyzed successfully",
        "original_image": unique_filename,
        "processed_image": unique_filename,
        "prediction": prediction,
        "confidence": confidence
    }), 200


# ================= MAIN =================

if __name__ == "__main__":
    app.run(debug=True)
