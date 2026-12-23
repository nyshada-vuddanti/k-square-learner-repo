# Stand-in for ClaimDesk, Meridian's claims system (the system of record for claims).
# It pretends to be the real system, so that everyone in class gets the same answers.
# At a real client you would not see this code. Started by start-systems.sh, on port 8001.
#
#   GET /claims/C-1204   one claim, as JSON
#   GET /claims          the ids of all claims
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CLAIMS = json.loads((Path(__file__).parent / "data" / "claims.json").read_text())


class ClaimDesk(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if parts == ["claims"]:
            self.reply(200, {"claims": sorted(CLAIMS)})
        elif len(parts) == 2 and parts[0] == "claims" and parts[1] in CLAIMS:
            self.reply(200, CLAIMS[parts[1]])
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
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8001
    ThreadingHTTPServer(("127.0.0.1", port), ClaimDesk).serve_forever()
