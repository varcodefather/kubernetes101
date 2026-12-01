# Kubernetes node maintenance

Local kind lab: cordon a worker, observe a blocked eviction, allow one voluntary disruption, inspect reduced capacity, then restore scheduling and the original availability target.

Requires working Docker, kind and kubectl. Use your working Docker context. Browser runs on the same machine as kind. No AWS resources.

## Start

```sh
export KUBECONFIG="$PWD/.kubeconfig"
docker build -t maintenance-web:local .
kind create cluster --name maintenance --config kind-config.yaml --image kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed --kubeconfig .kubeconfig --wait 180s
kubectl wait --for=condition=Ready nodes --all --timeout=120s
kind load docker-image maintenance-web:local --name maintenance
kubectl label node maintenance-worker maintenance-lab=worker
kubectl label node maintenance-worker2 maintenance-lab=worker
kubectl apply -f lab/maintenance-app.yaml
kubectl rollout status -n maintenance101 deployment/maintenance-web --timeout=180s
kubectl get pods -n maintenance101 -l app=maintenance-web -o wide
kubectl get pdb maintenance-web -n maintenance101
```

Open <http://127.0.0.1:18090>. The page shows serving Pod and worker. The mapped port reaches NodePort 30300 through the control-plane container. This uses the Service data path; `kubectl port-forward service/...` instead selects one Pod and ends when that Pod terminates.

`app.py` is an identity-only development server. It uses `ThreadingHTTPServer` so a browser's idle pre-opened socket does not block readiness requests. It is a lab app, not a production web server.

## Expected blocked eviction

```sh
kubectl cordon maintenance-worker
kubectl get nodes maintenance-worker
kubectl drain maintenance-worker --ignore-daemonsets --timeout=30s
kubectl get pods -n maintenance101 -l app=maintenance-web -o wide
kubectl get pdb maintenance-web -n maintenance101
```

Drain should exit with a budget rejection. With two healthy replicas and `minAvailable: 2`, `disruptionsAllowed` is zero. Original Pod remains; worker is cordoned. A failed drain does not leave an empty worker ready to shut down.

## Accept one available replica for this demo

If two replicas must stay Ready throughout maintenance, add enough worker capacity and a third Ready replica first, keeping `minAvailable: 2`. This lab deliberately accepts one available replica temporarily. Lowering a budget changes allowed disruption; it creates no spare capacity.

```sh
kubectl apply -f lab/pdb-one-available.yaml
kubectl wait -n maintenance101 pdb/maintenance-web --for=jsonpath='{.status.disruptionsAllowed}'=1 --timeout=30s
kubectl get pdb maintenance-web -n maintenance101
python3 sample-traffic.py --seconds 70 --interval .35 --label during-drain --summary-json during-drain-summary.json > during-drain-traffic.jsonl &
kubectl drain maintenance-worker --ignore-daemonsets --timeout=60s
kubectl get pods -n maintenance101 -l app=maintenance-web -o wide
kubectl get events -n maintenance101 --field-selector reason=FailedScheduling --sort-by=.lastTimestamp
wait
cat during-drain-summary.json
```

Refresh the browser. Surviving Ready replica should answer. Replacement stays Pending: required hostname anti-affinity keeps it off the occupied worker, while the drained worker remains unschedulable.

Inspect request count, status counts and errors. Retain failures; a bounded sample or one successful browser refresh does not guarantee uninterrupted traffic. A PodDisruptionBudget governs voluntary eviction, not every network request or involuntary node failure.

`--ignore-daemonsets` lets drain proceed without removing DaemonSet Pods. `--force` handles unmanaged or missing-controller Pods; it does not bypass PDB protection. `--disable-eviction` bypasses the eviction checks, including PDB protection; this lab does not use it.

## Recover and restore budget

```sh
kubectl uncordon maintenance-worker
kubectl rollout status -n maintenance101 deployment/maintenance-web --timeout=180s
kubectl get nodes
kubectl get pods -n maintenance101 -l app=maintenance-web -o wide
kubectl apply -f lab/maintenance-app.yaml
kubectl wait -n maintenance101 pdb/maintenance-web --for=jsonpath='{.status.desiredHealthy}'=2 --timeout=30s
kubectl get pdb maintenance-web -n maintenance101
```

Both replicas should be Ready on separate workers. Original `minAvailable: 2` is restored, with two healthy replicas and zero disruptions allowed. Refresh the page again.

## Cleanup

```sh
kind delete cluster --name maintenance --kubeconfig .kubeconfig
docker image rm maintenance-web:local
```

Only named disposable cluster and its local image are removed. Source files and traffic logs remain.

References: [safe drain](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/), [drain flags](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_drain/), [PDB configuration](https://kubernetes.io/docs/tasks/run-application/configure-pdb/), [port-forward behavior](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/), [threaded development server](https://docs.python.org/3/library/http.server.html#http.server.ThreadingHTTPServer).
