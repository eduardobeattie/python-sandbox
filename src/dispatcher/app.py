import os

import requests
from flask import Flask, request, jsonify


def clean_directory(path):
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            os.remove(os.path.join(root, name))
        for name in dirs:
            os.rmdir(os.path.join(root, name))


app = Flask(__name__)


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/run", methods=["POST"])
def run_script():
    request_json = request.get_json()
    script = request_json["script"]
    with open("/tasks/1/script.py", "w") as f:
        f.write(script)

    files = request_json.get("files", [])

    if files:
        try:
            os.mkdir("/tasks/1/data")
        except FileExistsError:
            clean_directory("/tasks/1/data")

    for url in files:
        filename = url.split("/")[-1]
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(f"/tasks/1/data/{filename}", "wb+") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)

    r = requests.get("http://sandbox_executor_1:80", timeout=60)

    clean_directory("/tasks/1")
    return jsonify({"output": r.text})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
