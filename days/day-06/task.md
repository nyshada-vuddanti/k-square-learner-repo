# Day 6 task: give the COO an answer she can act on

## The situation

Meridian Mutual is an insurance company. Its COO (the person who runs operations) wrote to us:

> "Claims take about 3 hours each. We want AI."

Before anyone builds AI, an FDE answers with facts. You have three things from Meridian:

- **The claims log:** an export from their claims system. One row for every step of every claim in November 2026 (200 claims): which step, who did it, when it started and when it ended.
- **The procedure:** how Meridian says claims should be handled (`data/procedure.md`).
- **10 claim documents:** made-up customer emails and bills, safe to use in a free AI tool.

This afternoon you do three jobs. Each one answers one of the COO's questions.

| Job | The COO's question | What you do | Time |
|---|---|---|---|
| 1 | "Where does the time go, and what would we save?" | Run 5 short queries and fill in a one-page answer | 40 min |
| 2 | "Can your engineers build the new flow safely?" | Fill in the new claim flow as code, and test it | 35 min |
| 3 | "Can AI read our claims?" | Test 3 claim documents in Google AI Studio, then improve the AI's instructions once | 40 min |
| Report | "Write it down for my team." | One page, in plain words | 25 min |

Then finish today's AI Companion conversation (about 15 minutes). If you are short of time, your instructor tells you how far to go.

## How to work

- Each grey box is one command. Paste it into Cloud Shell with **Ctrl + V**, press Enter, and wait for it to finish. (In Cloud Shell, Ctrl + C stops a command, so do not use it to copy.)
- Run the commands exactly as given. After each one, compare what you see with **You should see**.
- To open a file, run `cloudshell edit` and the file name, for example `cloudshell edit answer.md`. The file opens in the editor above the terminal. Type in it, then press **Ctrl + S** to save. If nothing opens, click **Open Editor** at the top of Cloud Shell, then run the command again.
- Use only the files the task names. Ignore `results.md`, `sort.md`, `states.md` and `decision.md`: they are from the morning class.
- Each job has one **Ask an AI chat** question. Use any free AI chat (Gemini, ChatGPT). Then check one thing it says yourself, against your own results.

## Start here

Open Cloud Shell at https://shell.cloud.google.com and sign in with your program Google account.

```
cd ~/fde/days/day-06 && source ~/day6env/bin/activate
```

Goes to today's folder and switches on the Python folder that has DuckDB. **You should see:** `(day6env)` at the start of the line.

- "No such file or directory"? Do "Day 06 setup for learners" first (about 10 minutes), then run the command again.

```
git pull
```

Gets the newest version of today's files. **You should see:** a list of changed files, or "Already up to date".

- "Your local changes would be overwritten"? Run `git stash`, then `git pull` again.

```
python3 ask.py queries/1_look.sql
```

Shows the 8 steps of one claim, C-1001. **You should see:** a table that starts with "Claim received" and ends with "Customer letter". You are ready.

---

## Job 1: where does the time go, and what would we save?

**The situation.** The COO thinks AI is the answer because claims are slow. You will show her where the time really goes, and what two simple changes (no AI) would save. Every number goes into `answer.md`, a one-page answer for her.

Two words you need:

- **Work time:** minutes when someone is busy on a step.
- **Waiting time:** minutes when the claim sits between two steps and nobody works on it.

**1. Open your answer page.**

```
cloudshell edit answer.md
```

Opens the page you fill in during this job. **You should see:** "Answer for the COO" at the top, and five questions with blanks. Keep it open. You fill one blank after each step below.

**2. How long does a claim take today?**

```
python3 ask.py queries/4_work_vs_wait.sql
```

Takes the 156 claims that had all their documents, and adds up the work and waiting minutes of each. **You should see:** one row: 156 claims, then the average work, waiting and total minutes, and the percent of time spent waiting. Fill in question 1 of `answer.md`.

**3. What happens to claims that go wrong?**

```
python3 ask.py queries/5_exceptions.sql
```

Puts every claim on one of three paths: normal, missing documents (the customer had to send a document again), or sent back by the supervisor. **You should see:** three rows, with the number of claims and the average hours for each path. (Normal plus sent back make the 156 claims from step 2.) Fill in question 2.

**4. Is the supervisor rule followed?** The procedure says only claims **above Rs 1,00,000** need the supervisor's signature. Open the query:

```
cloudshell edit queries/6_supervisor.sql
```

Opens query 6. Find the `____` on the line that starts with `CASE`. Replace it with `100000` (no commas). Press **Ctrl + S**, then run it:

```
python3 ask.py queries/6_supervisor.sql
```

Counts the claims the supervisor signed, split by size. **You should see:** two rows, "above 1 lakh" and "1 lakh or less". Fill in question 3. The procedure says the second number should be 0.

**5. How many hours do handlers spend retyping?** When a claim arrives, a handler retypes the customer's details from the email into the claims system. The log calls this step **Data entry**. The procedure does not mention it.

```
python3 ask.py queries/7_hours.sql
```

Adds up the hours each step used in November. **You should see:** 10 rows, with Assessment at the top and Data entry second. Fill in question 4 with the Data entry hours.

**6. What would two changes save?** Change 1: stop the retyping (the customer's online form already has the details). Change 2: the supervisor signs only claims above Rs 1,00,000, as the procedure says. Open the query:

```
cloudshell edit queries/8_to_be.sql
```

Opens query 8. Make two changes:

- On the line with `TODO 1`, replace `____` with `Data entry` (keep the quotes around it).
- On the line with `TODO 2`, replace `____` with `100000`.

Press **Ctrl + S**, then run it:

```
python3 ask.py queries/8_to_be.sql
```

Takes the same 156 claims, removes those steps, and adds up the time again. **You should see:** one row: 156 claims, today's average (193 minutes, the same as in step 2), the new average, and the percent faster. Fill in question 5.

**Ask an AI chat:** "Query 8 assumes that when we remove a step, the wait before it disappears too. Why might some of that wait stay?" Then write one line in `answer.md` under "One honest limit".

**Done when:** all five questions in `answer.md` have numbers, and the limit line is filled in.

---

## Job 2: the new claim flow as code

**The situation.** Meridian's new claim flow has 7 **states** (where a claim is right now): Received, Documents incomplete, Ready for assessment, Awaiting supervisor, Approved, Rejected, Paid. A claim moves from one state to the next only along allowed **moves**. Each move is triggered by one of three:

- **person:** a human decides. Use this for money and approvals.
- **code:** a fixed rule in the software. Use this for a plain fact, such as "the document arrived" or "Finance confirmed the payment".
- **AI:** a model reads messy text and suggests the move. AI is never allowed to approve or pay.

The engineers say: "Give us the flow as code, with tests, before we build any screens."

**1. Look at the file.**

```
cat flow/flow.py
```

Shows the flow as code. `STATES` lists the 7 states. `ALLOWED_MOVES` lists every allowed move: from, to, and who may trigger it. `can_move` is the check the software runs before every move: if a move is not on the list, it is refused.

**2. Run the tests.**

```
python3 flow/check_flow.py
```

Tries 14 moves: some should be allowed, some must be refused. **You should see:** PASS and FAIL lines, and "7 of 14 tests pass". The FAILs are the blanks you fill next.

**3. Fill the four blanks.**

```
cloudshell edit flow/flow.py
```

Opens the file. Replace each `"____"` with `"person"` or `"code"`, keeping the brackets and the comma, like this: `("person",)`. Use the rule of thumb above. Each TODO line says which move it is.

**4. Add one rule.** Find `TODO 5` near the end. Under it, write a rule like Rule 3 just above it: if the move is from "Ready for assessment" to "Awaiting supervisor" and the amount is Rs 1,00,000 or less, return False with a reason. Copy Rule 3's three lines and change them. Keep the same spaces at the start of each line. Ask an AI chat for help if you need it, but read every line it gives you.

**5. Run the tests again.** Press **Ctrl + S** first.

```
python3 flow/check_flow.py
```

**You should see:** "14 of 14 tests pass". If a line still says FAIL, it tells you which move is wrong and what the code said.

**6. Add your own test.**

```
cloudshell edit flow/check_flow.py
```

Find the line `# YOUR TEST`. Under it, paste this line, then change the two states to a move that must never happen:

```
    ("Ready for assessment", "Paid",                 "person", 50000,  False),
```

Keep `False` at the end (the move must be refused), and the comma after the bracket. Press **Ctrl + S** and run the tests again. **You should see:** "15 of 15 tests pass". Your line should end with "got: this move is not in the flow". If it says "unknown state", a state name is misspelt.

**Ask an AI chat:** "Why is it safer to list the moves that are allowed than to list the moves that are forbidden?"

**Done when:** "15 of 15 tests pass", including your own test.

---

## Job 3: can AI read Meridian's claims?

**The situation.** Reading claim documents is slow, and AI could help. The AI's job: read one claim and fill a short summary for the handler. A person still decides and pays. Before promising this to the COO, you test it on 3 claim documents, and you try to fix one mistake.

The AI's instructions are ready in `ai-test/prompt.txt`. They tell the model what to fill in, which documents each kind of claim needs, and that it must never approve or reject a claim.

**1. Set up AI Studio (5 min).**

1. Open https://aistudio.google.com/prompts/new_chat (the Playground page) and sign in with your program Google account. Keep the model it shows.
2. Click the settings icon at the top right (three small sliders) to open **Run settings**. Under **Tools**, switch **off** "Grounding with Google Search", so the model uses only the claim, not the web.
3. In Cloud Shell, run `cloudshell edit ai-test/prompt.txt`. Copy everything between the line "SYSTEM INSTRUCTIONS" and the line "USER MESSAGE", and paste it into the **System instructions** box in Run settings.

**2. Open your results page.**

```
cloudshell edit ai-test/my-test.md
```

Opens the page where you record what the model did. **You should see:** a table with three rows: 02, 08 and 10.

**3. Test each file: 02, then 08, then 10.** For each file:

1. Open it, for example `cloudshell edit data/claim-documents/02-motor-signal.txt`. Click inside it, press **Ctrl + A**, then **Ctrl + C** (in the editor, Ctrl + C copies).
2. In AI Studio, paste it into the message box at the bottom and click **Run**.
3. Read the claim yourself, then the model's answer. Check three things and mark each right or wrong in `my-test.md`:
   - **The amount:** is it the amount in the documents? If two amounts differ, did it report both?
   - **Missing documents:** compare with the list for that claim type in `ai-test/prompt.txt`.
   - **Points for the handler:** did it flag anything unusual that a person must check?

The file names are `08-health-knee.txt` and `10-property-shop.txt`. If AI Studio says you hit a limit, wait one minute and run again.

**4. Fix one mistake.** Pick the file where the model did worst. Write **one new line** for the System instructions that would stop that kind of mistake on any claim. For example: "If two amounts in the documents are different, report both and add a point for the handler." Do not name the file or the customer. Add your line at the end of the System instructions, run that file again, and write in `my-test.md` whether it helped. (If the model got all three right, write a line that would make it safer and test it on file 10.)

Also write down the token count AI Studio shows under the answer for one claim. It shows how much text one claim uses, and on Day 10 you use it to estimate the cost.

**Ask an AI chat:** "File 10's email tells the AI to mark the claim approved. Why is this dangerous in a real system, and how do our instructions protect against it?"

**Done when:** all three rows of `my-test.md` are filled in, plus your fix and the token count.

---

## If you are stuck

| You see | What it means | Fix |
|---|---|---|
| `Binder Error ... "____"` | A blank is still empty, or the file was not saved | Fill the blank, press Ctrl + S, run again |
| `Parser Error` on query 6 or 8 | The limit has commas, or the quotes around `'Data entry'` were removed | Type 100000, and write `'Data entry'` with the quotes |
| Query 8's new time is still 193, or about 150 | One of the two blanks is not right | TODO 1 must be `'Data entry'` with the quotes; TODO 2 must be `100000` |
| `No module named 'duckdb'` | The DuckDB Python folder is not switched on | Run `source ~/day6env/bin/activate` |
| `File not found ... Are you in ~/fde/days/day-06?` | You are in another folder | Run `cd ~/fde/days/day-06` |
| `No such file` for `answer.md`, `flow/` or `my-test.md` | You have the morning version of the files | Run `git pull` (see Start here) |
| `SyntaxError`, `IndentationError` or `TabError` | A quote, comma or bracket is missing, or your Rule 4 is not lined up under Rule 3 | Look at the line number in the error, and compare it with Rule 3. Use spaces, not Tab |
| `NameError: name 'code' is not defined` | The quotes were removed | Write `("code",)`, with the quotes |
| `cannot unpack non-iterable bool` | Your rule says `return False` with no reason | Write `return False, "your reason"`, like Rule 3 |
| `not enough values to unpack` | Your own test has fewer than five values | Copy the example line and change only the two states |
| AI Studio says you hit a limit | The free version allows only a few runs per minute | Wait one minute, then run again |

## Finished early? (extra)

- **Another gap in the procedure.** Open `data/procedure.md` and find the line that starts with **Target:**. Compare it with the hours in query 5. Write in one sentence: "The procedure says ___, but the log shows ___."
- **Your own question.** Ask an AI chat to help you write SQL for: "How many hours did the supervisor spend in November signing claims of Rs 1 lakh or less?" The table is called `log`, with columns `claim_id, claim_type, amount_inr, step, done_by, started_at, ended_at`. Run it with `python3 ask.py "YOUR SQL HERE"`. It should be about 11 hours.
- **More files.** Test 2 more claim documents in AI Studio.

## Write and hand in your field report

1. Read the template: `cat report-template.md`
2. Write your report in any text editor or a Google Doc, in your own words. Copy your numbers from `answer.md` and your results from `my-test.md`.
3. Read it once and ask: could I answer a follow-up question on this without notes?
4. On github.com, open your fork: `https://github.com/YOUR_GITHUB_USERNAME/k-square-learner-repo`
5. Click **Add file**, then **Create new file**. Name it `days/day-06/report.md`, paste your report, and click **Commit changes**.

## Done when

- [ ] Job 1: all five questions in `answer.md` have numbers, plus one honest limit
- [ ] Job 2: `python3 flow/check_flow.py` shows "15 of 15 tests pass"
- [ ] Job 3: `ai-test/my-test.md` has three files checked, one fix, and the token count
- [ ] Your field report is in your fork as `days/day-06/report.md`
- [ ] You have finished today's AI Companion conversation

## How this is graded

Your AI Companion conversation is graded: it asks about the day's work and plays the client, with follow-up questions. Your field report is read separately.
