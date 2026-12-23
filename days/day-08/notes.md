# Day 8 notes — what do Meridian's systems really say?

Reference notes for Day 8. Theory first, then the exact steps and commands used, so the day can be re-understood later without redoing it. Facts come from the IT guide (`it-guide.md`) and from running the programs in this folder.

## The task in one line

Four stand-in systems behind a claims team (ClaimDesk, CustomerHub, PolicyMaster, Finance) — pull one claim from all four onto one page, add a policy check, find where the IT guide no longer matches the systems, and document it.

## Concepts (the theory)

- **System of record.** The one system that is the original owner of a piece of data. Every copy of that data in another system is only as good as the last sync — and copies go stale silently. Hence the rule: pick exactly one trusted source per piece of data.
- **Money in the smallest unit.** Finance systems store money as integers in the smallest unit (paise, not rupees) because binary floating point cannot store decimals like 0.1 exactly; decimal money accumulates rounding errors, integer paise does not. The display layer converts: `int(amount) // 100`.
- **Collect problems, then report them together.** Collecting failures in a list (`problems.append(...)`) and printing them all at the end beats stopping at the first failure — the handler fixes everything in one pass instead of one re-run per problem. Same idea as web form validation.
- **HTTP 4xx = the caller's mistake.** 404 not found, 403 not allowed, 429 too many requests. A 429 is the server protecting itself; the correct client behaviour is to slow down and retry later, not to hammer harder.
- **Why old systems limit calls.** PolicyMaster dates from 2009 and also serves branch offices. Its capacity is small and shared — a careless new program takes the quota away from existing human users.
- **Connection ladder (best first):** 1 official API → 2 read-only database copy → 3 scheduled file drop → 4 screen automation (last resort). ClaimDesk/CustomerHub/PolicyMaster are step 1 (PolicyMaster old-style XML); Finance is step 3 (nightly CSV, no API).

## The three mismatches (guide vs reality)

| # | The guide says | The systems do | Impact | Proof |
|---|---|---|---|---|
| 1 | Finance file amounts are in **rupees** | Amounts are **paise**: `1845000` = Rs 18,450 | Every money number 100x too big | `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv` |
| 2 | CustomerHub's copied `policy_start` **always matches** PolicyMaster | C-1208: CustomerHub `2021-10-01`, PolicyMaster `01/10/2026` | Waiting period looks satisfied → Rs 3,40,000 claim wrongly approved | `python3 pull_claim.py C-1208` (compare the two "Policy start" lines) |
| 3 | PolicyMaster allows **60 calls/minute** total | Refused with HTTP 429 after about **10 calls/minute** | A talkative program starves handlers and branch offices of the quota | `python3 check_limit.py` (clean run: 10 answered, then 429) |

Corroborating fact for #2: the finance file shows the first premium for MM-POL-28807 paid on 01/10/2026 — matching PolicyMaster's date, not CustomerHub's.

## The program (`pull_claim.py`) — structure for reference

Run: `python3 pull_claim.py C-1204`. Read-only. One claim id argument. Five parts:

1. **ClaimDesk** — `GET /claims/{id}` (JSON): type, amount, incident date, received date, status.
2. **CustomerHub** — `GET /customers/{customer_id}` (JSON): name, city, phone, copied `policy_start`.
3. **PolicyMaster** — `GET /policy?no={policy_no}` (XML): status, start date, sum insured, members, waiting periods. Dates DD/MM/YYYY.
4. **Finance** — newest `finance-drop/premiums_paid_*.csv`, rows matching the policy number. Amount printed as `int(r['amount']) // 100` (paise → rupees), with a `CHECK THIS` warning if premium > sum insured.
5. **Policy check** — the final line of the page:

```python
    # 5. Policy check: can Sunita go ahead with this claim?
    problems = []
    if claim["status"] != "Ready for assessment":
        problems.append("the claim is not ready: " + claim["status"])
    if policy.findtext("STATUS") != "ACTIVE":
        problems.append("the policy is not active: " + policy.findtext("STATUS"))
    if not rows:
        problems.append("this year's premium has not been paid")
    if problems:
        print("Policy check:        STOP, " + "; ".join(problems))
    else:
        print("Policy check:        OK, the claim can go to assessment")
```

Pattern: empty list → each failing check appends a reason → STOP with all reasons, or OK if the list is empty. Indentation rule: 4 spaces inside `main`, 4 more inside an `if`.

## Test cases and expected output

| Claim | Expected |
|---|---|
| C-1204 | `Received: 2026-11-06`, `Premium paid: Rs 18,450`, no CHECK THIS line, policy check OK |
| C-1201 | Policy check: OK |
| C-1202 | Policy check: STOP, the claim is not ready: Documents incomplete |
| C-1203 | Policy check: OK — but note: patient is the customer's father; the "Members covered" line shows he is covered. The check does not look at that line. |
| C-1206 | Policy check: OK |
| C-1208 | Policy check: OK — misleading: the check does not look at waiting periods or at which start date is trusted |

**Known blind spots of the policy check (would be the natural next checks):** is the patient among the covered members; is the incident date past every waiting period (compare PolicyMaster's start date with the incident date).

## Steps followed (reference runbook)

```
bash start-systems.sh                 # start ClaimDesk 8001, CustomerHub 8002, PolicyMaster 8003
python3 pull_claim.py C-1204          # verify class changes
python3 pull_claim.py C-1201          # …C-1202, C-1203, C-1206, C-1208: test claims
grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv   # mismatch 1 proof
python3 check_limit.py                # mismatch 3 proof (15 read-only calls)
bash start-systems.sh stop            # stop the systems when done
```

`check_limit.py` note: the limit is shared per rolling minute. A run right after other PolicyMaster calls answered fewer calls before the first refusal (5) than a clean run after waiting a minute (10). Clean-count procedure: wait one minute, run again.

## Worksheets produced

- `mismatches.md` — the three mismatches, each with guide claim, observation, proof command, impact.
- `systems-map.md` — one block per system (holds / trusted source / owner / connection ladder step / freshness / guide match / exit plan) plus the trusted-source decision table: ClaimDesk → claim status, CustomerHub → customer contact details, PolicyMaster → policy start date, Finance file → premium paid (read amounts as paise).
- `message-to-it.md` — message to Farhan: thanks, three facts each with a one-minute check, one question per mismatch, no blame, read-only ask only.
- `report.md` — field report for the COO in plain words.

## Environment notes (Windows vs Cloud Shell)

- `start-systems.sh` shipped with CRLF line endings; bash fails on `\r` ("invalid option name" / `$'\r': command not found`). Fix: `sed -i 's/\r$//' start-systems.sh`. Not an issue on Cloud Shell/Linux.
- `grep`, `pkill`, `nohup` are Linux commands — run them through Git Bash on Windows (`bash -c "grep ..."`), not PowerShell.
