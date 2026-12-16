# Day 3 – ClaimDesk's server as code (my AWS Terraform run)

Day 2 ran the app on Kubernetes; the server underneath it was still hand-made.
Today ([day-03 task](task.md)) the server itself becomes code with Terraform: a
security group ("the door"), an EC2 server that installs ClaimDesk on first
boot, an S3 bucket for claim documents — and the two tests Ramesh asked for:
*anyone* can rebuild it from the files, and *hand-made* changes get caught.
Field report: [report.md](report.md).

## 0. My environment differs from the task text

| Task text assumes | What I actually used |
|---|---|
| Class VM, one learner per account | Ubuntu EC2 control box `i-0550f2779f8014cf2`, user `ubuntu`, region `ap-south-1`, shared account `598337577732` with a teammate doing the same task in parallel |
| Clone of the class repo at `~/day3` | cloned `day-03-start`; later moved all work (and Terraform's state) into my fork's clone, `origin` = my fork, branch `day-03` |
| Laptop browser opens `app_url` | office FortiGate firewall blocks bare-IP HTTP — my phone on mobile data became the test browser |

Identity check first, same as Day 2:

```bash
aws sts get-caller-identity --query '[Account,Arn]' --output text
```

```text
598337577732    arn:aws:sts::598337577732:assumed-role/eksroleec2-n/i-0550f2779f8014cf2
```

## 1. The morning: capacity, not code

The first `apply` built the door, then refused the server:

```text
Error: creating EC2 Instance: ... api error VcpuLimitExceeded: ... vCPU limit
of 8 allows for the instance bucket ...
```

Diagnosis was read-only — nothing deleted, nobody asked permission later than
needed:

```bash
aws ec2 describe-instances --region ap-south-1 \
  --filters "Name=instance-state-name,Values=running,pending" \
  --query 'Reservations[].Instances[].{ID:InstanceId,Cluster:Tags[?Key==`aws:eks:cluster-name`]|[0].Value,Profile:IamInstanceProfile.Arn}' \
  --output table
```

Four running t3.micros = 8/8 vCPU: my control box, my teammate's box, and two
worker nodes of an EKS cluster named `claimdesk-dev` — which turned out to be
**mine**, created earlier in the day (my Day-2 cluster `nyshada-cluster` had
been deleted by someone else in the meantime). Since today's task needs zero
Kubernetes, I scaled my own cluster's node group to zero and then deleted the
node group and cluster:

```bash
aws eks update-nodegroup-config --cluster-name claimdesk-dev \
  --nodegroup-name main --scaling-config minSize=0,desiredSize=0 --region ap-south-1
aws eks delete-nodegroup  --cluster-name claimdesk-dev --nodegroup-name main --region ap-south-1
aws eks delete-cluster    --cluster-name claimdesk-dev --region ap-south-1
```

**Learning:** on a shared account, vCPU capacity is a shared budget. Diagnose
read-only, free only your own resources, coordinate the rest.

## 2. The door-name collision (and the lost state)

The next apply failed with `InvalidGroup.Duplicate: claimdesk-door already
exists` — and `terraform state list` showed only the AMI lookup. My state no
longer matched reality: the working folder had been re-created during the
confusion, and the door I had built was deleted from the other side — my
teammate had hit the *same fixed name* and cleaned it as a "leftover".

The fix that made the rest of the day stable was one line of code:

```hcl
name = "claimdesk-door-nyshada"   # unique per person, committed to my fork
```

**Learning:** fixed resource names + a shared account = collisions by design.
Unique names prevent it, and the fix belongs in git — not in anyone's memory.

(Same morning: git refused to operate in a repo owned by root while I was
`ubuntu` — "dubious ownership" — fixed once with
`sudo chown -R ubuntu:ubuntu`. One user, one home, all day.)

## 3. Moving Terraform's brain into my repo's clone

Terraform's memory (the state) lived in the class clone; my work belonged in my
fork's clone. Moved both together:

```bash
cp -a ~/day3/server/. ~/k-square-learner-repo/server/
```

Verification, in the new home:

```bash
terraform state list
```

```text
data.aws_ami.ubuntu
aws_instance.claimdesk
aws_security_group.door
```

```bash
terraform plan
```

```text
No changes. Your infrastructure matches the configuration.
```

The commit stayed clean — only `server/main.tf` (the rename); `.gitignore`
kept `.terraform/`, `*.tfstate*` and `terraform.tfvars` out.

**Learning:** the state file is Terraform's memory — portable between folders
(the `No changes` plan proves the transplant), but never committed and never
shared.

## 4. Job A – a home for claim documents

New file `server/storage.tf`: one S3 bucket with `bucket_prefix =
"claimdesk-documents-"` (AWS appends a unique ending — bucket names are unique
worldwide) and an output printing the final name. New buckets are private by
default, which is exactly what customer documents need.

```text
Plan: 1 to add, 0 to change, 0 to destroy.      ← door & server only "Refreshing"
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
documents_bucket = "claimdesk-documents-6b67904d2198aa67a8d0e5a299"
```

`aws s3 ls` then showed **two** `claimdesk-documents-` buckets — mine and my
teammate's, created 90 seconds apart. The prefix-plus-suffix naming let both
coexist; the door's hardcoded name could not. Two design choices, two very
different shared-account outcomes.

Checks from the "explore" questions, in my terminal: `terraform plan` right
after the apply → still `No changes` (idempotency: applying twice builds
once); `aws s3 ls` lists the bucket with no server involved.

## 5. Job B – somebody left the door open

Played the Saturday-night colleague — one hand-made command:

```bash
aws ec2 authorize-security-group-ingress --group-id $(terraform output -raw door_id) \
  --protocol tcp --port 80 --cidr 0.0.0.0/0        # → "Return": true
```

Phone on mobile data: the page opened (the morning door allowed only my
laptop's address). Monday morning, knowing nothing:

```text
~ aws_security_group.door will be updated in-place
  - "0.0.0.0/0"
Plan: 0 to add, 1 to change, 0 to destroy.
```

That gap between reality and code is **drift**. `apply` → `1 changed`;
`plan` → `No changes`; phone → timeout. A security group drops silently, so
"took too long to respond" *is* the firewall working.

## 6. Job C – the handover test

```bash
terraform destroy        # → 3 destroyed (bucket, instance, door) in ~30 s
git clone --branch day-03-start https://github.com/ayushrajsd/k-square-learner-repo ~/handover
cp ~/k-square-learner-repo/server/storage.tf ~/handover/server/   # never committed → not handed over
cd ~/handover/server && cp terraform.tfvars.example terraform.tfvars && nano terraform.tfvars
terraform init
time terraform apply     # → Plan: 3 to add → yes
```

```text
Apply complete! Resources: 3 added, 0 changed, 0 destroyed.
real    0m32s
```

The server's own install log (via `aws ec2 get-console-output ... | grep -i
claimdesk`) showed the four steps finishing: `ClaimDesk is ready` at 73.7
seconds of server uptime.

The phone test needed one honest detour: the fresh door again allowed only my
laptop's address, and my laptop sits behind the office FortiGate that blocks
bare-IP HTTP entirely. So: temporary `0.0.0.0/0`, phone test passed, then
`terraform plan` caught the drift **again** (same `~` / `-` / `1 to change`)
and `apply` closed it. Second drift catch of the day.

`GET /claims` → `[]` — everything came back except the data. Code is not a
backup of data.

## 7. Job D – reading a dangerous plan

One line added to `terraform.tfvars` (changing the app's environment label,
`dev` → `demo`):

```text
Plan: 1 to add, 0 to change, 1 to destroy.     ← the server "must be replaced" (-/+)
```

Why: the setting is baked into the server's first-boot script
(`user_data_replace_on_change = true`) — AWS cannot patch a running server's
bootstrap, so a new server rises and the old one, database and all, is
destroyed. **Did not apply.** Removed the line (`sed -i '$d' terraform.tfvars`);
`plan` → `No changes`. One word in a settings file, one database gone.

## 8. Errors I hit today and what each one meant

| What I saw | What it meant | How it was fixed |
|---|---|---|
| `VcpuLimitExceeded` creating the instance | account at its 8-vCPU on-demand cap, fully used | read-only diagnosis; scaled my own idle EKS node group to 0, deleted my idle cluster; re-applied unchanged |
| `InvalidGroup.Duplicate` (claimdesk-door) | hardcoded name; my teammate's door held it | renamed ours in code (`claimdesk-door-nyshada`) and committed the fix |
| `terraform state list` showed only the AMI lookup; `import` failed ("non-existent remote object") | my state no longer matched reality — folder recreated, old door deleted from the other side | rebuilt fresh with the unique name instead of importing |
| git "dubious ownership in repository" | repo cloned as root, operated as `ubuntu` | `sudo chown -R ubuntu:ubuntu` (one-time ownership fix) |
| FortiGuard "Access Blocked — Unrated" on the laptop's `curl` | office firewall filters bare-IP plain HTTP before it leaves the building | phone on mobile data became the test browser — a real client-network finding for the report |
| Phone: "took too long to respond" | the fresh door silently drops unknown IPs — working as designed | temporary `0.0.0.0/0` for the test, then `plan` + `apply` closed it |

## 9. What I learned

1. **State is Terraform's memory** — portable between folders (proven by
   `plan` → `No changes` after the move), never committed, and misleading when
   it diverges from reality.
2. **Read the plan before `yes`.** `+` creates, `~` updates in place,
   `-/+` replaces — and replacement kills the data on the disk. Job D was this
   lesson in its purest form.
3. **Drift** is reality diverging from code; `plan` detects it, `apply`
   repairs it. Caught it twice today, on two different servers.
4. **Idempotency:** applying the same code again builds nothing new.
5. **Unique names** (or generated suffixes, like the bucket) are what make
   shared accounts survivable — and naming fixes belong in git.
6. **Capacity is a shared budget** on team accounts: diagnose read-only, free
   only your own resources, coordinate the rest.
7. **Code is not a backup of data** — the rebuild returned infrastructure,
   not the claims (`[]`).
8. **Corporate networks filter bare-IP HTTP** (FortiGuard "Unrated"); real
   clients need a domain + HTTPS or a firewall exception. Plan the test path
   before assuming the browser works.
9. **One user, one home, one identity** per machine-day: root vs `ubuntu`
   caused half the morning's confusion (paths, credentials, ownership).

## 10. End-of-day cleanup

To run after the report is committed (outputs to be pasted here afterwards):

```bash
cd ~/handover/server && terraform destroy      # 3 things → yes
aws ec2 describe-instances --region ap-south-1 --filters "Name=instance-state-name,Values=running,pending" \
  --query 'Reservations[].Instances[].{ID:InstanceId,Name:Tags[?Key==`Name`]|[0].Value}' --output table
sudo poweroff
```

Only the two control boxes should remain; my teammate's bucket and door are
theirs to clean.
