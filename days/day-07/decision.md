# Decision: commit, change or stop

Write this for the COO. She has five minutes. Start with the answer.

1. **My recommendation (one word: commit, change or stop), and the reason in one sentence:**

**Change.** The structure works — a senior handler picked the right claim first and the prototype refused to let her approve a claim with a missing paper — but the AI's amounts cannot be trusted yet, so the bill check must change before any handler relies on it.

2. **What the handler showed us:** two things that worked, and the one that must change first.

- **Worked:** the inbox order. She picked C-1204, the longest-waiting claim with all its papers, without hesitating — exactly the claim the rules put first.
- **Worked:** the refusal. On C-1210 (missing repair estimate) there was no Approve button at all. Her words: "That's the first thing today that behaves the way I'd want… something that stops me doing something stupid at 4 in the evening."
- **Must change first:** the AI's amounts. On C-1204 the AI said the bill was Rs 1,45,000; the bill says Rs 1,30,350 — it copied the customer's asking price and the screen called it a match. Her words: "If I'd trusted the green box, that much extra goes out the door with my signature on it."

3. **Three checks before we spend money** (answer each in one line, or write who you would ask)
   - Is faster claims handling one of the company's top 5 priorities? — The COO commissioned the Day 6 time study and personally sponsored this prototype, so it is at least a COO-level priority; ask her to rank it in the meeting. If it is not top 5, the prototype waits.
   - Can the COO approve what we need, such as the new supervisor rule, or is it someone else's decision? — Yes for the supervisor rule: it is the company's own written procedure, currently ignored (the supervisor signed 166 claims of Rs 1 lakh or less in November). Enforcing it is a claims-operations decision the COO owns. The AI summary and the bill check need a named sign-off owner — ask her who that is (underwriting/IT).
   - Are we fixing the real bottleneck, the part that slows everything down? — Yes. Day 6: of the 193 minutes, 116 are waiting (60%), only 77 are work. Both changes attack the waiting (no retyping step, supervisor only above Rs 1 lakh), and the AI summary shrinks the reading work.

4. **The outcome statement.** Fill in: *Reduce* ____ *from* ____ *to* ____ *for* ____ *by* ____ *, without* ____.

Reduce the average handling time from 193 minutes to 135 minutes for claims without missing documents by 31 March 2027, without removing the handler's check of the bill or the supervisor's sign-off above Rs 1,00,000.

Why 135 and not the 111 from Day 6: the 111-minute best case assumes the waiting time before a removed step disappears too, and the Day 6 honest limit says the real saving will be smaller. Promising 135 is the careful promise that leaves room.

5. **What the first real version must do:** three rules from your feedback log (one if you are short of time).

1. Amounts are checked against the bill's own text, never against a second AI number. A claim that fails the bill check cannot be decided. (C-1204)
2. "Document received" records which document arrived before the claim moves to Ready for assessment. (C-1210)
3. Claims the machine cannot verify (bill not found, or a policy flag such as a waiting period) sit apart from the clean queue, and the flag shows the dates, not just the instruction. (C-1208)

6. **What is not built yet:** what the prototype only pretends to do.

- Payment by Finance — the Approved screen says so explicitly.
- Nothing is saved — refresh resets every claim to its starting status.
- No real email — "Ask customer for the missing document" only shows a note on screen.
- No real AI — no model is called; the "AI answers" are sample data typed in advance.
- The supervisor is a label — Prakash has no login, no queue, no record of what he approved.
- The bill is never read — the prototype compares two AI numbers, which is exactly the flaw the handler found.
