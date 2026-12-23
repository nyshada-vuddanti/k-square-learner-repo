# Message to Farhan Ali, IT Manager

Write a short message (8 to 12 lines) to Farhan about what you found. It should be easy to say yes to.

**A good message:**

- Starts with thanks, and what you were building.
- Gives each mismatch as a fact: what the guide says, what you saw, and how he can check it in one minute.
- Does not blame anyone. Guides get old.
- Asks one clear question for each mismatch.
- Asks for nothing more than you need (read-only, a test copy, an end date).

---

Hi Farhan,

Thank you for the guide and your time this morning — we had our read-only claim page pulling from all four systems the same day. While testing it, we found three places where the guide (v2.1, March 2022) no longer matches what the systems do. Guides get old; this is normal. Could you help us check three things?

1. **Finance file:** the guide says premium amounts are in rupees. The 22 Dec file shows 1845000 for MM-POL-23310, which reads as Rs 18,450 in paise and matches the receipt. One-minute check: open `premiums_paid_2026-12-22.csv`, row MM-POL-23310. *Should we read the amount column as paise?*
2. **CustomerHub:** the guide says the copied `policy_start` always matches PolicyMaster. For MM-POL-28807, CustomerHub shows 2021-10-01 but PolicyMaster shows 01/10/2026 (claim C-1208). One-minute check: pull that customer in CustomerHub and that policy in PolicyMaster. *Is PolicyMaster the right date, and should we treat it as the only source for policy dates?*
3. **PolicyMaster limit:** the guide says 60 calls a minute for everyone together. Our read-only test got "TOO MANY CALLS" after about 10 calls in a minute. *Is ~10 a minute the real limit today, so we can design around it?*

Everything we ran was read-only, and we would keep it that way for the two-week pilot — happy to share our little test script if it helps. Thank you!
