# Day 8 task: what do Meridian's systems really say?

**Client situation.** The COO said: go ahead, build it for real. To make the prototype real, we need real data, so this morning Farhan, Meridian's IT manager, gave us the IT guide for the four systems behind the claims team. We wrote a script from the guide that pulls one claim from all four. In class we found one place where the guide is wrong. There are two more.

**Done looks like this:** the program gives correct numbers and ends with a policy check, the three mismatches are written down with proof, every system has a filled block in the systems map, and Farhan has a short, kind message he can say yes to.

| Job | The client's question | What you do | Time |
|---|---|---|---|
| A | "Can you do the policy check for us?" | Code the policy check: OK or STOP, and pull four claims | 25 min |
| B | "Which date is right?" | Pull C-1208 and compare the systems | 25 min |
| C | "Can your program call PolicyMaster as much as it likes?" | Test the call limit | 15 min |
| D | "Where does everything live?" | Fill the systems map | 35 min |
| E | "Tell IT what you found." | Write the message to Farhan | 20 min |
| Field report | "Write it down for my team." | One page, in plain words | 20 min |

**Short of time?** Do Jobs A, B and C. In Job D, fill only the PolicyMaster and Finance blocks. Then do Job E. Your instructor tells you in class how far everyone should get.

## How this works

- Each grey box is one command. Paste it into Cloud Shell, press Enter, and wait for it to finish.
- In Cloud Shell, **Ctrl + V** pastes. **Ctrl + C** stops a running command, so do not use it to copy.
- **The learning is in the why.** Each job has questions to explore with any AI chat tool. Check at least one of its answers yourself.
- To fill in a worksheet, open it with `cloudshell edit`, type in it, and press **Ctrl + S**.
- All the data is made up, so it is safe to paste. **Never paste a real client's data into a free AI tool.**
- The four systems are stand-ins: small programs that pretend to be Meridian's systems. At a real client you would not see their code, so treat them as closed boxes: do not open the `systems` folder.

## Start here

Open Cloud Shell at https://shell.cloud.google.com and sign in with your program Google account.

```
cd ~/fde/days/day-08 && bash start-systems.sh
```

Goes to today's folder and starts the three systems that are programs. **You should see:** "Ready. ClaimDesk is on port 8001, CustomerHub on 8002, PolicyMaster on 8003."

- "No such file or directory"? Follow "Day 08 setup for learners" first (about 10 minutes).
- Cloud Shell went to sleep and the script says "No answer"? Run the same command again.

---

## Job A: the policy check, in seconds

**The situation.** Today a handler spends about 14 minutes on the policy check for each claim. In class, our program learned to pull everything onto one page, and to warn us when a premium is bigger than the cover. Now we teach it the last part of Sunita's job: one line at the end that says whether the claim can go ahead.

1. Check that your class changes are there:

   ```
   python3 pull_claim.py C-1204
   ```

   **You should see:** "Received: 2026-11-06" in the ClaimDesk part, and "Premium paid: Rs 18,450" with no "CHECK THIS" line.

   **Missed the class changes?** Open the program with `cloudshell edit pull_claim.py`. Press **Ctrl + F**, search for `Premium paid:` (the first match) and press **Esc**. Press **Home** twice, so the cursor is at the very start of the line, before the spaces. Press **Shift + End** to select the whole line, and paste these four lines in its place. Then press **Ctrl + S**. (On a Mac: **Cmd + Left arrow** for Home, **Cmd + Shift + Right arrow** for Shift + End.)

   ```
           premium = int(r['amount']) // 100
           print(f"  Premium paid:      {rupees(premium)} on {r['paid_on']} (receipt {r['receipt_no']})")
           if premium > int(policy.findtext('SUM_INSURED')):
               print("  CHECK THIS:        the premium is bigger than the sum insured. Wrong unit?")
   ```

   Then search for `Incident date:`, press **Esc**, **End** and **Enter**, and paste this line. Press **Ctrl + S** again.

   ```
   print(f"  Received:          {claim['received_on']}")
   ```

2. Open the program, if it is not open:

   ```
   cloudshell edit pull_claim.py
   ```

   Opens the program in the editor above the terminal.

3. Press **Ctrl + F** and search for `print()`, with nothing inside the brackets. It is the last line of the main part of the program. Press **Esc**, then **Home** twice, so the cursor is at the very start of that line, before the spaces. Press **Enter**, then the **Up arrow**: you are now on a new empty line. Paste this, and press **Ctrl + S**:

   ```
       # 5. Policy check: can Sunita go ahead with this claim?
       problems = []
       if claim["status"] != "Ready for assessment":
           problems.append("the claim is not ready: " + claim["status"])
       if problems:
           print("Policy check:        STOP, " + "; ".join(problems))
       else:
           print("Policy check:        OK, the claim can go to assessment")
   ```

   **What it does:** `problems` starts as an empty list. Each check that fails adds one reason to it. At the end, if the list has anything in it, the page says STOP and gives the reasons. If it is empty, the page says OK. The first check is written for you: is the claim ready?

   The line `# 5. Policy check` must start at the same place as `# 4. Finance` above it, and `print()` must stay as the last line.

4. **Now write two more checks yourself.** Add each one under the first check, before the line `if problems:`. Each check is two lines: an `if`, and a `problems.append(...)` with a short reason.

   - **The policy must be active.** Hint: the policy status is `policy.findtext("STATUS")`, and an active policy says `ACTIVE`.
   - **This year's premium must be paid.** Hint: `rows` is the list of payments found for this policy. An empty list means no payment. In Python, `if not rows:` is true when the list is empty.

   Press **Ctrl + S**. You may ask an AI chat tool for help, but read every line it gives you and make sure you can explain it.

5. Test it on four claims, one at a time: `C-1201`, `C-1202`, `C-1203` and `C-1206`.

   ```
   python3 pull_claim.py C-1202
   ```

   **You should see:** at the end of the page, "Policy check: STOP, the claim is not ready: Documents incomplete" for C-1202, and "Policy check: OK" for the other three.

   **Got an error?** "IndentationError" means the spaces at the start of a line do not line up: every line inside `main` starts with 4 spaces, and a line inside an `if` starts with 4 more. "SyntaxError" usually means a missing quote, bracket or colon at the end of an `if` line. "The system said no (429)" is not a mistake in your code: wait one minute and run the command again. You look at this in Job C.

6. Answer in `mismatches.md` (Mismatch 1): what the guide says, what you saw, and what would go wrong. This command from class shows the raw amount:

   ```
   grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv
   ```

**Explore with AI:**

- "What is the difference between paise and rupees, and why would a finance system store money in the smallest unit?"
- "In Python, why is it useful to collect problems in a list and print them all at the end, instead of stopping at the first problem?"

**Ask yourself:** all three checks pass for C-1203. But the patient is the customer's father. Which line of the page tells you if he is covered? Should the policy check look at that line too?

---

## Job B: which date is right?

**The situation.** Claim C-1208 is Sneha's knee replacement, Rs 3,40,000. Her policy has a 2-year waiting period for joint replacement: the policy pays for it only if the policy started at least 2 years before the surgery.

1. Pull the claim:

   ```
   python3 pull_claim.py C-1208
   ```

2. Look at the two lines that say "Policy start". One comes from CustomerHub, one from PolicyMaster.
3. Open `it-guide.md` and read what it says about `policy_start` in CustomerHub.

   ```
   cloudshell edit it-guide.md
   ```

4. Answer in `mismatches.md` (Mismatch 2 or 3, whichever you find first):
   - Which system says what?
   - Which one do you trust for the policy start date, and why? (Hint: read "Trusted source for" in the guide.)
   - If a handler used the other date, would she approve the claim? What would it cost Meridian?

**Explore with AI:**

- "What is a system of record? Why can a copy of the same data in another system be wrong?"
- "Give me three reasons why a copied field in a CRM could be different from the original system."

**Ask yourself:** the policy check says OK for C-1208. What does it not look at?

---

## Job C: can we call PolicyMaster as much as we like?

**The situation.** The guide says PolicyMaster allows 60 calls per minute, for all users together. Our script makes one call per claim. Meridian has about 25 handlers, and the branch offices use PolicyMaster too.

1. Test it:

   ```
   python3 check_limit.py
   ```

   Calls PolicyMaster 15 times in a row and prints what happens to each call. It only reads, and takes about 15 seconds.

2. Count how many calls were answered before the first refusal. Wait one minute, run it again, and count again.
3. Answer in `mismatches.md`: what the guide says, what you saw, and what would happen on a busy Monday morning if our program trusted the guide.

**Explore with AI:**

- "What do HTTP status codes in the 400s mean?"
- "Why do old systems limit the number of calls? Who gets hurt when a new program calls too often?"

Tomorrow's class is about connecting to PolicyMaster safely. Keep your notes.

---

## Job D: the systems map

**The situation.** Before we build, everyone on the team must know where each piece of data lives, who owns it, and how we connect to it.

1. Open the map:

   ```
   cloudshell edit systems-map.md
   ```

2. Fill one block for each system. We filled ClaimDesk together in class: copy it from the slide.
3. Fill the decision table at the bottom: one trusted source for each piece of data.

**Explore with AI:**

- "Explain the difference between a CRM, an ERP and a legacy system, with one example each from an insurance company."
- "My client's finance system has no API, only a nightly file. What are the risks of building on that file, and what is an exit plan?"

---

## Job E: the message to Farhan

**The situation.** Farhan's guide has three mistakes. He wrote it in 2022, and systems changed. You need his help for the next two weeks.

1. Open the worksheet:

   ```
   cloudshell edit message-to-it.md
   ```

2. Write the message. Follow the checklist at the top of the file.

**Explore with AI:**

- "Here is my message to a client's IT manager. Does it sound like blame anywhere? Suggest kinder words, without hiding the facts."

---

## Write and hand in your field report

1. Make your own copy of the template, and open it:

   ```
   cp report-template.md report.md && cloudshell edit report.md
   ```

   Copies the template to a new file called report.md, then opens it in the editor.
2. Fill it in, in your own words. Use your worksheets. Press **Ctrl + S** to save.
3. Read it once and ask: could I answer a follow-up question on this without notes?
4. On github.com, open your fork: `https://github.com/YOUR_GITHUB_USERNAME/k-square-learner-repo`
5. Click **Add file**, then **Create new file**. Name it `days/day-08/report.md`, paste your report, and click **Commit changes**.
6. Do the same for your three worksheets: `days/day-08/mismatches.md`, `days/day-08/systems-map.md` and `days/day-08/message-to-it.md`. To copy a worksheet's text, open it in the editor, then press Ctrl + A and Ctrl + C.

   GitHub says the file already exists? Open that file in your fork, click the pencil icon, replace the text, and click **Commit changes**.

## Done when

- [ ] The program shows the premium in rupees (Rs 18,450 for C-1204) and ends with a policy check line (STOP for C-1202, OK for C-1201, C-1203 and C-1206)
- [ ] `mismatches.md` has all three mismatches, each with the command that proves it
- [ ] `systems-map.md` has a block for each system and a filled decision table (PolicyMaster and Finance only, if you were short of time)
- [ ] `message-to-it.md` has your message to Farhan
- [ ] Your field report and three worksheets are in your fork, in `days/day-08`
- [ ] You have finished today's AI Companion conversation
- [ ] You stopped the systems: `bash start-systems.sh stop`

## What you can tell the COO tomorrow

"We know where every piece of data lives and which copy to trust, and we found where the IT guide no longer matches the systems." Tomorrow: connecting to PolicyMaster, the slow old system, without losing or doubling anything.

## How this is graded

Your AI Companion conversation is graded: it asks about the day's work and plays the client, with follow-up questions. Your field report is read separately.
