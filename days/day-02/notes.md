# Day 2 – ClaimDesk on Kubernetes (my AWS/EKS run)

Day 1 built and pushed the optimized image `nyshadav/claimdesk:day1`
(see [day-01 notes](../day-01/notes.md): multi-stage build, 1.75 GB → 252 MB,
non-root `appuser`, `HEALTHCHECK` on `/health`). Today that image runs on
Kubernetes, behind a Service, with its own PostgreSQL.

## 0. My environment differs from the task text

| Task text assumes | What I actually used |
|---|---|
| Google Cloud GKE cluster `fde`, zone `asia-south1-a` | AWS EKS cluster `nyshada-cluster`, region `ap-south-1`, node group `nyshada-nodegroup` |
| Artifact Registry `asia-south1-docker.pkg.dev/<PROJECT>/...` | Docker Hub: `nyshadav/claimdesk:day1` (pulled directly, no ECR step) |
| `fde-vm` with gcloud | Ubuntu EC2 control box with AWS CLI + kubectl + git |

**Shared-account safety.** This AWS account (598337577732) also holds my
teammate's `sai-cluster` and instances named `productionTest` and `sai-test`.
Before touching anything I ran read-only identity checks:

```bash
aws sts get-caller-identity --query '[Account,Arn]' --output text
kubectl config current-context
```

```text
598337577732    arn:aws:sts::598337577732:assumed-role/eksroleec2-n/i-0550f2779f8014cf2
nyshada-cluster
```

Everything I ran was scoped to `nyshada-*` resources only. Nothing of my
teammate's was touched.

**Quota constraint (learned the hard way by my teammate).** The account-wide
On-Demand vCPU quota is already fully consumed, so scaling an On-Demand node
group **up** fails with `VcpuLimitExceeded` and leaves the node group DEGRADED
while the ASG retries forever. The proven workaround is a Spot node group
(`aws eks create-nodegroup --capacity-type SPOT`; Spot has a separate quota).
I did not need extra capacity today, so I made no node group changes.

My nodes: 3 × t3.micro, each capped at `MAXPODS: 4` (EKS derives this from the
networking limits of the instance type — t3.micro gets 4):

```bash
kubectl get nodes -o custom-columns=NAME:.metadata.name,MAXPODS:.status.capacity.pods
```

```text
NAME                                            MAXPODS
ip-192-168-1-192.ap-south-1.compute.internal    4
ip-192-168-33-8.ap-south-1.compute.internal     4
ip-192-168-55-116.ap-south-1.compute.internal   4
```

## 1. Starting point: diagnosing why my pods were 0/1

My first `kubectl get pods` showed both app copies broken (the starting point
my teammate had also hit):

```text
NAME                         READY   STATUS             RESTARTS         AGE     IP               NODE
claimdesk-7f694c44cc-96lnb   0/1     CrashLoopBackOff   44 (2m26s ago)   3h24m   192.168.20.34    ip-192-168-1-192...
claimdesk-7f694c44cc-q2tpq   0/1     CrashLoopBackOff   44 (3m13s ago)   3h24m   192.168.34.171   ip-192-168-33-8...

deployment.apps/claimdesk       0/2   2   0
deployment.apps/nyshada-nginx   0/0   0   0        (my old practice deployment, scaled down)

service/kubernetes   ClusterIP   10.100.0.1   443/TCP    ← only this service existed
```

Warning events were just `BackOff` (the restart loop itself), so the real
answer was in the logs. `kubectl logs <POD> --tail=30` for both pods ended with:

```text
INFO:     Started server process [1]
INFO:     Waiting for application startup.
  File "/app/app/main.py", line 37, in lifespan
    init_db()
  File "/app/app/db.py", line 26, in get_conn
    with psycopg.connect(settings.database_url, ...) as conn:
psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused
        Is the server running on that host and accepting TCP/IP connections?

ERROR:    Application startup failed. Exiting.
```

**Root-cause chain** (the app dials `127.0.0.1` — the database should never be
there):

1. PostgreSQL had **never been deployed** — no `postgres` Deployment/Service
   existed, and the app's startup code (`lifespan` → `init_db()`) requires it.
2. The running Deployment was created from an **older manifest** using an ECR
   image (`...ecr.ap-south-1.amazonaws.com/dev/claimdesk:latest`) and did not
   inject the `DATABASE_URL` env var from the Secret.
3. When `DATABASE_URL` is missing, the app falls back to its built-in default
   (`app/settings.py`):
   `database_url: str = "postgresql://claims:claims@localhost:5432/claims"`
   → that is exactly the `127.0.0.1:5432` connection being refused.
4. Startup fails → container exits → Kubernetes restarts it → CrashLoopBackOff
   (44 restarts over 3h24m).

**Ruled out "Too many pods"** (teammate's cause #1): no pods were Pending, and
pod counts per node were 2 / 3 / 2 against `MAXPODS=4` — there was headroom.

```bash
kubectl get pods -A -o wide --no-headers | awk '{print $8}' | sort | uniq -c
```

```text
  2 ip-192-168-1-192.ap-south-1.compute.internal
  3 ip-192-168-33-8.ap-south-1.compute.internal
  2 ip-192-168-55-116.ap-south-1.compute.internal
```

**Learning:** `describe pod` Events tell you *where* a pod fails (scheduling,
pulling, running), and `logs` tell you *why* the process fails. A
CrashLoopBackOff with "connection refused to 127.0.0.1" means the app never got
its database address — an env/manifest problem, not an app bug.

## 2. Completing the 3 manifest TODOs

Inspecting the clone first (read-only) showed an earlier attempt had left it in
a half-fixed state:

- `image:` was edited to `asia-south1-docker.pkg.dev/nyshadav/claimdesk/claimdesk:day1`
  — the **GCP registry address with my Docker Hub username**: that image exists
  in neither place that line implies.
- exactly **1** `CHANGE_ME` still present in `config.yaml` → the two Secret
  password fields did **not** match (the exact failure TODO 1 warns about).
- a stray empty `app.yaml` (0 bytes) in `claims-app/`.

I fixed all three TODOs with `sed`:

```bash
# TODO 2: replicas 1 -> 2 (removes the resolved TODO comment)
sed -i 's|replicas: 1.*|replicas: 2|' k8s/app.yaml

# TODO 3: real Docker Hub image (removes the resolved TODO comment lines)
sed -i -e 's|image: .*|image: nyshadav/claimdesk:day1|' \
       -e '/# TODO (3 of 3)/d' \
       -e '/# The task gives a one-line command/d' k8s/app.yaml

# TODO 1: ONE password, generated on this box, written into BOTH fields
PW=$(openssl rand -hex 8)
sed -i -e "s|POSTGRES_PASSWORD: .*|POSTGRES_PASSWORD: \"$PW\"|" \
       -e "s|DATABASE_URL: .*|DATABASE_URL: \"postgresql://claims:$PW@postgres:5432/claims\"|" \
       -e '/^# TODO (1 of 3)/,+2d' k8s/config.yaml
unset PW
rm app.yaml   # stray empty file from the earlier attempt
```

The password was generated **on the machine** (`openssl rand -hex 8` → 16
letters/digits, satisfying the "only letters and numbers" rule) and never
printed or committed. `k8s/config.yaml` contains the real password and is
**never committed** — I verified the task's own check now passes:

```bash
grep -rn "CHANGE_ME\|YOUR_PROJECT_ID" k8s/
```

```text
(no output — clean)
```

```bash
grep -n "replicas\|image:" k8s/app.yaml
```

```text
10:  replicas: 2
21:          image: nyshadav/claimdesk:day1
```

**Learning:** overwriting **both** password fields from one generated value is
simpler and safer than trying to repair a half-matching pair. TODO comments
must be deleted, not just their targets — the verify `grep` scans comments too.

## 3. Deploying: settings and database first

```bash
kubectl apply -f k8s/config.yaml -f k8s/postgres.yaml
```

```text
configmap/claimdesk-config created
secret/claimdesk-secret created
deployment.apps/postgres created
service/postgres created
```

```bash
kubectl rollout status deployment/postgres --timeout=180s
```

```text
deployment "postgres" successfully rolled out
```

```text
postgres-5b8785d7fd-fmdrt   1/1   Running   0   42s   192.168.60.54   ip-192-168-55-116...
service/postgres   ClusterIP   10.100.39.121   5432/TCP
```

**Learning:** deploy the database before the app. The app runs `init_db()` at
startup; if Postgres is not up, every app pod crashes in a loop. Deploying
DB-first is what turned my teammate's crash session into a working one.

## 4. Deploying the app

```bash
kubectl apply -f k8s/app.yaml
```

```text
Warning: resource deployments/claimdesk is missing the kubectl.kubernetes.io/last-applied-configuration annotation which is required by kubectl apply. ...
deployment.apps/claimdesk configured
service/claimdesk created
```

The Warning was benign: the old Deployment had been created without
`kubectl apply` (so kubectl had no record of what it last applied); kubectl
patched the annotation automatically and rolled the deployment.

```bash
kubectl rollout status deployment/claimdesk --timeout=300s
```

```text
deployment "claimdesk" successfully rolled out
```

The old crashing pods (ECR image) were replaced automatically — no manual
pod deletion needed:

```text
NAME                         READY   STATUS    RESTARTS   AGE   IP               NODE
claimdesk-6499d76cd7-6mnz7   1/1     Running   0          21s   192.168.13.192   ip-192-168-1-192...
claimdesk-6499d76cd7-rhjhw   1/1     Running   0          30s   192.168.60.189   ip-192-168-55-116...
postgres-5b8785d7fd-fmdrt    1/1     Running   0          2m21s 192.168.60.54    ip-192-168-55-116...

claimdesk   ClusterIP   10.100.124.56   80/TCP
postgres    ClusterIP   10.100.39.121   5432/TCP
```

**Learning:** `kubectl apply` on an existing Deployment updates it in place
(new ReplicaSet, rolling replacement of pods) and creates any missing objects
(here, the Service) from the same file.

## 5. End-to-end verification

```bash
kubectl port-forward svc/claimdesk 8080:80 &     # tunnel Service port 80 → localhost 8080
curl -s localhost:8080/health
```

```text
{"status":"ok"}
```

```bash
python3 scripts/seed.py http://localhost:8080
```

Ran clean — the script POSTs 4 sample claims and prints `created claim 1..4`.
(`seed.py` is **not** idempotent: each run POSTs the same 4 samples again, so
re-running it would duplicate rows. `curl -s localhost:8080/claims` is the
read-only proof of what is stored.)

```bash
curl -s localhost:8080/claims
```

```text
[{"policy_number":"MM-POL-40112","customer_name":"Rahul Verma","claim_type":"travel","amount":"18200.00","description":"Lost baggage, Delhi to Singapore","id":4,"status":"submitted"},
 {"policy_number":"MM-POL-31877","customer_name":"Fatima Shaikh","claim_type":"property","amount":"76000.00","description":"Water leak from upstairs flat","id":3,"status":"submitted"},
 {"policy_number":"MM-POL-20981","customer_name":"Arjun Mehta","claim_type":"health","amount":"128500.00","description":"Knee surgery, planned","id":2,"status":"submitted"},
 {"policy_number":"MM-POL-10234","customer_name":"Priya Nair","claim_type":"motor","amount":"45000.00","description":"Rear bumper damage, parking lot","id":1,"status":"submitted"}]
```

All 4 sample claims returned through the Service → pod path.

## 6. Failure tests

### Test 1 — delete one app pod: PASSED (real outputs)

```bash
kubectl delete pod claimdesk-6499d76cd7-6mnz7
```

```text
pod "claimdesk-6499d76cd7-6mnz7" deleted from default namespace
```

| | Pod 1 | Pod 2 | Postgres |
|---|---|---|---|
| Before delete | `6mnz7` 1/1 Running @ ip-192-168-1-192 | `rhjhw` 1/1 Running @ ip-192-168-55-116 | `fmdrt` 1/1 Running |
| Immediately after | `vk782` **0/1 ContainerCreating** (2s old, same node) | unchanged | unchanged |
| ~30 s after | `vk782` **1/1 Running** (33s old) | unchanged | unchanged |

Immediately after the delete, the ReplicaSet had already created the
replacement (`vk782`); after 30 s it was Running and the whole set was healthy:

```text
NAME                         READY   STATUS    RESTARTS   AGE   IP               NODE
claimdesk-6499d76cd7-rhjhw   1/1     Running   0          15m   192.168.60.189   ip-192-168-55-116...
claimdesk-6499d76cd7-vk782   1/1     Running   0          33s   192.168.20.34    ip-192-168-1-192...
postgres-5b8785d7fd-fmdrt    1/1     Running   0          16m   192.168.60.54    ip-192-168-55-116...
```

`curl -s localhost:8080/claims` right after the delete still returned all 4
claims (same JSON as section 5). Two details worth remembering:

- the replacement came up on the **same node** and even got the **same pod IP**
  (`192.168.20.34`) that the deleted pod had;
- my port-forward survived without restarting, because it was pinned to the
  **surviving** pod (`rhjhw`) — the Service kept routing to healthy pods.

### Test 2 — delete the postgres pod: **PENDING**

I chose not to delete the database pod today. Expected behaviour (from the
design of `postgres.yaml`, which mounts `emptyDir` at
`/var/lib/postgresql/data`): the pod's storage dies with it, so
`/claims` would return an empty list after the pod restarts, and the data comes
back only after re-seeding. I plan to run this test and replace this marker
with real outputs.

**Learning:** a Deployment replaces deleted pods by design — but only the
*process* is recoverable. Anything the pod stored in `emptyDir` (like the
Postgres data) is gone with the pod; that is why Postgres needs real persistent
storage later in the course.

## 7. Errors I hit today and what each one meant

| What I saw | What it meant | How it was fixed |
|---|---|---|
| `CrashLoopBackOff` (44 restarts), logs: `connection to server at "127.0.0.1", port 5432 failed: Connection refused` | App had no `DATABASE_URL` env, fell back to its localhost default, and Postgres did not exist at all | Deployed `config.yaml` + `postgres.yaml` first, then the new `app.yaml` which injects `DATABASE_URL` from the Secret |
| `image:` pointing at `asia-south1-docker.pkg.dev/nyshadav/...` (leftover half-edit) | Wrong registry — a GCP address with my Docker Hub username in the project slot | `sed` the whole line to `image: nyshadav/claimdesk:day1` |
| Exactly 1 `CHANGE_ME` left in `config.yaml` | Earlier attempt filled only one of the two password fields → app and Postgres would fail to authenticate | Overwrote **both** fields from one generated value |
| `Warning: ... missing the kubectl.kubernetes.io/last-applied-configuration annotation` | Deployment was originally created without `kubectl apply`; kubectl auto-patched the annotation | No action needed — rollout proceeded normally |
| `InvalidDiskCapacity: invalid capacity 0 on image filesystem` (node event) | Benign kubelet/imagefs reporting quirk on EKS; unrelated to my pods | Ignored (verified pods scheduled fine) |
| Teammate's `VcpuLimitExceeded` on node-group scale-up | Account On-Demand vCPU quota fully consumed; ASG retries forever → DEGRADED node group | Constraint honored: no On-Demand scale-up today; Spot node group is the workaround if capacity is ever needed |

## 8. What I learned

1. Diagnose in order: `kubectl get pods -o wide` → `describe` (Events) →
   `logs`. Each layer narrows the cause; guessing wastes time.
2. `CrashLoopBackOff` + `connection refused to 127.0.0.1` = the app never
   received its database address. Env vars from ConfigMaps/Secrets are not
   magic — if the manifest doesn't inject them, the app's built-in defaults
   apply, and a default of `localhost` is always wrong inside a pod.
3. Deployment order matters: database first, app second — the app connects to
   the DB at startup.
4. `kubectl apply` updates a Deployment in place (rolling replacement) and can
   create missing objects like the Service; a missing last-applied annotation
   is auto-patched (warning, not error).
5. Pod slots are a real resource: t3.micro nodes allow 4 pods, and system pods
   (aws-node, kube-proxy, coredns) take 2–3 of them. "Too many pods" Pending
   errors are a capacity problem, fixed by freeing slots or adding a
   Spot node group — never by raising the On-Demand quota in this account.
6. Deleting an app pod is a non-event: the ReplicaSet replaces it in ~30 s
   (same node, same pod IP in my case) and the Service keeps serving from the
   surviving replica.
7. What a deleted pod cannot bring back: data in `emptyDir`. Postgres here has
   no persistence yet — deleting its pod wipes the claims.
8. `seed.py` is not idempotent (each run POSTs the same 4 claims again) — use
   read-only `curl /claims` to verify instead of re-seeding.
9. On a shared AWS account: verify identity/context first, touch only your own
   `*-` resources, and treat every scale-up as a quota decision.

## 9. End-of-day cost cleanup (executed)

The claims data lives in `emptyDir`, so it did not survive the node group
being scaled to 0 — tomorrow I re-seed after capacity is back (via a **Spot**
node group, since On-Demand scale-up fails on this account's quota).

Confirmed my cluster has exactly one node group, then scaled it down:

```bash
aws eks list-nodegroups --cluster-name nyshada-cluster --region ap-south-1
```

```json
{
    "nodegroups": [
        "nyshada-nodegroup"
    ]
}
```

```bash
aws eks update-nodegroup-config --cluster-name nyshada-cluster \
  --nodegroup-name nyshada-nodegroup \
  --scaling-config minSize=0,desiredSize=0 --region ap-south-1
```

```json
{
    "update": {
        "id": "d6a20edb-be34-34ef-a69d-f802b78e5e3c",
        "status": "InProgress",
        "type": "ConfigUpdate",
        "params": [
            { "type": "MinSize", "value": "0" },
            { "type": "DesiredSize", "value": "0" }
        ],
        "createdAt": "2026-12-15T16:56:22.391000+00:00",
        "errors": []
    }
}
```

```bash
sleep 60
aws eks describe-nodegroup --cluster-name nyshada-cluster --nodegroup-name nyshada-nodegroup \
  --region ap-south-1 --query 'nodegroup.{status:status,desired:scalingConfig.desiredSize,min:scalingConfig.minSize}'
```

```json
{
    "status": "ACTIVE",
    "desired": 0,
    "min": 0
}
```

All 3 t3.micro nodes terminated — zero node compute overnight. Last command of
the day stops only my control-box instance (SSH dies with it, so nothing can
run after this):

```bash
aws ec2 stop-instances --instance-ids i-0550f2779f8014cf2 --region ap-south-1
```
