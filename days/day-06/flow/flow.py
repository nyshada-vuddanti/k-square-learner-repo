"""Meridian's new claim flow, written as code.

A state machine is a list of states and a list of allowed moves between them.
Anything that is not on the list is refused. That is what makes it safe:
the software, not a person's memory, stops a claim from jumping to "Paid".

You fill in the blanks marked TODO. Then run:  python3 flow/check_flow.py
"""

STATES = [
    "Received",
    "Documents incomplete",
    "Ready for assessment",
    "Awaiting supervisor",
    "Approved",
    "Rejected",
    "Paid",
]

# Claims above this amount need the supervisor. Claims of this amount or less do not.
SUPERVISOR_LIMIT_INR = 100000

# Every allowed move: (from state, to state, who may trigger it).
# "Who" is written in brackets, like ("code",) or ("code", "AI"),
# because some moves can be triggered by more than one kind:
#   "person" = a human decides. Use it for money and approvals.
#   "code"   = a fixed rule in the software, for a plain fact (a document arrived, Finance confirmed).
#   "AI"     = a model reads messy text and suggests the move. Never for approving or paying.
ALLOWED_MOVES = [
    ("Received",             "Documents incomplete", ("code", "AI")),
    ("Received",             "Ready for assessment", ("code", "AI")),
    ("Documents incomplete", "Ready for assessment", ("code",)),     # TODO 1: who moves it when the missing document arrives?
    ("Ready for assessment", "Approved",             ("person",)),     # TODO 2: who approves a claim of Rs 1 lakh or less?
    ("Ready for assessment", "Awaiting supervisor",  ("code",)),
    ("Ready for assessment", "Rejected",             ("person",)),
    ("Awaiting supervisor",  "Approved",             ("person",)),
    ("Awaiting supervisor",  "Ready for assessment", ("person",)),     # TODO 3: who sends a claim back?
    ("Approved",             "Paid",                 ("code",)),     # TODO 4: who moves it when Finance confirms the payment?
]


def can_move(from_state, to_state, who, amount_inr):
    """Says whether one move is allowed. Returns (True or False, the reason in plain words)."""

    # Rule 1: both states must exist.
    if from_state not in STATES or to_state not in STATES:
        return False, "unknown state"

    # Rule 2: the move must be on the list, and this kind of trigger must be allowed for it.
    for allowed_from, allowed_to, allowed_who in ALLOWED_MOVES:
        if allowed_from == from_state and allowed_to == to_state:
            if isinstance(allowed_who, str):  # ("code") without the comma still works
                allowed_who = (allowed_who,)
            if who not in allowed_who:
                return False, f"{who} may not trigger this move"
            break
    else:  # the loop ended without finding the move
        return False, "this move is not in the flow"

    # Rule 3: a big claim may not skip the supervisor.
    if from_state == "Ready for assessment" and to_state == "Approved" and amount_inr > SUPERVISOR_LIMIT_INR:
        return False, "above Rs 1 lakh: it must go to the supervisor first"

    # Rule 4: a small claim must never wait for the supervisor.
    if from_state == "Ready for assessment" and to_state == "Awaiting supervisor" and amount_inr <= SUPERVISOR_LIMIT_INR:
        return False, "Rs 1 lakh or less: it does not need the supervisor"

    return True, "allowed"
