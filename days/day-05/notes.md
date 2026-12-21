# ClaimDesk --- Day 5

## Managed PostgreSQL, Kubernetes HPA, and NetworkPolicy Integration

> \*\*Region:\*\* `ap-south-2` (Hyderabad)\\
> \*\*Platform:\*\* kubeadm Kubernetes `v1.37.4` on EC2\\
> \*\*Application:\*\* ClaimDesk\\
> \*\*Status recorded in this lab:\*\* Completed

On Day 5, the existing ClaimDesk application is connected to a private
Amazon Aurora PostgreSQL database. The application image is uploaded to
Amazon ECR and deployed to the Hyderabad Kubernetes cluster. Horizontal
Pod Autoscaling (HPA) is configured, and Kubernetes NetworkPolicies are
used to control network traffic.

The Ohio (`us-east-1`) environment was not changed. The existing
Hyderabad EC2 instances were used again. They were not stopped, replaced,
or resized.

> \*\*Security:\*\* Do not commit passwords, decoded Kubernetes Secrets, AWS
> credentials, `.env` files, or populated connection strings. Use
> placeholders in documentation and retrieve real values from AWS
> Secrets Manager at deployment time.

\---

## Contents

* [Architecture and delivery
summary](#architecture-and-delivery-summary)
* [Hyderabad infrastructure](#hyderabad-infrastructure)
* [Aurora PostgreSQL](#aurora-postgresql)
* [Secrets and database
configuration](#secrets-and-database-configuration)
* [Build and publish the image](#build-and-publish-the-image)
* [Deploy ClaimDesk to Kubernetes](#deploy-claimdesk-to-kubernetes)
* [Metrics Server and HPA](#metrics-server-and-hpa)
* [NetworkPolicies](#networkpolicies)
* [Application and persistence
verification](#application-and-persistence-verification)
* [Troubleshooting and operational
commands](#troubleshooting-and-operational-commands)
* [Evidence recorded](#evidence-recorded)

\---

## Architecture and delivery summary

\---

Area                                Configuration

\---

AWS region                          `ap-south-2` (Hyderabad)

Kubernetes                          kubeadm `v1.37.4`

Managed database                    `claimdesk-pg-cluster`

Database engine                     Aurora PostgreSQL `17.9`

Database capacity                   Serverless v2, `0.5–4 ACU`

Database access                     Private; no public access

Database port                       `5432`

ECR image                           `945752100047.dkr.ecr.ap-south-2.amazonaws.com/dev/claimdesk:hyderabad-v1`

Kubernetes namespace                `claimdesk`

Deployment                          `claimdesk`, 2 initial replicas

Service                             `claimdesk`, ClusterIP `80 -> 8000`

HPA                                 `claimdesk-hpa`, CPU target `70%`, minimum 2, maximum 4

Network security                    Default-deny plus explicit DNS, database, and approved application traffic

Runtime identity                    Non-root user `appuser` (UID `10001`)

Database Secret                     `claimdesk-db-secret`

## AWS Secrets Manager entry           `claimdesk/database`

### High-level architecture

``` text
                         AWS Region: ap-south-2
                    ┌───────────────────────────────┐
                    │         VPC 172.31.0.0/16     │
                    │                               │
                    │  EC2 kubeadm cluster          │
                    │  ┌─────────────┐              │
                    │  │ Master node │              │
                    │  └─────────────┘              │
                    │  ┌─────────────┐              │
                    │  │ Worker node │              │
                    │  └──────┬──────┘              │
                    │         │                     │
                    │  Kubernetes namespace         │
                    │  claimdesk                    │
                    │  ┌───────────────────────┐    │
                    │  │ Deployment: claimdesk │    │
                    │  │ 2–4 application Pods  │    │
                    │  │ Container port: 8000  │    │
                    │  └──────────┬────────────┘    │
                    │             │                 │
                    │       Service: claimdesk      │
                    │          port 80              │
                    │             │                 │
                    │       HPA: 70% CPU            │
                    │                               │
                    │  Private Aurora PostgreSQL    │
                    │  ┌────────────────────────┐   │
                    │  │ claimdesk-pg-cluster   │   │
                    │  │ Writer + reader        │   │
                    │  │ TCP 5432               │   │
                    │  └────────────────────────┘   │
                    └───────────────────────────────┘
```

\---

## Hyderabad infrastructure

### Existing EC2 instances

The existing instances were reused.

\---

Role           Instance ID             Private IP        Public IP          OS / instance type

\---

Master         `i-073ed8b4e8688f8c1`   `172.31.29.47`    `16.113.30.50`     Ubuntu 24.04.5
LTS,
`c7i-flex.large`

Worker         `i-0727abbec73f6b971`   `172.31.22.215`   `16.113.111.253`   Ubuntu 24.04.5
LTS,
`c7i-flex.large`
---

Each instance has 2 vCPU and approximately 3.7 GiB memory.

### Kubernetes and host checks

``` bash
kubeadm version -o short
kubelet --version
kubectl version --client
systemctl is-active containerd
```

Recorded platform version: `v1.37.4`.

Host preparation included:

* Swap disabled.
* IP forwarding enabled.
* Bridge netfilter sysctls enabled.
* `containerd` active.

### VPC and subnet details

Resource                         Identifier / value

\---

VPC                              `vpc-0a04b4bbaa8d13862`
VPC CIDR                         `172.31.0.0/16`
Subnet, `ap-south-2a`            `subnet-08d368f830886ee6e`
Subnet, `ap-south-2b`            `subnet-08a9033a0c23ee438`
Subnet, `ap-south-2c`            `subnet-09450ef056653285c`
Kubernetes node security group   `sg-02fee16c8cb8b6d11`

\---

## Aurora PostgreSQL

### Database configuration

Setting                Value

\---

Cluster identifier     `claimdesk-pg-cluster`
Engine                 `aurora-postgresql`
Engine version         `17.9`
Deployment mode        Serverless v2
Minimum capacity       `0.5 ACU`
Maximum capacity       `4 ACU`
Port                   `5432`
DB subnet group        `claimdesk-db-subnets`
DB security group      `claimdesk-rds-sg`
DB security group ID   `sg-0e1256149a6809142`
Backup retention       1 day
Public access          Disabled
Storage encryption     `sse-rds`

The writer is in `ap-south-2c`; the reader is in `ap-south-2a`.

### Database endpoints

**Writer endpoint**

``` text
claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com
```

**Reader endpoint**

``` text
claimdesk-pg-cluster.cluster-ro-cfucuaq82hl6.ap-south-2.rds.amazonaws.com
```

The application connects to the writer endpoint. The reader endpoint can
be used for a separate read workload. Creating a reader does not make the
application send its queries to that endpoint automatically.

### Database network access

The database security group allows incoming TCP traffic on port `5432`
only from the Kubernetes node security group:

``` text
Database SG: sg-0e1256149a6809142
Allowed source SG: sg-02fee16c8cb8b6d11
Protocol/port: TCP 5432
```

The database is private and does not have public access.

### Verification commands

``` bash
aws rds describe-db-subnet-groups \\
  --db-subnet-group-name claimdesk-db-subnets \\
  --region ap-south-2

aws rds describe-db-clusters \\
  --db-cluster-identifier claimdesk-pg-cluster \\
  --region ap-south-2 \\
  --query 'DBClusters\[0].\[Status,Engine,EngineVersion,Endpoint,ReaderEndpoint,Port,BackupRetentionPeriod]' \\
  --output table

aws rds describe-db-instances \\
  --region ap-south-2 \\
  --filters Name=db-cluster-id,Values=claimdesk-pg-cluster \\
  --query 'DBInstances\[\*].\[DBInstanceIdentifier,DBInstanceStatus,DBInstanceClass,AvailabilityZone,PubliclyAccessible,StorageEncryptionType]' \\
  --output table
```

\---

## Secrets and database configuration

Database login details are stored outside the project repository. The
production database connection URL is saved in AWS Secrets Manager under:

``` text
claimdesk/database
```

The Kubernetes Secret is:

``` text
Namespace: claimdesk
Secret:    claimdesk-db-secret
Key:       DATABASE\_URL
```

### Connection URL format

Use the following format as a reference only. Never replace the
placeholder with a real password in this README:

``` text
postgresql://claimdesk\_app:<PASSWORD>@claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com:5432/postgres?sslmode=require
```

### Synchronise the Secrets Manager value to Kubernetes

This command gets the secret without displaying its value and adds it
to Kubernetes:

``` bash
(
  set -euo pipefail

  DATABASE\_URL=$(
    aws secretsmanager get-secret-value \\
      --secret-id claimdesk/database \\
      --query SecretString \\
      --output text |
      jq -er '.DATABASE\_URL | select(type == "string" and length > 0)'
  )

  printf '%s' "$DATABASE\_URL" |
    kubectl -n claimdesk create secret generic claimdesk-db-secret \\
      --from-file=DATABASE\_URL=/dev/stdin \\
      --dry-run=client -o yaml |
    kubectl apply -f -
)

kubectl -n claimdesk rollout restart deployment/claimdesk
kubectl -n claimdesk rollout status deployment/claimdesk --timeout=180s
```

### Verify Secret metadata without revealing its value

``` bash
kubectl -n claimdesk get secret claimdesk-db-secret
kubectl -n claimdesk describe secret claimdesk-db-secret
```

Check the database hostname used by the running application without
showing the password:

``` bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \\
'import os; from urllib.parse import urlparse; print(urlparse(os.environ\["DATABASE\_URL"]).hostname)'
```

Expected hostname:

``` text
claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com
```

\---

## Build and publish the image

### ECR image details

\---

Setting                             Value

\---

AWS account                         `945752100047`

Region                              `ap-south-2`

Repository                          `dev/claimdesk`

Tag                                 `hyderabad-v1`

Full image                          `945752100047.dkr.ecr.ap-south-2.amazonaws.com/dev/claimdesk:hyderabad-v1`

Image digest                        `sha256:2d4d09236ad46754155994fba07ca1738a59072637e29ef19eb05d97a752dfb7`

Image size                          `64,556,750` bytes

## Image user                          Non-root `appuser`

### Build, authenticate, tag, and push

Run these commands from the project folder that contains `claims-app/`:

``` bash
docker build -t claimdesk:hyderabad-v1 ./claims-app

aws ecr get-login-password \\
  --profile nyshada \\
  --region ap-south-2 |
  docker login \\
    --username AWS \\
    --password-stdin \\
    945752100047.dkr.ecr.ap-south-2.amazonaws.com

docker tag claimdesk:hyderabad-v1 \\
  945752100047.dkr.ecr.ap-south-2.amazonaws.com/dev/claimdesk:hyderabad-v1

docker push \\
  945752100047.dkr.ecr.ap-south-2.amazonaws.com/dev/claimdesk:hyderabad-v1
```

### Verify the ECR repository and image

``` bash
aws ecr describe-repositories \\
  --profile nyshada \\
  --region ap-south-2 \\
  --repository-names dev/claimdesk

aws ecr describe-images \\
  --profile nyshada \\
  --region ap-south-2 \\
  --repository-name dev/claimdesk \\
  --image-ids imageTag=hyderabad-v1
```

The repository was set up with image scanning enabled whenever an image
is pushed, along with AES256 encryption.

\---

## Deploy ClaimDesk to Kubernetes

### Manifest layout

The Kubernetes manifests are maintained under:

``` text
claims-app/
└── k8s/
    ├── namespace.yaml
    ├── configmap.yaml
    ├── secret-template.yaml
    ├── deployment.yaml
    ├── service.yaml
    ├── hpa.yaml
    └── network-policy.yaml
```

\---

File                                Responsibility

\---

`namespace.yaml`                    Creates namespace `claimdesk`

`configmap.yaml`                    Sets `APP\_ENV=hyderabad` and
`ENABLE\_CRASH\_ENDPOINT=false`

`secret-template.yaml`              Placeholder-only Secret template;
do not put real credentials here

`deployment.yaml`                   ClaimDesk Deployment, 2 initial
replicas, probes and resource
configuration

`service.yaml`                      ClusterIP Service, port `80` to
container port `8000`

`hpa.yaml`                          CPU-based autoscaling

`network-policy.yaml`               Default-deny and explicitly allowed
traffic
---

### Apply manifests in order

``` bash
kubectl apply -f claims-app/k8s/namespace.yaml
kubectl apply -f claims-app/k8s/configmap.yaml

# Create claimdesk-db-secret using the Secrets Manager procedure above.

kubectl apply -f claims-app/k8s/deployment.yaml
kubectl apply -f claims-app/k8s/service.yaml

kubectl rollout status deployment/claimdesk \\
  -n claimdesk \\
  --timeout=180s

kubectl get all -n claimdesk -o wide
```

### Application runtime

The application starts from `app.main`. During startup, the FastAPI
lifespan runs `init\_db()`. This means the database must be reachable
before the application can become ready.

Expected startup log pattern:

``` text
INFO: Started server process \[1]
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

The application runs as the non-root user `appuser` (UID `10001`). The
Deployment also sets up health checks, resource requests and limits,
removes extra capabilities, uses `RuntimeDefault` seccomp, and prefers to
place application Pods on different nodes.

\---

## Metrics Server and HPA

### Install Metrics Server

The lab uses Metrics Server release `v0.9.2`:

``` bash
kubectl apply -f \\
  https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
```

Verify that it is running and returning metrics:

``` bash
kubectl get deployment metrics-server -n kube-system
kubectl top nodes
kubectl top pods -n claimdesk
```

Wait until the resource metrics API is showing data before applying or
troubleshooting the HPA.

### HPA configuration

Parameter                  Value

\---

HPA name                   `claimdesk-hpa`
Namespace                  `claimdesk`
Target Deployment          `claimdesk`
API version                `autoscaling/v2`
Metric                     CPU average utilisation
CPU target                 `70%`
Minimum replicas           `2`
Maximum replicas           `4`
Scale-down stabilisation   `300` seconds

Apply and inspect:

``` bash
kubectl apply -f claims-app/k8s/hpa.yaml

kubectl get hpa -n claimdesk
kubectl describe hpa claimdesk-hpa -n claimdesk
```

### Observe scaling

In separate terminals:

``` bash
kubectl get hpa -n claimdesk -w
```

``` bash
kubectl get pods -n claimdesk -w
```

``` bash
kubectl top pods -n claimdesk
```

Expected result: when average CPU usage goes above the 70% target, the
number of replicas can grow from 2 to a maximum of 4. When the load
reduces, the HPA can bring the number back to 2. The 300-second
scale-down stabilisation period applies.

### Check Service distribution

``` bash
SERVICE\_IP=$(kubectl get svc claimdesk -n claimdesk \\
  -o jsonpath='{.spec.clusterIP}')

for i in $(seq 1 10); do
  curl -s "http://${SERVICE\_IP}/info"
  echo
done
```

The `/info` endpoint shows the hostname of the Pod handling the request.
This helps check whether requests are reaching different replicas.

\---

## NetworkPolicies

The policy set is maintained in:

``` text
claims-app/k8s/network-policy.yaml
```

### Policy intent

\---

Policy                              Purpose

\---

`claimdesk-default-deny`            Default-denies ingress and egress
for selected Pods in namespace
`claimdesk`

`claimdesk-allow-ingress`           Allows TCP `8000` from approved
`access=claimdesk-client` Pods and
the two node IPs for kubelet probes

`claimdesk-allow-egress`            Allows DNS to CoreDNS and
PostgreSQL TCP `5432` to the VPC
CIDR

`claimdesk-client-allow-egress`     Allows approved client Pods to
reach ClaimDesk on TCP `8000` and
CoreDNS
---

Normal Kubernetes NetworkPolicy rules cannot choose a destination using
a DNS name. The RDS writer endpoint resolves to private addresses inside
the VPC. For this reason, the egress rule allows PostgreSQL traffic on
TCP port `5432` within `172.31.0.0/16`. The RDS security group is still
the main network control protecting the database.

### Apply and inspect policies

``` bash
kubectl apply -f claims-app/k8s/network-policy.yaml

kubectl get networkpolicy -A
kubectl get networkpolicy -n claimdesk
kubectl describe networkpolicy -n claimdesk

kubectl get pods -n claimdesk -o wide --show-labels
kubectl get svc -n claimdesk
kubectl get pods -n kube-system
```

### Verify application access

``` bash
CLAIM\_IP=$(kubectl get pods -n claimdesk -l app=claimdesk \\
  -o jsonpath='{.items\[0].status.podIP}')

curl --max-time 10 "http://${CLAIM\_IP}:8000/health"
curl --max-time 10 "http://${CLAIM\_IP}:8000/claims"
```

### Verify DNS and database connectivity

``` bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \\
'import socket; print(socket.gethostbyname("kubernetes.default"))'
```

``` bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \\
'import socket; socket.create\_connection(("claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com",5432),timeout=5); print("Connection successful")'
```

Expected database connectivity output:

``` text
Connection successful
```

### Verify that an unapproved Pod is isolated

``` bash
RDS\_HOST=claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com

kubectl -n claimdesk run unauthorized-pod \\
  --image=postgres:16 \\
  --restart=Never \\
  --command -- sleep 3600

kubectl -n claimdesk wait \\
  --for=condition=Ready pod/unauthorized-pod \\
  --timeout=120s

kubectl -n claimdesk exec unauthorized-pod -- \\
  pg\_isready -h "$RDS\_HOST" -p 5432 -t 5

kubectl -n claimdesk delete pod unauthorized-pod --ignore-not-found
```

Expected result: because the Pod has no approved label, it should not be
able to connect to the database when the default-deny policy is active.

### Verify restricted internet egress

``` bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \\
'import socket; socket.create\_connection(("1.1.1.1",443),timeout=5)'
```

Expected result: the connection should fail or time out because the
egress policy blocks this traffic.

### Expected network behaviour

Source                Destination            Port Expected

\---

Approved client Pod   ClaimDesk              8000 Allowed
Node probe            ClaimDesk              8000 Allowed
ClaimDesk             CoreDNS                  53 Allowed
ClaimDesk             Managed PostgreSQL     5432 Allowed
Unauthorised Pod      Managed PostgreSQL     5432 Denied
ClaimDesk             Internet                443 Denied
Other isolated Pods   Other Pods              Any Denied

> NetworkPolicy enforcement depends on the cluster's CNI plugin. Confirm
> that the installed CNI implements Kubernetes NetworkPolicy before
> treating policy objects alone as proof of traffic isolation.

\---

## Application and persistence verification

### Port-forward the Service

Run this command in one terminal and leave it running:

``` bash
kubectl -n claimdesk port-forward service/claimdesk 8080:80
```

Use another terminal for the API tests.

### Health and readiness

``` bash
curl http://localhost:8080/health
curl -i --max-time 10 http://localhost:8080/ready
curl http://localhost:8080/info
```

Expected `/health` response:

``` json
{
  "status": "ok"
}
```

`/ready` checks database reachability. `/info` identifies the
environment and the Pod hostname.

### Create sample claims

First claim:

``` bash
curl -i -X POST http://localhost:8080/claims \\
  -H 'Content-Type: application/json' \\
  -d '{
    "policy\_number": "MM-POL-10234",
    "customer\_name": "Priya Nair",
    "claim\_type": "motor",
    "amount": "45000.00",
    "description": "Car damaged in a road accident"
  }'
```

Second claim:

``` bash
curl -i -X POST http://localhost:8080/claims \\
  -H 'Content-Type: application/json' \\
  -d '{
    "policy\_number": "MM-POL-10235",
    "customer\_name": "Sandeep Vig",
    "claim\_type": "motor",
    "amount": "145000.00",
    "description": "Vehicle damaged in an accident"
  }'
```

Retrieve claims:

``` bash
curl http://localhost:8080/claims | jq
```

Expected result: both records should appear with `status: submitted`,
with the newest record shown first.

### Verify records directly in PostgreSQL

Install the PostgreSQL client if it is not already installed:

``` bash
sudo apt-get install -y postgresql-client
```

Read the password from Secrets Manager into the process environment
without printing it:

``` bash
RDS\_HOST=claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com

PGPASSWORD=$(
  aws secretsmanager get-secret-value \\
    --secret-id claimdesk/database \\
    --query SecretString \\
    --output text |
    jq -er '.password'
)
export PGPASSWORD

psql "host=${RDS\_HOST} port=5432 dbname=postgres user=claimdesk\_app sslmode=require" \\
  -c '\\dt' \\
  -c 'SELECT COUNT(\*) FROM claims;'

unset PGPASSWORD
```

### Verify persistence after Pod replacement

``` bash
kubectl -n claimdesk get pods
kubectl -n claimdesk delete pods -l app=claimdesk
kubectl -n claimdesk get pods -w
```

After replacement Pods become Ready, query the application again:

``` bash
curl http://localhost:8080/claims | jq
```

Expected result: the claims saved earlier should still be available.
This is because the data is stored in the managed database, not in the
application Pod's file system.

\---

## Troubleshooting and operational commands

### General cluster status

``` bash
kubectl get nodes -o wide
kubectl get all -n claimdesk -o wide
kubectl get pods -n claimdesk -o wide
kubectl get events -n claimdesk --sort-by=.lastTimestamp
```

### Deployment and rollout

``` bash
kubectl describe deployment claimdesk -n claimdesk
kubectl rollout status deployment/claimdesk -n claimdesk
kubectl rollout history deployment/claimdesk -n claimdesk
kubectl get replicasets -n claimdesk
```

### Logs

``` bash
kubectl logs deployment/claimdesk -n claimdesk
kubectl logs deployment/claimdesk -n claimdesk --previous
```

### HPA and metrics

``` bash
kubectl top nodes
kubectl top pods -n claimdesk
kubectl get hpa -n claimdesk
kubectl describe hpa claimdesk-hpa -n claimdesk
```

If the HPA shows `<unknown>`, first check Metrics Server, whether the
Pods are ready, and whether every application container has CPU requests.
Do this before changing the HPA settings.

### Database connectivity

``` bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \\
'import socket; socket.create\_connection(("claimdesk-pg-cluster.cluster-cfucuaq82hl6.ap-south-2.rds.amazonaws.com",5432),timeout=5); print("Connection successful")'
```

Also verify the RDS security group allows TCP `5432` from the Kubernetes
node security group.

\---

## Evidence recorded

### Local verification --- 2026-12-18

Check                             Recorded result

\---

Python compile check              Passed
Docker image build                Passed
Container runtime user            Non-root `appuser`
Pytest against local PostgreSQL   **4 passed**

Commands recorded:

``` bash
python -m compileall claims-app/app claims-app/scripts claims-app/tests
docker build -t claimdesk:hyderabad-v1 ./claims-app
pytest -q
```

### AWS and infrastructure verification --- 2026-12-18

* Both EC2 nodes were running in `ap-south-2`.
* Kubernetes packages were aligned to `v1.37.4`.
* DB subnet group `claimdesk-db-subnets` and security group
`claimdesk-rds-sg` were present.
* `claimdesk-pg-cluster` was available, private, encrypted, with
writer and reader instances across two Availability Zones.
* ECR repository `dev/claimdesk` and image tag `hyderabad-v1` were
present with the digest recorded above.

This README includes commands for checking the HPA, NetworkPolicies, and
API. Run these commands on the target cluster when collecting new proof
that the features are working.

\---

## Production considerations

1. **Database credentials:** Keep credentials in AWS Secrets Manager
and synchronise them securely. Never commit populated Secrets or
`.env` files.
2. **Database backups:** The recorded cluster has a one-day backup
retention period. Review retention and recovery requirements before
production use.
3. **Database high availability:** Aurora spans Availability Zones;
applications should reconnect through the writer endpoint after
failover.
4. **Read scaling:** The reader endpoint only helps when the
application explicitly routes suitable read queries to it.
5. **Cross-region disaster recovery:** A cross-region replica and
promotion procedure must be provisioned and tested separately.
Promotion is a deliberate recovery action, not active-active
multi-region writing.
6. **NetworkPolicy:** Validate enforcement with the actual CNI and test
both allowed and denied flows.
7. **Observability:** Monitor application health, database connections,
HPA decisions, Pod restarts, and NetworkPolicy-related connectivity
failures.

\---

## Day 5 completion checklist

* \[x] Hyderabad region `ap-south-2` used.
* \[x] Existing master and worker EC2 instances reused.
* \[x] Private Aurora PostgreSQL cluster provisioned.
* \[x] Database access restricted through the RDS security group.
* \[x] Database connection stored in AWS Secrets Manager.
* \[x] ClaimDesk image built and pushed to ECR.
* \[x] ClaimDesk Kubernetes manifests prepared and applied.
* \[x] Metrics Server and HPA configuration documented.
* \[x] Default-deny and explicit NetworkPolicy rules prepared and
applied.
* \[x] Local compile, Docker build, and four tests passed.
* \[ ] Capture fresh cluster output for HPA scale-up and scale-down.
* \[ ] Capture fresh allowed/denied NetworkPolicy test evidence.

\---

**Project:** ClaimDesk  
**Work log:** Day 5  
**Region:** `ap-south-2` --- Hyderabad  
**Kubernetes:** kubeadm `v1.37.4`

