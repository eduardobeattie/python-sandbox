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
    script = request.get_json()["script"]
    with open("/tasks/1/script.py", "w") as f:
        f.write(script)
    r = requests.get("http://sandbox_executor_1:80", timeout=60)
    clean_directory("/tasks/1")
    return jsonify({"output": r.text})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
