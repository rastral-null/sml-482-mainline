#!/usr/bin/env python3
"""HTTP POST catcher: saves any uploaded file into ./dumps/"""
import http.server, os, sys

OUT = "/var/home/vitaliy/sml-482-mainline/dumps"
os.makedirs(OUT, exist_ok=True)

class C(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        name = os.path.basename(self.path.strip("/")) or "upload.bin"
        path = os.path.join(OUT, name)
        n = 0
        with open(path, "wb") as f:
            while True:
                chunk = self.rfile.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                n += len(chunk)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
        print(f"[catcher] saved {path} ({n} bytes)", flush=True)
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"hi")
    def log_message(self, *a):
        pass

http.server.HTTPServer(("0.0.0.0", 8000), C).serve_forever()
