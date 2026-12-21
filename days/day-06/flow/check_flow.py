"""Tests the new claim flow in flow.py. Run it from the day-06 folder:  python3 flow/check_flow.py

Each line below is one test: a move someone tries, and what SHOULD happen.
PASS means flow.py gives the expected answer. FAIL means a blank or a rule is still missing.
"""
from flow import can_move

# (from state, to state, who tries it, claim amount in rupees, should it be allowed?)
TESTS = [
    ("Received",             "Ready for assessment", "code",   50000,  True),
    ("Received",             "Documents incomplete", "AI",     50000,  True),
    ("Documents incomplete", "Ready for assessment", "code",   50000,  True),
    ("Ready for assessment", "Approved",             "person", 80000,  True),
    ("Ready for assessment", "Approved",             "AI",     80000,  False),
    ("Ready for assessment", "Approved",             "person", 250000, False),
    ("Ready for assessment", "Awaiting supervisor",  "code",   250000, True),
    ("Ready for assessment", "Awaiting supervisor",  "code",   60000,  False),
    ("Ready for assessment", "Awaiting supervisor",  "code",   100000, False),
    ("Ready for assessment", "Approved",             "person", 100000, True),
    ("Awaiting supervisor",  "Ready for assessment", "person", 250000, True),
    ("Approved",             "Paid",                 "code",   80000,  True),
    ("Approved",             "Paid",                 "AI",     80000,  False),
    ("Received",             "Paid",                 "code",   5000,   False),

    # YOUR TEST: add one line here for the move that must never happen (Job 2).
    ("Ready for assessment", "Paid",                 "person", 50000,  False),
]

passed = 0
for from_state, to_state, who, amount, expected in TESTS:
    allowed, reason = can_move(from_state, to_state, who, amount)
    result = "PASS" if allowed == expected else "FAIL"
    passed += result == "PASS"
    expect = "allowed" if expected else "refused"
    print(f"{result}  {from_state} -> {to_state}, by {who}, Rs {amount}: expected {expect}, got: {reason}")

print(f"\n{passed} of {len(TESTS)} tests pass.")
