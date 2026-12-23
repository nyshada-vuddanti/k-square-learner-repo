# Meridian's systems map

Fill in one block for each system. Use your own words. Write only what you saw yourself, or what the IT guide says and you checked.

**The connection ladder (best first):**

1. **Official API:** the system answers programs on purpose. It is the owner's promise.
2. **Database copy:** read-only, from a copy of the database, never the live one.
3. **File drop:** the system puts a file in a folder on a schedule.
4. **Screen automation:** a robot clicks the screens like a person. Only if nothing else exists.

**Exit plan:** if this connection stops working, or the system changes, what do we do?

---

## ClaimDesk

- **What it holds:** every claim: claim id, customer id, policy number, type, amount claimed, incident date, date received, and status.
- **Trusted source for:** claims and their status.
- **Owner (who says yes to access):** Claims Operations (technical contact: IT team).
- **How we connect (ladder step and how):** step 1, official API — `GET /claims/{claim_id}` answers in JSON with everything above.
- **How fresh is the data:** live. The status is typed in by hand by handlers, so it is as fresh as the last handler's edit; everything else is set when the claim is registered.
- **Does the IT guide match what you saw?** Yes. JSON, the listed fields, and the claim ids all matched (checked with C-1201 to C-1208).
- **Exit plan:** if the API stops, the claim id still lets us ask Claims Operations for the record by other means (export or screen read). Nothing else in our page depends on ClaimDesk's shape, so a change would only touch the one function that reads it.

## CustomerHub

- **What it holds:** customers: id, name, city, phone, the date they became a customer, and a list of their policies — each with a *copied* policy start date.
- **Trusted source for:** customer contact details (name, city, phone) — and only that.
- **Owner (who says yes to access):** Sales and Service.
- **How we connect (ladder step and how):** step 1, official API — `GET /customers/{customer_id}` answers in JSON.
- **How fresh is the data:** live for contact details; the copied `policy_start` is stale — it said 2021-10-01 for a policy that PolicyMaster dates to 01/10/2026 (claim C-1208).
- **Does the IT guide match what you saw?** No. The guide promises the copied start date "always shows the same start date" as PolicyMaster. It does not (Mismatch 2). The date format (YYYY-MM-DD) matched.
- **Exit plan:** use CustomerHub only for contact details and take every policy date from PolicyMaster. Ask IT to fix the copy or stop showing it, so no one else trips on it. If the API stops, we can ask Sales and Service for the customer's details directly.

## PolicyMaster

- **What it holds:** every policy: holder, product, status, start date, sum insured, members covered, and waiting periods.
- **Trusted source for:** policies and what they cover — including the policy start date and waiting periods.
- **Owner (who says yes to access):** Underwriting (technical contact: Raghav Iyer).
- **How we connect (ladder step and how):** step 1 in shape, step 2 in spirit — an old-style web service that answers in XML (`GET /policy?no={policy_no}`), dates as DD/MM/YYYY.
- **How fresh is the data:** live, but slow (each call took about 1–3 seconds in my tests) and strictly limited: about **10 calls per minute for everyone together**, not the 60 the guide promises (Mismatch 3).
- **Does the IT guide match what you saw?** Almost. XML, date format, "do not write to it" — all matched. The call limit did not (60 promised, ~10 measured).
- **Exit plan:** treat each answer as precious: cache it, and ask PolicyMaster once per claim, not once per page view. If we need more volume, ask Underwriting/Raghav for a read-only database copy (ladder step 2) with an agreed refresh, rather than hammering the live system. If the service is down, show "policy details unavailable" and stop — never guess cover from the CRM copy.

## Finance file (from FinPay)

- **What it holds:** the premiums received this year, one row per payment (policy number, period, amount, paid-on date, receipt number).
- **Trusted source for:** money received.
- **Owner (who says yes to access):** Finance.
- **How we connect (ladder step and how):** step 3, file drop. FinPay has no API for other teams; every night at 2 am it drops `premiums_paid_YYYY-MM-DD.csv` into the shared folder, and we read the newest file.
- **How fresh is the data:** one day old by design — the file is complete for the day before; payments made today appear tomorrow.
- **Does the IT guide match what you saw?** No. The guide says `amount` is in rupees; the file is in **paise** (1845000 for MM-POL-23310 = Rs 18,450) (Mismatch 1). Columns, dates and the nightly schedule matched.
- **Exit plan:** if last night's file is missing, say "premium status unknown for today" instead of guessing from the day-old file. Ask Finance for a second delivery channel (even a weekly file) as a backstop. Keep the program's unit guard (paise ÷ 100, with the CHECK THIS warning) so a silent change of units cannot produce wrong money numbers again.

---

## The decision: one trusted source for each piece of data

| Piece of data | Trusted source | Why |
|---|---|---|
| Claim status | ClaimDesk | The guide names it the trusted source for claims and status, and handlers update the status there by hand — I saw the live status on every claim I pulled. |
| Customer's phone | CustomerHub | The guide names it the trusted source for customer contact details, and it is the only system that holds them. |
| Policy start date | PolicyMaster | It is the original; CustomerHub holds only a copy, and I proved the copy is five years stale (C-1208: 2021-10-01 vs 01/10/2026). |
| Premium paid | Finance file (FinPay) | The guide names it the trusted source for money received; read the amount as paise, not rupees. |
