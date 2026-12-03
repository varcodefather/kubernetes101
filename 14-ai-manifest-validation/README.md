# Kubernetes YAML validation lab

This lab asks local Ollama for a Deployment and Service, then checks the result against a local Kubernetes API and a real HTTP request. The saved sample response is one tested run; your model version or environment may produce different YAML and errors. Review your own response before describing its result.

## Prerequisites

- Docker Engine, `kind`, `kubectl`, Python 3, and Neovim
- Ollama installed and running locally
- Enough local memory for a kind node and the small model

Pull the model before starting:

```sh
ollama pull qwen3:0.6b
```

## Create an isolated lab

Copy this starter directory to `~/tutorials/ai-manifest-validation`. Keep `prompt.txt`, both helper scripts, and `examples/` together. Then create a dedicated cluster and kubeconfig:

```sh
cd ~/tutorials/ai-manifest-validation
export DOCKER_CONTEXT=default
unset DOCKER_HOST
export KUBECONFIG="$PWD/.kubeconfig"
kind create cluster --name ai-check --image kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed --kubeconfig .kubeconfig --wait 120s
kubectl config current-context
kubectl create namespace ai-lab
```

Confirm the context names `kind-ai-check` before continuing. Keep the `KUBECONFIG` export in this terminal. It scopes `kubectl` commands to this lab.

## Generate and inspect YAML

Run `python3 ask-local.py`. It sends `prompt.txt` to the local Ollama API and saves `request.json`, `response.json`, and the raw text in `response.txt`. It refuses to overwrite earlier results. Read the saved response before extracting it.

Run `python3 extract-yaml.py` to create `draft.yaml`. The helper only separates fenced YAML documents and removes their Markdown fences. It does not fix Kubernetes fields or run generated commands. Keep `response.txt` as the source record.

The prompt requested two `nginx:alpine` replicas and a Service on port 8080 to target port 80. The actual response saved in `examples/model-response.txt` omitted both explicit namespaces and `spec.template.metadata.labels`. Its server dry-run failed because Deployment selector `app: ai-web` did not match missing Pod template labels. Responses can differ; do not present this sample result as a guaranteed model outcome.

## Validate, repair, and test

Inspect `draft.yaml`, then ask the API server to validate it without saving resources:

```sh
kubectl apply --dry-run=server --validate=strict -n ai-lab -f draft.yaml
kubectl get deployment,service -n ai-lab
```

For the included sample, the Service passes dry-run and the Deployment fails on its missing Pod template labels. Dry-run output saying `created (server dry run)` describes a preview; it did not persist the Service. Copy the draft before editing so you retain the model output:

```sh
cp draft.yaml app.yaml
nvim --clean app.yaml
```

Add `metadata.namespace: ai-lab` to both resources and add `spec.template.metadata.labels.app: ai-web` to the Deployment. Keep the Pod label aligned with the Deployment selector and Service selector. Compare your own file with `examples/model-draft.yaml` and the stated requirements in `prompt.txt`.

Validate, review the proposed changes, apply, and wait for both replicas:

```sh
kubectl apply --dry-run=server --validate=strict -f app.yaml
kubectl diff -f app.yaml
kubectl apply -f app.yaml
kubectl rollout status -n ai-lab deployment/ai-web --timeout=120s
kubectl get deploy,pods,svc -n ai-lab
```

`kubectl diff` exits with status 1 when it finds differences. That is expected before creating these resources; inspect the diff before applying.

Start a browser tunnel and open `http://127.0.0.1:18091`:

```sh
kubectl port-forward -n ai-lab svc/ai-web 18091:8080
```

Keep this process running while using the browser. Stop it with Ctrl+C before changing the Service.

## Deliberate human port test

This experiment is a manual edit, not part of the model response. In `app.yaml`, change only the Service `targetPort` from `80` to `8080`. Server dry-run accepts that valid port number, but NGINX listens on port 80. Review the diff, apply the test, and restart port-forward before checking the browser:

```sh
nvim --clean app.yaml
kubectl apply --dry-run=server --validate=strict -f app.yaml
kubectl diff -f app.yaml
kubectl apply -f app.yaml
kubectl port-forward -n ai-lab svc/ai-web 18091:8080
```

The browser request should fail. Stop the tunnel, restore `targetPort: 80`, then validate, review, and apply the repair. Start a fresh port-forward; the browser should show the NGINX welcome page again. Restarting matters because port-forward resolves the Service target when it starts.

With the repaired tunnel stopped, check Service DNS and routing from a running Pod:

```sh
kubectl exec -n ai-lab deploy/ai-web -- wget -S --spider -T 5 http://ai-web:8080
kubectl get deploy,pods,svc -n ai-lab
```

The first command should receive HTTP 200. It tests the Service from inside the cluster; browser access through port-forward tests a separate path.

## Clean up

Delete only this named kind cluster with its lab kubeconfig:

```sh
kind delete cluster --name ai-check --kubeconfig .kubeconfig
```

The tested repaired manifest is [`examples/app.yaml`](examples/app.yaml). The exact model request is in [`prompt.txt`](prompt.txt).

References: [Ollama generation API](https://docs.ollama.com/api/generate), [kubectl apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/), [kubectl diff](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/).
