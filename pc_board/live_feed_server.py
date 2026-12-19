import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FEED_FILE = os.path.join(os.path.dirname(__file__), "live_charts.json")

DEFAULT_FEED = {
    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "year": "2026",
    "markets": {
        "KALYAN": {"latest": "567-28-125", "append_line": "2026-W07: 567-28-125"},
        "MAIN BAZAR": {"latest": "238-19-450", "append_line": "2026-W07: 238-19-450"},
        "MILAN DAY": {"latest": "149-40-370", "append_line": "2026-W07: 149-40-370"}
    }
}

def load_feed():
    if not os.path.exists(FEED_FILE):
        with open(FEED_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_FEED, f, indent=2)
    with open(FEED_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

class FeedHandler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.split("?")[0] in ("/live_charts.json", "/feed"):
            payload = load_feed()
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._cors()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self._cors()
            self.end_headers()

    def do_POST(self):
        if self.path.split("?")[0] == "/update":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8", errors="replace")
            data = json.loads(raw)
            data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(FEED_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            body = json.dumps({"ok": True, "updated_at": data["updated_at"]}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._cors()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self._cors()
            self.end_headers()

if __name__ == "__main__":
    host, port = "0.0.0.0", 8787
    print(f"Live JSON Feed Server running at http://{host}:{port}/live_charts.json")
    ThreadingHTTPServer((host, port), FeedHandler).serve_forever()
