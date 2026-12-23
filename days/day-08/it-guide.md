# Meridian Mutual: IT systems guide for the claims team

Version 2.1, last updated March 2022. Owner: Farhan Ali, IT Manager.

This guide lists the systems the claims team uses, what each one holds, and how other programs can read from it. For access, write to the IT helpdesk with a reason and an end date.

## 1. ClaimDesk (claims system)

- **What it holds:** every claim: claim id, customer id, policy number, type, amount claimed, incident date, date received and status.
- **Trusted source for:** claims and their status.
- **Owner:** Claims Operations. Technical contact: IT team.
- **How to read it:** web API that answers in JSON.
  - `GET /claims` lists the claim ids.
  - `GET /claims/{claim_id}` gives one claim.
- **Notes:** handlers update the status by hand in ClaimDesk.

## 2. CustomerHub (customer records, our CRM)

- **What it holds:** customers: customer id, name, city, phone, the date they became a customer, and their policies.
- **Trusted source for:** customer contact details.
- **Owner:** Sales and Service.
- **How to read it:** web API that answers in JSON.
  - `GET /customers/{customer_id}` gives one customer.
- **Notes:** each policy in a customer's record also shows its start date, `policy_start`, so that sales and service staff can answer policy-date questions from the customer screen without opening PolicyMaster. This date is a copy taken from PolicyMaster, and IT keeps it up to date, so the two systems always show the same start date. You can read it from either one. CustomerHub writes the date as YYYY-MM-DD; PolicyMaster writes the same date as DD/MM/YYYY.

## 3. PolicyMaster (policy system, in use since 2009)

- **What it holds:** every policy: holder, product, status, start date, sum insured, members covered and waiting periods.
- **Trusted source for:** policies and what they cover.
- **Owner:** Underwriting. Technical contact: Raghav Iyer (the only person who knows this system well).
- **How to read it:** old-style web service that answers in XML. Dates are written DD/MM/YYYY.
  - `GET /policy?no={policy_no}` gives one policy.
- **Call limit:** 60 calls per minute for all users together. Please do not go over it: PolicyMaster also serves the branch offices.
- **Notes:** do not write to PolicyMaster from any new program.

## 4. Finance file (from FinPay, our finance system)

- **What it holds:** the premiums received this year, one row per payment.
- **Trusted source for:** money received.
- **Owner:** Finance.
- **How to read it:** FinPay has no API for other teams. Every night at 2 am it puts a CSV file in a shared folder (`finance-drop`), named `premiums_paid_YYYY-MM-DD.csv`.
- **Columns:**
  - `policy_no`: the policy the premium is for.
  - `period`: the policy year, for example 2026-27.
  - `amount`: the premium received, in rupees (for example 14800).
  - `paid_on`: the date of payment, DD/MM/YYYY.
  - `receipt_no`: FinPay's receipt number.
- **Notes:** the file is complete for the day before. Payments made today appear tomorrow.
