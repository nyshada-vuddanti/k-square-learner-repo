# Day 7 notes: would a handler really use it?

**The task in one line:** Meridian Mutual's COO likes the AI claims flow but is not sure her handlers will use it. I built the three screens (Job A), let a handler — played by an AI chat — try them (Job B), turned her corrections into rules and test cases (Job C), made the one change that mattered most and re-tested it (Job D), and answered commit / change / stop with numbers (Job E), then wrote the field report.

**Where we worked:** the prototype was built on the AI Studio Build page (Gemini agent) from `build-prompt.txt` with the three blanks filled in; the handler test ran in an AI chat set up with `handler-card.md`; the worksheets live in the local repo (`k-square-learner-repo/days/day-07`) and were pushed to the GitHub fork.

---

## Job A — the three screens

**The three blanks I filled in the brief:**

- **Screen 1 (order):** show first the claims that are ready for assessment with all documents and matching amounts, longest wait on top.
- **Screen 2 (what she must always see):** the amount claimed and the amount on the bill side by side, with the customer's documents next to them.
- **The rules:** above Rs 1,00,000 the Approve button must say "Approve and send to Supervisor", and the claim moves to Awaiting supervisor — never straight to Approved.

**What the tool built:** exactly the six files the brief demands (`App.tsx` for state, three screen components, `utils/claimRules.ts` holding `SUPERVISOR_LIMIT = 100000` and `allowedActions(claim)`, `data/claims.ts` unchanged). No login, no database, no AI calls — the "AI answers" are the pre-typed `ai_answer` fields in the data, and customer text is rendered as plain text so emails can never act as instructions.

**My 9-item self-check — ticked only after clicking each one:**

| Check | Result |
|---|---|
| C-1204 tops the ready group (longest wait, papers complete) | ✅ |
| C-1202 / C-1205 / C-1210 in their own group, each row naming the missing paper | ✅ |
| C-1204 shows both amounts and the customer's documents | ✅ |
| The AI answer is labelled "AI draft: please check" | ✅ |
| C-1210 shows no Approve button | ✅ |
| C-1204 → "Approve and send to Supervisor" → lands in Awaiting supervisor, not Approved | ✅ |
| C-1201 (Rs 38,500) shows plain Approve / Reject for the handler alone | ✅ |
| Reject asks for a reason before it acts | ✅ |
| Banner "Prototype: made-up claims, nothing is saved" on every screen | ✅ |

**Saved for the report:** the tool's weakest moment was answering a small change request with "already positioned, no files were changed, try refreshing" instead of checking the file — I verified against the actual screen and edited it myself.

---

## Job B — the handler test (Sunita, played by an AI chat)

**How it ran:** the handler card went into an AI chat; I showed one screen at a time and explained nothing (she answers explanations with "you will not be sitting next to me on Monday"). I did what she said she would click, and asked "what did you expect to see?" whenever she hesitated.

**The four card tasks:**

| Task | What she did | Result |
|---|---|---|
| Pick your first claim | C-1204, no hesitation — the longest-waiting claim with all its papers; noted C-1205 (30 h) and C-1202 (26 h) waited longer but cannot move while papers are missing | Screen 1 rule works |
| Open C-1204, check the bill | Added the bill's line items herself: 98,000 + 16,000 + 7,450 + 8,900 = **Rs 1,30,350**, not the 1,45,000 the AI claimed. "If I'd trusted the green box, that much extra goes out the door with my signature on it." | **The wrong AI answer, found by the user the screen was built for** |
| Open C-1210, try to approve | No Approve button exists. "The first thing today that behaves the way I'd want… something that stops me doing something stupid at 4 in the evening." She refused to click "Document received": one click makes an unverified claim walk back into the queue looking approvable | What worked + a correction |
| Open C-1208, is the waiting period easy to see? | Headline yes, proof no — she had to read the policy schedule herself. "The machine knew about the waiting period and still put the claim in my ready pile, dressed like the clean ones." | Correction |

**Her verdict:** "Would I use this on Monday? Maybe. Fix the bill check first."

**A testing lesson I caused myself:** the app keeps state between clicks. I had approved C-1204 earlier to capture a screenshot, and that "Approved" then appeared on the handler's screen. Reset before every test — for this prototype, refresh is the reset.

**AI chat takeaway (Job B):** you cannot test your own prototype — you know why everything is there. A tester set up with the user's rules finds the thing you built around.

---

## Job C — corrections become the specification

Kept only corrections that match Sunita's three rules on the card (order, bill, approval). Three went into `feedback-log.md`:

| # | Her words | The rule for the real version | Test case |
|---|---|---|---|
| 1 | "The green box says the figures match, but the bill says 1,30,350." | Amounts are checked against the bill's own text, never against a second AI number; a failed bill check blocks a decision | Open C-1204: AI says 1,45,000, bill says 1,30,350 → the screen must show a mismatch warning and must not sort the claim as matching |
| 2 | "One click and the claim is 'ready' with no paper in it." | "Document received" must record which document arrived before the claim moves to Ready for assessment | Open C-1210 → click Document received → the claim must not become Ready until the document is named |
| 3 | "The machine knew about the waiting period and still put the claim in my ready pile." | Claims the machine cannot verify (bill not found, policy flag) sit apart from the clean queue, and the flag shows the dates, not just the instruction | Inbox: C-1208's warning as prominent as the incomplete group; summary: 1 Oct → 20 Nov → 2-year rule side by side |

**The wrong AI answer (the required one):** C-1204 — the AI's `amount_on_bill_or_estimate_inr` (1,45,000) is the customer's asking price from her email; the bill's own text says 1,30,350. Lesson: **two AI numbers can agree and both be wrong** — the check must go to the source document, not to a second AI output.

---

## Job D — the one change

**Chosen by the handler's own verdict:** fix the bill check. The prototype cannot read the bill (no AI model is called), so the honest version of that fix is: never claim a match that nobody verified.

**The change request that worked (word for word in the report):** name the screen → quote the exact current text → say why it is wrong, with the C-1204 numbers → give the exact replacement sentence → "Change nothing else."

**Test case: PASS.** C-1204 and C-1201 now show the amber box "Both amounts come from the AI draft. No one has read the bill. Check the bill in the documents before deciding."; C-1207 and C-1208 keep their "not found" warning; nothing else changed. It worked on the first try — the same discipline that failed in the morning (a vague "move the points" request the tool refused to act on) worked once the request named the screen, the exact text, the reason and the scope.

**AI chat takeaway (Job D):** a good change request is a specification, not a wish. "Which screen, what I see, why it is wrong, exactly what I want, change nothing else."

---

## Job E — commit, change or stop

**Answer: Change.** The structure works — right claim first, refusal enforced by the buttons — but the AI's amounts cannot be trusted yet, so the bill check must change before any handler relies on it.

**The three checks (numbers from my Day 6 queries):**

- **Priority:** the COO commissioned the Day 6 time study and sponsored this prototype — at least a COO-level priority; ask her to rank it in the meeting.
- **Authority:** the supervisor rule is the company's own written procedure, currently ignored — the supervisor signed **166 claims of Rs 1 lakh or less** in November. Enforcing it is a claims-operations decision the COO owns; the AI summary needs a named sign-off owner.
- **Bottleneck:** of the 193 minutes, **116 are waiting (60%), only 77 are work**. Both changes attack the waiting (no retyping step, supervisor only above Rs 1 lakh); the AI summary shrinks the reading work.

**Outcome statement:** Reduce the average handling time from 193 minutes to 135 minutes for claims without missing documents by 31 March 2027, without removing the handler's check of the bill or the supervisor's sign-off above Rs 1,00,000. Why 135 and not Day 6's 111: the 111-minute best case assumes the waiting before a removed step disappears too, and my own honest limit says queues re-form downstream — 135 is the careful promise that leaves room.

**AI chat takeaway (Job E):** an outcome statement must carry a number, a baseline, a scope and a date — and the "without" clause is the guardrail that says what we will not sacrifice to hit it.
