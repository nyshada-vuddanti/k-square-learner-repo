# Tests one sentence of the IT guide: "PolicyMaster allows 60 calls per minute."
# It calls PolicyMaster 15 times in a row, and prints what happens to each call.
#
#   python3 check_limit.py
#
# It only reads. It takes about 15 seconds.
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

URL = "http://localhost:8003/policy?no=MM-POL-23310"

ok = refused = 0
for n in range(1, 16):
    start = time.time()
    try:
        with urllib.request.urlopen(URL, timeout=10):
            ok += 1
            print(f"Call {n:2}: answered in {time.time() - start:.1f} s")
    except urllib.error.HTTPError as error:
        refused += 1
        reason = ET.fromstring(error.read().decode()).findtext("TEXT")
        print(f"Call {n:2}: refused ({error.code}): {reason}")
    except urllib.error.URLError:
        print("No answer from PolicyMaster. Are the systems running? Run: bash start-systems.sh")
        raise SystemExit(1)

print(f"\n{ok} calls answered, {refused} refused, in less than one minute.")
print("Calls made in the last minute count too. For a clean count, wait one minute and run it again.")
