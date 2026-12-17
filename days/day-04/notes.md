# Day 4 – ClaimDesk's full lifecycle on Kubernetes (my run)

Today the app went through everything a real deployment goes through: built into
versioned images, deployed next to its database, updated while serving traffic,
rolled back, scaled up and down, and broken on purpose — twice — to watch
Kubernetes heal it. The day had two halves: a morning lab that used the
instructor's images to teach the mechanics, and an afternoon where I rebuilt the
whole lifecycle with images built from my own repo. Field report:
[report.md](report.md).

## 0. The environment

| Piece | What it is |
|---|---|
| Cluster | two-node kubeadm cluster on EC2 in Singapore (`kmaster` control-plane + `kworker`), Ubuntu 24.04, Kubernetes v1.36.8, Weave CNI, containerd |
| Workstation | `kmaster` itself — Docker installed on it for image builds (the nodes run containerd, not Docker) |
| Code | my fork cloned to `~/k-square-learner-repo`; the app lives in `claims-app/` |
| Images | `nyshadav/claimdesk:v1` (original case) and `nyshadav/claimdesk:v2` (lowercase description) on Docker Hub |

An observation from the first check of the day: **every** pod on both nodes —
including `etcd`, the API server and CoreDNS — had restarted within the same
minute. That was the EC2 instances rebooting, and the kubeadm cluster came back
up on its own. One claim pod had been in `Error` and had already healed itself:
it had started before Postgres was ready, crashed, and Kubernetes restarted it.
Two lessons observed before the day even started.

## 1. Morning lab (instructor's images): the mechanics

- **PostgreSQL**: one YAML with a Secret (credentials), a Deployment with a
  `pg_isready` readiness probe, and a ClusterIP Service. The probe is what stops
  the app from talking to a database that is not accepting connections yet.
- **The app's Secret**: `kubectl create secret generic claimdesk-secret
  --from-literal=DATABASE_URL=... --dry-run=client -o yaml | kubectl apply -f -`
  — build the manifest without storing it, apply it, never echo the value.
- **The app**: `kubectl create deploy claimdeploy --image=vilasvarghese/claim:v1
  --replicas=3`, env injected from the Secret, a NodePort Service on 30080.
- **Rolling update + rollback**: `kubectl set image ... :v2`, then
  `kubectl rollout undo`.

The commands are mechanical. The afternoon tested whether I understood what each
one actually did.

## 2. Afternoon setup: a build machine on the master

The nodes run containerd, so Docker had to be installed on `kmaster`:

```bash
sudo apt-get update && sudo apt-get install -y docker.io
sudo usermod -aG docker ubuntu
```

`docker ps` then failed with *permission denied* — group membership only applies
to a **new login**. Exit, reconnect, and it worked. Two greps in my repo shaped
the day: `/admin/crash` exists in the app but is gated behind
`enable_crash_endpoint: bool = False` (so Task 7 needs an env var, not a code
change), and my leftover practice pod `nyshadapod` got deleted.

## 3. Task 1 – my own v1 image

```bash
cd ~/k-square-learner-repo/claims-app
docker build -t nyshadav/claimdesk:v1 .
```

Then the standalone test — the app plus its own private Postgres on a Docker
network, no Kubernetes involved:

```bash
docker network create claims-net
docker run -d --name claims-db --network claims-net \
  -e POSTGRES_USER=claims -e POSTGRES_DB=claims -e POSTGRES_PASSWORD=... \
  postgres:16-alpine
docker run -d --name claims-app --network claims-net -p 8000:8000 \
  -e DATABASE_URL="postgresql://claims:...@claims-db:5432/claims" \
  nyshadav/claimdesk:v1
```

First run: the app container **exited immediately** (`Exited (3)`). The logs
showed `connection refused` — the app started before Postgres was accepting
connections, `init_db()` failed, and a plain `docker run` has no restart policy,
so it just stayed dead. The honest fix: `pg_isready` until it said *accepting
connections*, re-run the container, and the verification trio passed
(`{"status":"ok"}`, a created claim, the list in **original case**).

Published it: `docker login` (device-code flow) and `docker push
nyshadav/claimdesk:v1`.

**Learning:** the boot-order problem is not a Kubernetes quirk — it is an
ordering problem that exists everywhere. Readiness checks exist because apps and
databases do not come up in lockstep.

## 4. Task 2 – v2: the lowercase change, code first

Edited `list_claims` in `claims-app/app/main.py`:

```python
@app.get("/claims", response_model=list[Claim])
def list_claims(limit: int = 50):
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM claims ORDER BY id DESC LIMIT %s", (limit,)).fetchall()
    for row in rows:
        row["description"] = (row["description"] or "").lower()
    return rows
```

Details worth remembering: the transformation runs **after** the `with` block
(rows are fetched inside the connection, changed outside it), and
`(row["description"] or "")` guards against a NULL description. Only `GET
/claims` changed — the assignment scoped the behavior to that endpoint.

Built, tested (same claim, now lowercase), pushed:

```bash
docker build -t nyshadav/claimdesk:v2 .
docker rm -f claims-app && docker run -d --name claims-app \
  --network claims-net -p 8000:8000 \
  -e DATABASE_URL="postgresql://claims:...@claims-db:5432/claims" \
  nyshadav/claimdesk:v2
docker push nyshadav/claimdesk:v2
```

![Docker Hub with both tags, v1 and v2](day4-01-dockerhub-v1-v2.png)

One honest gap: I chose not to commit this change to git today — the lowercase
code exists only on `kmaster`'s disk and inside the v2 image. The
versioned-code ↔ versioned-image link is weaker for v2 than for v1; noted here
so it gets closed.

## 5. Task 3 – my v1 on the cluster, 2 replicas

The morning's Postgres, Secret and NodePort Service all stayed. Only the
deployment's image changed:

```bash
kubectl set image deploy/claimdeploy claim=nyshadav/claimdesk:v1
kubectl scale deploy/claimdeploy --replicas=2
```

Watching `kubectl get pods` right after was a rolling update in miniature: the
old ReplicaSet's pods `Terminating` while the new ReplicaSet's pods came up.
Verification: the deployment's image read `nyshadav/claimdesk:v1`, and the
Service's endpoints listed both pod IPs.

![My v1 deployed, 2 replicas, claims in original case](day4-02-task3-deploy-v1-2replicas-original-case.png)

Then the surprise: `curl localhost:30080/claims` → `[]`.

### Where the morning's data went

`postgres.yaml` mounts **no volume at all** — Postgres wrote to the container's
writable layer. When the nodes rebooted that morning, kubelet rebuilt the
Postgres container from its image, and a rebuilt container's writable layer is
empty. `init_db()` then created a fresh, empty database. No pod was ever
deleted; the data still died. I POSTed two fresh claims (`id` 1 and 2) so the
upgrade test would have something to protect.

**Learning:** without a volume, data dies with every container replacement —
reboot, restart, anything. Persistence is a *configuration* decision, and its
absence is silent.

## 6. Task 4 – rolling update v1 → v2 (mine)

```bash
kubectl rollout history deployment/claimdeploy   # the revision list
kubectl set image deploy/claimdeploy claim=nyshadav/claimdesk:v2
kubectl get pods -l app=claimdeploy              # immediately!
```

The mixed frame — old pods still `Running`/`Terminating` next to a new pod in
`ContainerCreating` — is a rolling update visible in one screen:

![Old and new ReplicaSet pods overlapping mid-update](day4-03-task4-rolling-update-v1-to-v2-mixed-pods.png)

`kubectl rollout status` → *successfully rolled out*. Then the two claims that
had to survive the upgrade:

![Lowercase descriptions, both claims still present](day4-04-task4-claims-lowercase-v2.png)

Lowercase descriptions (v2 code serving) with both claims still present — the
update replaced only app pods and never touched the Postgres pod. That contrast
is the whole point of a rolling update: **the code rolls, the data stays.**

## 7. Task 5 – rollback

Found the revision holding my v1 image in `rollout history`, then rolled back to
it with `kubectl rollout undo deployment/claimdeploy --to-revision`. A plain
`undo` would not have been enough: my last template change (the crash-endpoint
env var) sat on top of v2, so the "previous" revision was not v1. Verification:
the image read `nyshadav/claimdesk:v1` again and the claims returned in
**original case**.

![Rollback verified: history, image back to v1, original case restored](day4-05-task5-rollback-verified-v1-original-case.png)

One fingerprint in that screenshot: the revision I rolled back **to** is missing
from `rollout history` (the list jumps 3 → 5). Kubernetes did not copy that
revision's template into a new revision — it **reused its ReplicaSet** as the
current one and renumbered it. The replacement pods' hash matched the old v1
ReplicaSet exactly, which is how I could tell the rollback was real.

## 8. Task 6 – scaling 2 → 5 → 1

```bash
kubectl scale deploy/claimdeploy --replicas=5   # Pending → ContainerCreating → Running
curl -s localhost:30080/health                  # served throughout the change
kubectl scale deploy/claimdeploy --replicas=1   # everything Terminating but one survivor
curl -s localhost:30080/claims                  # still serving
```

Scale-up: new pods joined through `Pending`/`ContainerCreating` while the
service kept answering. Scale-down: five pods became one, the rest visible as
`Terminating`, and the claims kept flowing. (Screenshots for this task were
missed in the flow — the states above are from the terminal transcript.)

## 9. Task 7 – self-healing, two different mechanisms

### Delete a pod → the ReplicaSet replaces it

```bash
kubectl get pods -l app=claimdeploy -o wide     # note name + IP
kubectl delete pod claimdeploy-b9f49b89f-2scg6  # was 10.44.0.4
kubectl get pods -l app=claimdeploy             # immediately
```

Within about a second a **brand-new pod** (`...-gmdkm`) was Running — at a new
IP (`10.44.0.1`). The ReplicaSet noticed a missing pod and created a
replacement; the new pod has a new identity.

![Pod deleted, replacement running with a new name and IP](day4-08-task7-pod-deleted-replacement-new-ip.png)

### Crash the container → kubelet restarts it in place

First the demo switch had to be on — and note this changed the pod template, so
it was itself a rolling update (new ReplicaSet `b9f49b89f`):

```bash
kubectl set env deploy/claimdeploy ENABLE_CRASH_ENDPOINT=true
```

Then, against a pod's IP taken fresh from `-o wide`:

```bash
curl -i -X POST http://10.44.0.5:8000/admin/crash
kubectl get pods -l app=claimdeploy
```

The curl got **no reply at all** — the handler calls `os._exit(1)`, so the
process died mid-request. The same pod showed the restart counter increment, and
a minute later it was `1/1 Running` again — **same pod name, same IP**.

![Same pod recovered in place, RESTARTS 1](day4-09-task7-crash-same-pod-restarts-1.png)

The distinction the whole task was built around:

| What I did | Who noticed | What it did | Pod identity after |
|---|---|---|---|
| `kubectl delete pod` | the **ReplicaSet** controller | created a replacement pod | **new** name, new IP |
| `POST /admin/crash` | the **kubelet** on the node | restarted the container inside the same pod | **same** name, same IP, RESTARTS +1 |

## 10. Errors I hit today and what each meant

| What I saw | What it meant | Fix |
|---|---|---|
| `permission denied ... docker.sock` right after install | group membership applies only to new logins | exit + reconnect (or `newgrp docker`) |
| app container `Exited (3)`, `connection refused` | app started before Postgres accepted connections; plain `docker run` has no restart policy | `pg_isready` until ready, re-run the container |
| three `curl -s` calls printing nothing | `-s` hides failures as well as progress | diagnose with `docker ps -a` + `docker logs` |
| git `Author identity unknown` | brand-new machine, no git identity | `git config --global user.name / user.email` |
| `[]` from `/claims` after the node reboot | Postgres had no volume; the rebuilt container lost its writable layer | POST fresh claims; the real fix is a volume |
| `bash: real-pod-ip: No such file or directory` | typed the placeholder `<real-pod-ip>` literally — bash read it as a redirect | replace placeholders with real values (twice today) |
| `pods "..." not found` / `couldn't connect to 10.44.0.4` | pod name and IP from an hour earlier — pods are disposable | always read names/IPs fresh from `get pods -o wide` |
| `the server doesn't have a resource type "pod1"` | typo in the resource type | `kubectl delete pod <name>` |
| Task 6 executed before Task 5's rollback | the assignment's order builds each state on the previous one; evidence from the wrong state contradicts the story | re-ran the sequence in order after the rollback |
| revision 4 missing from `rollout history` | `--to-revision` reuses the target revision's ReplicaSet and renumbers it | not an error — the rollback's fingerprint |

## 11. What I learned

1. **Every Deployment revision is a ReplicaSet.** Rolling updates create them,
   rollbacks reuse and renumber them, and the hash in each pod's name says
   which one it belongs to.
2. **A rolling update overlaps old and new** — the Service never runs out of
   backends, and whatever lives outside the pod template (the database) does
   not move at all.
3. **Self-healing is two different mechanisms.** Pod deleted → the ReplicaSet
   makes a new one (new identity). Container crashed → the kubelet restarts it
   in place (same identity, RESTARTS +1).
4. **No volume means no survival.** The claims died without a single pod being
   deleted — a node reboot rebuilt the Postgres container and its writable
   layer with it. Persistence must be configured, never assumed.
5. **An image tag is a promise tied to a commit.** v1 was built from committed
   code; v2's edit exists only on the workstation — that gap in the pipeline is
   the next thing to close.
6. **`kubectl set env` is a rollout too** — any pod-template change, even an
   environment variable, creates a new revision and replaces pods.
7. **Readiness checks solve boot order** — `pg_isready` in the pod spec and
   `pg_isready` in my Docker test were the same lesson at two scales.
8. **Identities are disposable; state is perishable** — re-read pod names and
   IPs before acting on them. Stale identifiers fail loudly (`NotFound`,
   connection refused), which is better than silently touching the wrong thing.
9. **Placeholders in instructions (`<like-this>`) are meant to be replaced** —
   typing them literally costs a bash error and, in the crash test, a missed
   screenshot.

## 12. Still running at end of day

- the cluster itself (`kmaster` + `kworker`) — stays up for class
- the standalone Docker test stack on `kmaster` (`claims-db`, `claims-app`,
  `claims-net`) — remove once screenshots are done:
  `docker rm -f claims-app && docker rm -f claims-db && docker network rm claims-net`
- the v2 lowercase code change — built into the pushed image but still
  uncommitted in `~/k-square-learner-repo`
