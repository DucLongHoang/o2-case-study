# O2 Case Study

Answers questions about O2 stores from the public store export, using RAG: hybrid search (BM25 + embeddings) finds the 5 best matching stores, and Claude writes the answer from them.

- **Part 1 (RAG):** code in `src/rag`, results in [notebooks/walkthrough.ipynb](notebooks/walkthrough.ipynb)
- **Part 2 (Kubernetes):** manifests and answers in [k8s](k8s)

## Run it

Needs Docker and an Anthropic API key. Copy `.env.example` to `.env` and add the key, then:

```bash
docker compose up --build
```

UI: http://localhost:8501, API docs: http://localhost:8000/docs

## Run it on Kubernetes

Needs `kind` and `kubectl`. Stop Docker Compose first, because both use port 8501.

```bash
docker compose build
kind create cluster --config k8s/kind-config.yaml
kind load docker-image o2-rag-api:v1 o2-rag-ui:v1 --name o2-rag
kubectl create secret generic anthropic --from-env-file=.env
kubectl apply -f k8s/api.yaml -f k8s/ui.yaml
kubectl get pods -o wide
```

The cluster has one control plane and two workers. The UI and the API each run two pods, one per worker, and the UI calls the API through its Service at `http://api`.
