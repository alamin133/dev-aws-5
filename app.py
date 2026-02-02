from flask import Flask, request, redirect
import boto3
import os
print("new")
app = Flask(__name__)

# get bucket name from environment variable
BUCKET = os.environ.get("BUCKET_NAME")

# connect to S3
s3 = boto3.client("s3")


@app.route("/")
def home():
    response = s3.list_objects_v2(Bucket=BUCKET)

    files = []
    if "Contents" in response:
        for obj in response["Contents"]:
            files.append(obj["Key"])

    html = """
    <h2>S3 File Upload App</h2>
    <form action="/upload" method="post" enctype="multipart/form-data">
        <input type="file" name="file">
        <button type="submit">Upload</button>
    </form>
    <h3>Files:</h3>
    <ul>
    """

    for f in files:
        html += f"<li>{f}</li>"

    html += "</ul>"
    return html


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return "No file part", 400

    file = request.files["file"]

    # user didn’t select a file
    if file.filename is None or file.filename.strip() == "":
        return "No file selected", 400

    s3.upload_fileobj(file, BUCKET, file.filename)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
