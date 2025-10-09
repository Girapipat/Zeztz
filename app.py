from flask import Flask, request, jsonify, render_template
import numpy as np
from PIL import Image

app = Flask(__name__)

# ค่าคงที่สำหรับ Beer–Lambert law
EPSILON = 0.02   # L/(mg·cm) สมมติค่า molar absorptivity
PATH_LENGTH = 1  # cm ความยาวที่แสงผ่านสาร

def calculate_intensity(image_file):
    """คำนวณค่าเฉลี่ยความเข้มแสงจากภาพ (Grayscale)"""
    image = Image.open(image_file).convert("L")  # แปลงภาพเป็นขาวดำ
    arr = np.array(image)
    return float(np.mean(arr))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    if "ref" not in request.files or "sample" not in request.files:
        return jsonify({"error": "กรุณาอัปโหลดภาพทั้งพื้นหลังและตัวอย่าง"}), 400

    ref_file = request.files["ref"]
    sample_file = request.files["sample"]

    I0 = calculate_intensity(ref_file)       # ความเข้มของภาพพื้นหลัง
    I = calculate_intensity(sample_file)     # ความเข้มของภาพสารตัวอย่าง

    if I0 <= 0:
        return jsonify({"error": "ค่าความเข้มอ้างอิงไม่ถูกต้อง"}), 400

    # Beer-Lambert law: A = log10(I0/I) ; A = εcl  => c = A / (εl)
    absorbance = np.log10(I0 / I) if I > 0 else 0
    concentration = absorbance / (EPSILON * PATH_LENGTH)

    return jsonify({
        "concentration": float(concentration),  # mg/L
        "unit": "mg/L"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000, debug=True)
