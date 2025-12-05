from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import os


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        process = subprocess.Popen(
            ["python", "script.py"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        output = process.communicate()[0]
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(output)


if __name__ == "__main__":
    os.chdir("/task")
    server_address = ("", 80)
    httpd = HTTPServer(server_address, RequestHandler)
    httpd.serve_forever()
