from flask import Flask, render_template, request
import os
from werkzeug.utils import secure_filename
from analyzer import analyze_contract

app = Flask(__name__)

# upload folder setup
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["ALLOWED_EXTENSIONS"] = {"txt", "pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "file" not in request.files:
        return "No file selected"

    file = request.files["file"]

    if file.filename == "":
        return "Please choose a file"

    if not allowed_file(file.filename):
        return "Only PDF or TXT files allowed"

    filename = secure_filename(file.filename)
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    file.save(path)

    result = analyze_contract(path)

    return render_template("result.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
