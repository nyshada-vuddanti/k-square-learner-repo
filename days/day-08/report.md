# Day 8 field report: Meridian's systems

Copy this template, fill it in with your own words, and hand it in as `days/day-08/report.md` in your fork.

Write it for the COO of Meridian Mutual. She knows claims very well. She does not know the IT systems in detail.

**Rules:**

- Plain words first. Explain a technical term the first time you use it.
- Every fact comes from a command you ran or from the IT guide. Say which.
- You may use AI to check your understanding. You must be able to explain every sentence without it.

---

## 1. Summary for the COO (4 to 6 lines)

What did you learn about the systems behind the claims team? What is the one thing she should know before we build?

> The claims team's four systems each keep their own copy of the truth, and two of the copies disagree with the original. Our test program can now pull one claim from all four onto one page and end with a policy check that says OK or STOP. The one thing to know before we build: the IT guide we were given is out of date in three places — money units, policy dates, and how often we may ask the policy system a question. We found all three by testing, and we have asked IT to confirm the corrections. If we had built on the guide as written, we would have paid out claims wrongly and disturbed the branch offices.

## 2. The four systems, in one line each

> **ClaimDesk** (Claims Operations): the claims system — one web call per claim gives type, amount, dates and status; we checked claims C-1201 to C-1208 against it.
> **CustomerHub** (Sales and Service): the customer records system — names, cities and phones, plus a copied policy start date that turns out to be stale.
> **PolicyMaster** (Underwriting, in use since 2009): the old policy system — answers slowly in XML and allows only about 10 questions a minute for everyone together.
> **Finance file** (FinPay, Finance): no live connection at all — a nightly CSV file of premiums received, one day old, with amounts written in paise.

## 3. The three mismatches, and why they matter for claims

> **1. Money units.** The guide says premium amounts in the finance file are in rupees; the file actually stores paise (command: `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv` shows 1845000, which is Rs 18,450). Trusted blindly, every premium on our page would be 100 times too big and any total we build from this file would be wrong by a factor of 100.
> **2. The copied policy date.** The guide says CustomerHub's copy of the policy start date always matches PolicyMaster; for claim C-1208 (Sneha Kulkarni, knee replacement, Rs 3,40,000) CustomerHub says the policy started 2021-10-01 while PolicyMaster says 01/10/2026 (command: `python3 pull_claim.py C-1208`). A handler trusting the copy would believe the 24-month joint-replacement waiting period is over and approve a claim the real policy date says is not payable — Rs 3,40,000 out of the door on one stale copy.
> **3. The call limit.** The guide says PolicyMaster allows 60 calls a minute for all users together; our test (`python3 check_limit.py`, 15 read-only calls) got "TOO MANY CALLS" refusals after about 10 calls. If our program called it freely, it would not just fail itself — it would take the tiny quota away from the 25 handlers and the branch offices who use the same system.

## 4. Trusted sources

Which system do we trust for the policy start date, and why? What would have happened to claim C-1208?

> We trust PolicyMaster for the policy start date, because the guide names it the trusted source for policies and what they cover, and because the evidence agrees with it: the first premium for that policy was paid on 01/10/2026 (finance file, receipt FP-88107), the same day PolicyMaster says the policy started. CustomerHub's copy says 2021 — five years early. If a handler had used the CustomerHub date, the waiting period for Sneha's knee replacement would have looked satisfied, the claim would have been approved, and Meridian would have paid Rs 3,40,000 for a treatment the policy did not yet cover. Our policy check currently says "OK" for C-1208 because it looks at status, policy status and premium — not yet at waiting periods or who is covered; adding those is the next step.

## 5. What we still need from IT

> Three confirmations and one ask. (1) Confirm the finance file's amounts are paise, so we read them correctly. (2) Confirm which policy start date is right for MM-POL-28807 and whether CustomerHub's copied date should be fixed or removed, so no one else is misled. (3) Confirm the real PolicyMaster call limit, so we can design our calling around it. The ask: for the two-week pilot we stay strictly read-only, and if we ever need more policy lookups than the limit allows, we would like to discuss a read-only copy of the policy data (refreshed on a schedule) rather than loading the live system — this would need Underwriting's and Raghav Iyer's agreement.
