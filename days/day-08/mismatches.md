# Where the IT guide and the systems do not match

The IT guide has three mistakes. We found the first one together in class. Find the other two this afternoon.

For each one, write what the guide says, what you saw (with the command you ran), and what would go wrong if we trusted the guide.

## Mismatch 1: the finance amount (found in class)

- **The guide says:** the `amount` column in the nightly finance file is in rupees ("for example 14800").
- **What I saw (and the command):** the amounts are in paise, not rupees. `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv` shows `1845000`, and our program shows the same payment as **Rs 18,450** (1845000 paise = 18450 rupees). A premium of Rs 18,45,000 against a sum insured of Rs 5,00,000 would make no sense; Rs 18,450 against Rs 5,00,000 does.
- **What would go wrong if we trusted the guide:** every premium would look 100 times too big. The "premium paid?" check would always fail (or, if someone "fixed" it by hand, numbers on the page would be nonsense), and any report or total we build from this file would be wrong by a factor of 100.

## Mismatch 2: the copied policy start date in CustomerHub

- **System:** CustomerHub (the CRM), field `policy_start` — a copy of PolicyMaster's start date.
- **The guide says:** "This date is a copy taken from PolicyMaster, and IT keeps it up to date, so the two systems always show the same start date. You can read it from either one."
- **What I saw (and the command):** for claim C-1208 (`python3 pull_claim.py C-1208`, policy MM-POL-28807), CustomerHub says `Policy start: 2021-10-01` and PolicyMaster says `Policy start: 01/10/2026`. The dates are five years apart, not the same. The guide was right about the formats (CustomerHub writes YYYY-MM-DD, PolicyMaster writes DD/MM/YYYY) but wrong about the values matching.
- **What would go wrong if we trusted the guide:** a handler who reads the start date from CustomerHub would think Sneha's policy is over 5 years old, so the 24-month waiting period for joint replacement would look satisfied, and she would approve a Rs 3,40,000 claim that PolicyMaster says is not payable (the policy started about 7 weeks before the surgery). The finance file backs this up: the first premium for MM-POL-28807 was paid on 01/10/2026, the same day PolicyMaster says the policy started. One stale copy costs Meridian Rs 3,40,000.

## Mismatch 3: the PolicyMaster call limit

- **System:** PolicyMaster (the old policy system).
- **The guide says:** "Call limit: 60 calls per minute for all users together."
- **What I saw (and the command):** `python3 check_limit.py` (15 read-only calls in a row). After waiting a minute for a clean count: **10 calls answered, then refusals** — call 11 onwards got `429: TOO MANY CALLS. TRY LATER.` In an earlier run that shared the minute with my other claim pulls, refusals started at call 6, which also shows the limit is shared across everything calling in that minute.
- **What would go wrong if we trusted the guide:** on a busy Monday morning, 25 handlers plus the branch offices share this limit. If our program believed it had 60 calls a minute and called PolicyMaster for every page view, it would burn the real quota of about 10 in the first seconds, get refused from then on, and — worse — take the quota away from the branch offices and handlers who were using PolicyMaster first. Our pages would show errors, and people who never asked for our program would be locked out of their own system.
