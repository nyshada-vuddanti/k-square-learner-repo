# Stand-in for CustomerHub, Meridian's customer records system (a CRM).
# It pretends to be the real system, so that everyone in class gets the same answers.
# At a real client you would not see this code. Started by start-systems.sh, on port 8002.
#
#   GET /customers/CUST-5104   one customer, as JSON
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CUSTOMERS = json.loads((Path(__file__).parent / "data" / "customers.json").read_text())


class CustomerHub(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 2 and parts[0] == "customers" and parts[1] in CUSTOMERS:
            self.reply(200, CUSTOMERS[parts[1]])
        else:
            self.reply(404, {"error": "not found", "path": self.path})

    def reply(self, code, body):
        data = json.dumps(body, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8002
    ThreadingHTTPServer(("127.0.0.1", port), CustomerHub).serve_forever()
