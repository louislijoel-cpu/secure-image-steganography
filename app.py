import os
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from crypto_utils import encrypt_message, decrypt_message
from stego_utils import hide_data, extract_data, get_capacity
from compare_utils import compare_images

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/hide", methods=["POST"])
def hide():
    try:
        image_file = request.files["image"]
        message = request.form["message"]
        password = request.form["password"]

        if not image_file or not message or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("home"))

        filename = secure_filename(image_file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        image_file.save(input_path)

        encrypted = encrypt_message(message, password)
        output_filename = "stego_" + filename
        if not output_filename.lower().endswith(".png"):
            output_filename = os.path.splitext(output_filename)[0] + ".png"
        output_path = os.path.join(UPLOAD_FOLDER, output_filename)

        hide_data(input_path, encrypted, output_path)

        return send_file(output_path, as_attachment=True)

    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("home"))

@app.route("/extract", methods=["POST"])
def extract():
    try:
        image_file = request.files["stego_image"]
        password = request.form["password"]

        if not image_file or not password:
            flash("Please provide both the image and the password.")
            return redirect(url_for("home"))

        filename = secure_filename(image_file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        image_file.save(input_path)

        extracted_bytes = extract_data(input_path)
        decrypted = decrypt_message(extracted_bytes, password)

        return render_template("index.html", extracted_message=decrypted)

    except Exception as e:
        flash(f"Error: Could not extract/decrypt. Wrong password? ({e})")
        return redirect(url_for("home"))

@app.route("/compare", methods=["POST"])
def compare():
    try:
        original_file = request.files["original_image"]
        stego_file = request.files["stego_image_compare"]

        original_path = os.path.join(UPLOAD_FOLDER, secure_filename(original_file.filename))
        stego_path = os.path.join(UPLOAD_FOLDER, secure_filename(stego_file.filename))
        original_file.save(original_path)
        stego_file.save(stego_path)

        metrics = compare_images(original_path, stego_path)
        return render_template("index.html", metrics=metrics)

    except Exception as e:
        flash(f"Error comparing images: {e}")
        return redirect(url_for("home"))

if __name__ == "__main__":
       port = int(os.environ.get("PORT", 5000))
       app.run(host="0.0.0.0", port=port, debug=False)