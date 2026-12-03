# Kubernetes 101 — varCodeFather

Kubernetes on a laptop first, then production. Each tutorial has its own folder with manifests, a walkthrough and scoped cleanup.

| Tutorial | Files | Video |
| --- | --- | --- |
| 01 — First cluster with kind: deploy, reach, replace and troubleshoot | [Walkthrough](01-first-cluster/README.md) | [Watch tutorial](https://www.youtube.com/watch?v=6t4tAyD1UxQ) |
| 02 — Fix image pull errors and crashing containers | [Walkthrough](02-fix-broken-deployments/README.md) | [Watch tutorial](https://youtu.be/guICSNjHkY0) |
| 03 — Build a local image, deploy an update and roll back | [Walkthrough](03-local-image-to-kind/README.md) | [Scheduled 11 Nov](https://youtu.be/59mZOjgQr6M) |
| 04 — ConfigMaps and Secrets: change settings without rebuilding | [Walkthrough](04-config-and-secrets/README.md) | [Scheduled 12 Nov](https://youtu.be/Wph1HPzRVws) |
| 05 — Health probes: protect startup, route traffic and recover | [Walkthrough](05-health-probes/README.md) | [Scheduled 13 Nov](https://youtu.be/CLhoLyJf84A) |
| 06 — Service selectors, target ports and DNS: follow the request | [Walkthrough](06-service-dns-networking/README.md) | Video in production |
| 07 — Persistent storage: replace Pods, fix claims and restore data | [Walkthrough](07-persistent-storage/README.md) | Video in production |
| 08 — Install, inspect, upgrade and roll back with Helm | [Walkthrough and files](08-helm-first-release/) | Video in production |
| 09 — Requests, limits, Pending and OOMKilled | [Walkthrough and files](09-resource-requests-limits/) | Video in production |
| 10 — One-off and scheduled Jobs | [Walkthrough and files](10-jobs-and-cronjobs/) | Video in production |
| 11 — Read one named ConfigMap with RBAC | [Walkthrough and files](11-rbac-service-accounts/) | Video in production |
| 12 — CKA 2026 practice exam | [Walkthrough and files](12-cka-practice-exam/) | Video in production |
| 13 — Node maintenance: cordon, drain and disruption budgets | [Walkthrough and files](13-node-maintenance/) | Video in production |
| 14 — Validate AI-generated Kubernetes YAML against real behaviour | [Walkthrough and files](14-ai-manifest-validation/) | Video in production |

```bash
git clone https://github.com/varcodefather/kubernetes101.git
cd kubernetes101/01-first-cluster
```

Read the walkthrough before creating a cluster. It uses a dedicated kubeconfig, one named kind cluster and a namespace for demo resources. Do not commit generated kubeconfig files; they contain cluster credentials.

First-cluster lab tested with kind 0.33.0, Kubernetes node 1.37.0 and kubectl 1.37.1 in a local Linux VM. Checks covered two ready Pods, real HTTP response, Pod replacement, broken-selector diagnosis, repair and cleanup. Docker must be running. No AWS account required.

[YouTube — @varCodeFather](https://www.youtube.com/@varCodeFather)
