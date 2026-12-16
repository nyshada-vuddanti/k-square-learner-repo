# Day 3 field report: ClaimDesk's server, built from code

Prepared for Ramesh Iyer's team, Meridian Mutual.

## 1. Summary for Ramesh (4 to 6 lines)

Yes — your team can rebuild ClaimDesk without me. Everything the server needs is described in plain text files ("infrastructure as code"); today I deleted the whole setup and rebuilt it from a fresh copy of the code, and the server installed and started ClaimDesk by itself. Its own install log shows it ready about 74 seconds after first boot. Who can open it: only the internet addresses listed in the code — by default, just ours. And if someone changes the firewall by hand, the next routine `terraform plan` catches the difference and reverts it; we tested exactly that today.

## 2. What I did

### Job A: a home for claim documents

- **My "Plan: ..." line:** `Plan: 1 to add, 0 to change, 0 to destroy.`
- **My guess beforehand:** [one line — what did you expect the plan to add, and why?]
- **Why it matters to Meridian:** customer claim photos now have a home in an Amazon S3 bucket — separate cloud storage, private by default — described in the same code as everything else. Because it is not a folder on the server's disk, replacing the server never touches the documents.

### Job B: somebody left the door open

- **What `terraform plan` showed me:** the security group (the server's "door") marked `~` (will be updated in place), the hand-added "allow the whole internet" rule marked with `-` (to be removed), and `Plan: 0 to add, 1 to change, 0 to destroy.`
- This difference between the code and the real world is called **drift**. Terraform found the Saturday-night change on its own, and one `apply` put the door back exactly as the code says. After that, `plan` reported "No changes", and the page that opened from outside in the morning no longer loaded.
- **What I would ask before closing the door at a real client:** I would close it immediately if customer data or systems are exposed — an open port is not a change request, it is an incident risk — and at the same moment tell the team what I closed and ask whether the opening was intentional, because a legitimate temporary opening should be a code-reviewed, time-boxed rule, not a hand-made one. *(adjust this to your own view before committing)*

### Job C: the handover test

- **How long the rebuild took:** Terraform created the new setup in about half a minute, and the server was serving ClaimDesk within roughly two minutes end to end; its own log shows the four install steps finishing with "ClaimDesk is ready" at 74 seconds of server uptime.
- **What came back, and what did not:** the server, the door and the documents bucket all came back — as brand-new things, with a brand-new internet address. The claim data did not: the API returned an empty list, `[]`. Code is not a backup of data.
- Two handover details worth knowing: the bucket file had to be copied across by hand because it was never committed — a file that exists only on my machine is not handed over — and our security group uses a unique name in the code, because on a shared account two teams built doors with the same generic name and blocked each other; the fresh copy received our renamed file.

## 3. One risk I see

The database runs on the same server as the application, on the server's own disk. Today, changing one word in the settings file (the app's environment label, `dev` to `demo`) made Terraform plan a full server replacement — new machine, old one destroyed, every claim on its disk gone with it. At a real client that is the difference between a small change and a data-loss incident. The first check after any such change: run `terraform plan` and read it for `-/+` ("must be replaced") before approving anything. The durable fix is to move data to storage that does not share the server's fate.

## 4. How I used AI

- **The most useful question I asked, and what I learned:** what the symbols in a Terraform plan mean before approving it (`~` = update in place, `-/+` = destroy and recreate), and what drift is. It changed how I read every plan today — the plan is the safety check, and reading it is the job.
- **One thing the AI told me that I checked in my own terminal, and what I found:** that running `plan` right after an `apply` should ask for nothing new (Terraform calls this idempotency — applying the same code again changes nothing). I ran it and got `No changes. Your infrastructure matches the configuration.` I also confirmed with `aws s3 ls` that the new bucket exists as its own item in AWS, with no server involved.

## 5. One problem I hit

The morning's first build failed with `VcpuLimitExceeded`. What it meant: our shared AWS account may run at most 8 vCPUs of on-demand machines, and all 8 were already in use — my control box, my teammate's machines and the worker nodes of a practice cluster. The constraint was the account, not my code. How I fixed it: read-only checks first (list running instances, check the cluster's node group), then scaled the idle cluster's node group to zero machines to free capacity, and re-applied — the same code then built successfully with no changes. A second, smaller wall the same day: the firewall's name is fixed in the code, and on a shared account two teams hitting the same name delete each other's resources; renaming ours in the code and committing the fix ended the collisions.
