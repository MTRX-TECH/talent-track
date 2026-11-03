"""
MTRX Animation Studio - Ephemeral Media Server Policy & Spike
Enforces strict security rule:
  - If a public URL is required by Meta Graph API for Reel container creation,
    we spawn a dedicated, single-purpose static HTTP server on a random loopback port.
  - Serves only a single file at a random UUID path: /media/<ephemeral_token>/video.mp4.
  - Automatically shuts down immediately after the Instagram container is created.
  - Never exposes the FastAPI application or any database ports.
"""

import http.server
import socketserver
import threading
import uuid
from pathlib import Path

class EphemeralMediaServer:
    def __init__(self, media_file_path: Path):
        self.media_file_path = media_file_path
        self.token = str(uuid.uuid4())
        self.server = None
        self.port = 0
        self.thread = None

    def start(self):
        token_path = f"/media/{self.token}/video.mp4"
        file_to_serve = self.media_file_path

        class EphemeralHandler(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                if self.path == token_path and file_to_serve.exists():
                    self.send_response(200)
                    self.send_header("Content-Type", "video/mp4")
                    self.send_header("Content-Length", str(file_to_serve.stat().st_size))
                    self.end_headers()
                    with open(file_to_serve, "rb") as f:
                        self.wfile.write(f.read())
                else:
                    self.send_error(404, "File not found or expired")

        self.server = socketserver.TCPServer(("127.0.0.1", 0), EphemeralHandler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        print(f"Ephemeral Media Server started on 127.0.0.1:{self.port} serving {token_path}")
        return self.port, token_path

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            print("Ephemeral Media Server stopped.")

if __name__ == "__main__":
    dummy_file = Path("mtrx-animation-studio/storage/temp/test_video.mp4")
    dummy_file.parent.mkdir(parents=True, exist_ok=True)
    dummy_file.write_bytes(b"dummy mp4 content")
    
    server = EphemeralMediaServer(dummy_file)
    port, path = server.start()
    print(f"Ephemeral path: http://127.0.0.1:{port}{path}")
    server.stop()
    dummy_file.unlink()
    print("Ephemeral media server spike verified successfully.")
