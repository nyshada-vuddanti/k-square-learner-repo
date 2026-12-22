# Day 7 task: would Sunita really use it?

**Client situation.** Meridian Mutual's COO likes the new claims flow. But she is not sure her claims handlers will use it. This morning you sat in the chair of Sunita, a senior handler, and saw what stops her in a rough first version. Now you build a better one, test it with a handler, and tell the COO what to do next.

**Done looks like this:** a prototype a handler can click through, a list of what she corrected, and one page that says commit, change or stop, with numbers.

| Job | The COO's question | What you do | Time |
|---|---|---|---|
| A | "Show me what it could look like." | Build the three screens with an AI coding tool | 55 min |
| B | "Will my handlers use it?" | Let a handler (played by an AI chat) try it | 30 min |
| C | "So what did you learn?" | Turn each correction into a rule and a test case | 25 min |
| D | "Did you listen to them?" | Make the most important change, and check it | 20 min |
| E | "Do we go ahead?" | Write the decision and the outcome statement (one sentence with a number and a date) | 30 min |
| Field report | "Write it down for my team." | One page, in plain words | 20 min |

**Short of time?** Do Jobs A and B. In Job C, write one correction with its rule and test case, about the wrong AI answer. Skip Job D. Then do Job E and the field report. Your instructor tells you in class how far everyone should get.

## How this works

- Each grey box is one command. Paste it into Cloud Shell, press Enter, and wait for it to finish.
- In Cloud Shell, **Ctrl + V** pastes. **Ctrl + C** stops a running command, so do not use it to copy.
- **The learning is in the why.** Each job has questions to explore with any AI chat tool. Check at least one of its answers yourself.
- To fill in a worksheet (`feedback-log.md`, `decision.md`), open it with `cloudshell edit`, type in it, and press **Ctrl + S**.
- All the claims are made up, so they are safe to paste. **Never paste a real client's data into a free AI tool.**

## Start here

Open Cloud Shell at https://shell.cloud.google.com and sign in with your program Google account.

```
cd ~/fde/days/day-07 && ls
```

Goes to today's folder and lists the files. **You should see:** `build-prompt.txt`, `prototype-v1`, `task.md` and the worksheets.

- "No such file or directory"? Follow "Day 07 setup for learners" first (about 10 minutes).

---

## Job A: build the three screens

**The situation.** A picture in a document gets polite nods. Something a handler can click gets honest reactions. You describe the screens in plain words, and an AI coding tool writes the React code.

1. Open the brief:

   ```
   cloudshell edit build-prompt.txt
   ```

   Opens the brief in the editor above the terminal. Read it once, from top to bottom. The last part is the claims data, with the AI answers already in it.

2. Fill the three blanks (`____`) with what Sunita taught us this morning. Press **Ctrl + S** to save.
   - **Screen 1:** which claims should come first?
   - **Screen 2:** what must she always see, so that she can check the AI?
   - **The rules:** above Rs 1,00,000, what must the Approve button say, and where does the claim go?

   **Missed the class?** Use these: "are ready for assessment and have waited the longest", then "the amount claimed and the amount on the bill, side by side, with the customer's documents next to them", then "say 'Approve and send to supervisor', and move the claim to Awaiting supervisor, never straight to Approved".

3. Click inside the file, press **Ctrl + A**, then **Ctrl + C** (in the editor, Ctrl + C copies).
4. Open the Build page: https://aistudio.google.com/apps . Paste into the box where you describe your app, and start the build. It can take a few minutes. **You should see:** the app on the right, with a list of claims.
5. Check it yourself before anyone else sees it. Tick each line only if you clicked it and saw it:

   - [ ] The inbox shows ready claims first, and C-1204 is at the top
   - [ ] C-1202, C-1205 and C-1210 are in a separate group, each with its missing document
   - [ ] C-1204 shows both amounts and the customer's documents
   - [ ] The AI answer is labelled as a draft to check
   - [ ] C-1210 has no Approve button
   - [ ] C-1204 goes to Awaiting supervisor, not to Approved
   - [ ] C-1201 can be approved by the handler alone
   - [ ] Reject and Send back ask for a reason
   - [ ] Every screen says it is a prototype with made-up claims

6. Something wrong? Ask for **one small change at a time**. Say which screen, what you see, and what you want. Example: "On the decision screen, C-1210 shows an Approve button. Its status is Documents incomplete, so show only the two document buttons."
7. Take one screenshot of each screen.

**Is the Build page slow, or have you reached a limit?** Do not wait for it. Use version 1 on your own computer in the cloud, and continue with Job B:

```
python3 -m http.server 8080 --directory ~/fde/days/day-07/prototype-v1
```

Starts a small web server for the version 1 screens. Click **Web Preview** at the top right of Cloud Shell, then **Preview on port 8080**. **You should see:** the claims inbox. Press **Ctrl + C** in the terminal to stop it.

**Explore with AI**

- Open the **Code** tab and find `allowedActions`. Paste that function into an AI chat and ask it to explain each rule. Does it match the flow you drew on Day 6?
- Ask: "What can go wrong if people treat AI-written code as finished because it looks finished?"

**Save for your report:** one thing the tool got wrong or left out, and how you found it.

---

## Job B: let a handler try it

**The situation.** You know how your prototype works, so you cannot test it by clicking it yourself. You need someone who thinks like Sunita. An AI chat plays her, using a card that says who she is and what she tries. You show her each screen, she reacts, and you write down where she stops.

1. Open the handler card:

   ```
   cloudshell edit ~/fde/days/day-07/handler-card.md
   ```

   Opens the card that says who the handler is and what she tries. **You should see:** "Handler card: you are Sunita".

2. Copy all of the card into any free AI chat (never a paid one), and write: "Play this person. I show you my screens one at a time and describe them. React as she would, one reply at a time. Tell me what you would click."
3. Show her one screen at a time: list what is on it (the text, the numbers and the buttons), or paste a screenshot if your AI chat takes pictures. Do not say why anything is there. Give her one task at a time: "Pick the claim you would do first", "Tell me if C-1204 is fine", "Try to approve C-1210", "Tell me if C-1208 is fine".
4. Do what she says she would click, and describe what happens. Do not explain the screen. When she hesitates, ask: "What did you expect to see?"
5. Write each stop, surprise or correction in `feedback-log.md`, in her own words.

   ```
   cloudshell edit ~/fde/days/day-07/feedback-log.md
   ```

   Opens the worksheet in the editor.

**Check the AI's reactions.** An AI playing a handler can invent things. Keep only corrections that match Sunita's three rules on the card: (1) the oldest complete claim comes first, (2) every amount matches the bill, (3) nobody approves while a document is missing, and above Rs 1 lakh the supervisor signs too.

**Save for your report:** the moment that surprised you most.

---

## Job C: corrections become the specification

**The situation.** "She did not like it" helps nobody. "C-1210 must not show an Approve button" can be built and checked.

In `feedback-log.md`, take each correction and write:

- **The rule:** what the real version must do, in one sentence.
- **The test case:** a claim, what you do, and what must happen. Example: "Open C-1204. Click Approve and send to supervisor. The status becomes Awaiting supervisor."

You need at least **3 corrections** (1 if you are short of time), each with a rule and a test case. One of them must be about a wrong AI answer.

**Explore with AI**

- Give an AI chat one of your rules and ask: "How could this rule be misunderstood by a developer?" Then make the rule clearer.

---

## Job D: make one change

Choose the correction that matters most to the handler. Ask the Build page for that one change, then run your own test case on the new version. Write the result in `feedback-log.md`.

If you used version 1 in Job A, write the exact change you would ask for, and say how you would check it.

---

## Job E: commit, change or stop

**The situation.** The COO has five minutes. She needs a clear answer, not a tour of your screens.

```
cloudshell edit ~/fde/days/day-07/decision.md
```

Opens the worksheet. Fill it in. The numbers come from Day 6: a claim without missing documents takes 193 minutes today. If you want to check the 135 in the worksheet, its sum is written there.

**Explore with AI**

- Show an AI chat your outcome statement and ask: "What is unclear, or cannot be measured, in this sentence?" Then improve it.

---

## If you are stuck

| You see | What it means | Fix |
|---|---|---|
| The Build page says you reached a limit | The free version allows a limited number of requests | Use version 1 (see the end of Job A) and try again later |
| A blank or broken app | The first build failed | Ask: "The preview is blank. Find the error and fix it." If it still fails, start again with the same brief |
| The tool added a login or a database | It tried to be helpful | Ask: "Remove the login and the database. Keep the claims inside the app." |
| The claims or amounts are different | The end of the brief was not copied | Copy again with Ctrl + A, so that the claims data is included |
| `Address already in use` | Version 1 is already running | Use the Web Preview that is open, or press Ctrl + C in the first terminal |
| The terminal does not accept commands | The small web server is running in it | Press Ctrl + C, or open a new tab with the + button |

## Finished early? (extra)

- Open C-1208. The policy started seven weeks before the surgery. Does your screen make that hard to miss? Improve it, then test it again with the AI handler.
- The warning for different amounts compares two numbers that the AI gave us. On C-1204 both are the same, and one is wrong. Write how the real version could catch this.

## Write and hand in your field report

1. Read the template:

   ```
   cat ~/fde/days/day-07/report-template.md
   ```

   Prints the report template on the screen, so that you can copy it.
2. Write your report on your laptop, in your own words. Use your worksheets.
3. Read it once and ask: could I answer a follow-up question on this without notes?
4. On github.com, open your fork: `https://github.com/YOUR_GITHUB_USERNAME/k-square-learner-repo`
5. Click **Add file**, then **Create new file**. Name it `days/day-07/report.md`, paste your report, and click **Commit changes**.
6. Open the `days/day-07` folder in your fork, click **Add file**, then **Upload files**. Drag in your three screenshots and click **Commit changes**.

## Done when

- [ ] You have three working screens, or version 1 and a written list of changes
- [ ] A handler (played by an AI chat) tried them, and you wrote down at least 3 corrections (1 if you were short of time)
- [ ] Each correction has a rule and a test case
- [ ] `decision.md` says commit, change or stop, with an outcome statement
- [ ] Your field report and three screenshots are in your fork, in `days/day-07`
- [ ] You have finished today's AI Companion conversation

## What you can tell the COO tomorrow

"A handler, played by an AI set up with Sunita's rules, tried it. Here is what she corrected, what we change first, and the number we will measure again. Next, we test it with two of your real handlers." Tomorrow you meet her IT team, to find out where the real data lives.

## How this is graded

Your AI Companion conversation is graded: it asks about the day's work and plays the client, with follow-up questions. Your field report is read separately.
