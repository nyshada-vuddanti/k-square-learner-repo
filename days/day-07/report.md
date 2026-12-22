# Day 7 field report: would a handler use it?

Written for the COO of Meridian Mutual and her claims team. You did not see the test, so here is how it ran: I built a three-screen claims prototype with an AI coding tool, then a senior handler — played by an AI chat set up with Sunita's rules (12 years on the desk, 25 claims waiting, and the three rules she works by: the oldest complete claim first, every amount must match the bill, and nobody approves while a paper is missing) — went through it screen by screen. I described each screen and did what she said she would click.

---

## 1. Summary for the COO (4 to 6 lines)

**Change.** The structure of the prototype worked: she picked the right claim first, and the prototype refused to let her approve a claim whose paper was missing — that was, in her words, "the first thing today that behaves the way I'd want." But she caught the AI quoting the wrong bill amount: on C-1204 the hospital bill says Rs 1,30,350, the AI said Rs 1,45,000, and the screen called it a match. She would use it on Monday only after the machine checks amounts against the bill's own text. We made that one change, re-tested it, and it held.

## 2. What we showed

Everything below is a prototype: ten made-up claims, nothing is saved (a refresh resets every claim), no real AI model is called — the "AI answers" are sample data typed in advance — and no money moves.

1. **Claims inbox.** Ten claims in four groups: ready claims first with the longest-waiting complete claim on top; claims with missing papers below, each row naming the missing paper; then claims waiting for Prakash, then decided claims.
2. **AI summary.** The AI's draft summary, labelled "AI draft: please check", with the amount claimed and the amount on the bill side by side, the missing documents, the points for the handler — and the customer's own documents next to them so the draft can be checked against the source.
3. **Decision.** Only the buttons the claim's status allows: a claim above Rs 1,00,000 shows "Approve and send to Supervisor", a claim with a missing paper shows only the two document buttons, and an approved claim says "Payment by Finance: not built yet."

## 3. What the handler corrected

| What she said | The rule for the real version | Test case |
|---|---|---|
| "The green box says the figures match, but the bill says 1,30,350. The machine copied the customer's asking price and called it the bill." | Amounts must be checked against the bill's own text, never against a second AI number. A claim that fails the bill check cannot be decided. | Open C-1204: the AI says the bill is Rs 1,45,000, the bill says Rs 1,30,350. The screen must show a mismatch warning, and C-1204 must not be sorted as a matching claim. |
| "One click and the claim is 'ready' with no paper in it. Your machine should ask me what arrived." | "Document received" must record which document arrived before the claim moves to Ready for assessment. | Open C-1210, click "Document received". The claim must not become Ready for assessment until the received document is named. |
| "The machine knew about the waiting period and still put the claim in my ready pile, dressed like the clean ones. And the bill is 'not found' — three lakh forty thousand on the customer's word." | A claim the machine cannot verify (bill not found, or a policy flag such as a waiting period) must not sit in the ready queue looking like a clean claim. The flag must show the dates, not just the instruction. | Open the inbox: C-1208's warning must be as prominent as the incomplete group. Open C-1208: the flag must show 1 Oct 2026 → 20 Nov 2026 → the 2-year rule side by side, without reading the policy document. |

## 4. One wrong AI answer

C-1204 (Meena Pillai, emergency appendix surgery, Rs 1,45,000 claimed). The AI's answer said the amount on the bill was Rs 1,45,000 — the same figure the customer asked for in her email. The hospital bill's own text says NET PAYABLE **Rs 1,30,350** (surgery 98,000 + room 16,000 + medicines 7,450 + investigations 8,900). The AI had copied the customer's asking price and called it the bill, and the screen showed the two amounts as a green "match". The real version compares the claimed amount against the bill's own text, and if they differ — or nobody has read the bill — a person must check the bill before the claim can be decided. In the prototype we changed the box to say: "Both amounts come from the AI draft. No one has read the bill. Check the bill in the documents before deciding."

## 5. The outcome statement

Reduce the average handling time from 193 minutes to 135 minutes for claims without missing documents by 31 March 2027, without removing the handler's check of the bill or the supervisor's sign-off above Rs 1,00,000.

Why 135 and not the 111 minutes from my Day 6 analysis: the 111-minute best case assumes the waiting time before a removed step disappears too, and my Day 6 report flagged that honest limit — queues would re-form downstream. 135 is the careful promise that leaves room.

## 6. How I used the AI coding tool

- **One thing it got wrong or left out, and how I found it:** when I asked for one small change on the AI summary screen, the tool replied "already positioned, no files were changed, try refreshing" without checking the file, and I ended up making the edit myself. I found it by comparing the tool's claim against the actual screen. A second lesson the same day: the app keeps state between clicks, so an approval I had made earlier to capture a screenshot later appeared on the handler's screen — reload the preview before showing any screen to a tester.
- **The change request that worked best, word for word:** "On the AI summary screen, under 'Amount claimed' and 'Amount in the bill', the box says 'Draft figures match. Confirm against the bill in the documents before deciding.' in green. Both amounts come from the AI draft — nobody has read the bill, and the AI's bill figure can be wrong: on C-1204 the bill says Rs 1,30,350 while the AI says Rs 1,45,000. Change the box for every claim that shows two amounts: never say the figures match. Replace the green text with: 'Both amounts come from the AI draft. No one has read the bill. Check the bill in the documents before deciding.' Show it in a neutral warning colour, not green. Claims whose bill amount is 'not found' keep their current warning. Change nothing else."
