# Feedback log: what the handler taught us

One row for each stop, surprise or correction. Write it in the handler's own words first, then turn it into a rule.

**Handler played by:** an AI chat, using the handler card   **Version tested:** my own

| # | Claim and screen | What she did or said (her words) | The rule for the real version | Test case: open, do, must happen |
|---|---|---|---|---|
| Example | C-1210, decision | "It lets me approve without an estimate?" | While a document is missing, no one can approve | Open C-1210, go to the decision screen. There is no Approve button |
| 1 | C-1204, AI summary | "The green box says the figures match, but the bill says 1,30,350. The machine copied the customer's asking price and called it the bill." | Amounts must be checked against the bill's own text, never against a second AI number. A claim that fails the bill check must not be decided, and must not be sorted as a matching claim | Open C-1204: the AI says the bill is Rs 1,45,000, the bill says Rs 1,30,350. The screen must show a mismatch warning, and C-1204 must not sit at the top as a matching claim |
| 2 | C-1210, decision | "One click and the claim is 'ready' with no paper in it. Your machine should ask me what arrived." | "Document received" must record which document arrived before the claim moves to Ready for assessment | Open C-1210, click "Document received". The claim must not become Ready for assessment until the received document is named |
| 3 | C-1208, AI summary and inbox | "The machine knew about the waiting period and still put the claim in my ready pile, dressed like the clean ones. And the bill is 'not found' — three lakh forty thousand on the customer's word." | A claim the machine cannot verify (bill not found, or a policy flag such as a waiting period) must not sit in the ready queue looking like a clean claim. The flag must show the dates, not just the instruction | Open the inbox: C-1208's warning must be as prominent as the incomplete group. Open C-1208: the flag must show 1 Oct 2026 → 20 Nov 2026 → 2-year rule side by side, without reading the policy document |

**The wrong AI answer she found, and what the real version will do about it:**

C-1204: the AI's answer says `amount_on_bill_or_estimate_inr` = 1,45,000. The bill's own text says NET PAYABLE Rs 1,30,350 (98,000 + 16,000 + 7,450 + 8,900). The AI took the customer's email number ("please reimburse Rs 1,45,000") as the bill. The real version will compare the claimed amount against the bill's own text — and if they differ, or the bill has not been read, a person must check the bill before the claim can be decided.

**The one change I made (Job D), and the result of my test case:**

The correction that mattered most to the handler: the amounts box. I asked the Build page, word for word: "On the AI summary screen, under 'Amount claimed' and 'Amount in the bill', the box says 'Draft figures match. Confirm against the bill in the documents before deciding.' in green. Both amounts come from the AI draft — nobody has read the bill, and the AI's bill figure can be wrong: on C-1204 the bill says Rs 1,30,350 while the AI says Rs 1,45,000. Change the box for every claim that shows two amounts: never say the figures match. Replace the green text with: 'Both amounts come from the AI draft. No one has read the bill. Check the bill in the documents before deciding.' Show it in a neutral warning colour, not green. Claims whose bill amount is 'not found' keep their current warning. Change nothing else."

Result of my test case: PASS. C-1204: the green "Draft figures match" box is gone; the box now shows the amber warning "Both amounts come from the AI draft. No one has read the bill. Check the bill in the documents before deciding." C-1201: same neutral box, no green. C-1207 and C-1208: still show "not found" with their warning. Nothing else changed on the screens.
