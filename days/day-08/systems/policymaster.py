# Stand-in for PolicyMaster, Meridian's policy system from 2009 (a legacy system).
# It pretends to be the real system, so that everyone in class gets the same answers.
# At a real client you would not see this code. Started by start-systems.sh, on port 8003.
#
#   GET /policy?no=MM-POL-23310   one policy, as XML
#
# Like many old systems, it is slow (about 1 second per call), answers in XML, writes dates
# as DD/MM/YYYY, and refuses calls when too many arrive in one minute.
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from xml.sax.saxutils import escape

POLICIES = json.loads((Path(__file__).parent / "data" / "policies.json").read_text())
LIMIT_PER_MINUTE = 10
SECONDS_PER_CALL = 1.0
_calls = []
_lock = threading.Lock()


def policy_xml(p):
    members = "".join(f"<member>{escape(m)}</member>" for m in p["members"])
    waits = "".join(f'<wait cover="{escape(w["cover"])}" months="{w["months"]}"/>' for w in p["waiting_periods"])
    return (
        '<?xml version="1.0"?>\n<POLICY_RESPONSE>\n'
        f"  <POLICY_NO>{p['number']}</POLICY_NO>\n"
        f"  <HOLDER>{escape(p['holder'])}</HOLDER>\n"
        f"  <PRODUCT>{escape(p['product'])}</PRODUCT>\n"
        f"  <STATUS>{p['status']}</STATUS>\n"
        f"  <START_DATE>{p['start_date']}</START_DATE>\n"
        f"  <SUM_INSURED>{p['sum_insured']}</SUM_INSURED>\n"
        f"  <MEMBERS>{members}</MEMBERS>\n"
        f"  <WAITING_PERIODS>{waits}</WAITING_PERIODS>\n"
        "</POLICY_RESPONSE>\n"
    )


class PolicyMaster(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            return self.reply(200, "<OK/>\n")  # used by start-systems.sh; not counted
        with _lock:
            now = time.time()
            _calls[:] = [t for t in _calls if now - t < 60]
            refused = len(_calls) >= LIMIT_PER_MINUTE
            if not refused:
                _calls.append(now)
        if refused:
            return self.reply(429, '<?xml version="1.0"?>\n<ERROR><CODE>E-LIMIT</CODE><TEXT>TOO MANY CALLS. TRY LATER.</TEXT></ERROR>\n')
        time.sleep(SECONDS_PER_CALL)
        number = parse_qs(url.query).get("no", [""])[0]
        if url.path == "/policy" and number in POLICIES:
            self.reply(200, policy_xml(POLICIES[number]))
        else:
            self.reply(404, '<?xml version="1.0"?>\n<ERROR><CODE>E-404</CODE><TEXT>POLICY NOT FOUND</TEXT></ERROR>\n')

    def reply(self, code, text):
        data = text.encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/xml")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8003
    ThreadingHTTPServer(("127.0.0.1", port), PolicyMaster).serve_forever()
