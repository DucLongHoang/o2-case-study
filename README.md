# O2 Case Study

Answers questions about O2 stores from the public store export, using RAG: hybrid search (BM25 + embeddings) finds the 5 best matching stores, and Claude writes the answer from them.

- **Assignment:** [assignment.pdf](assignment.pdf)
- **Presentation:** [PDF](presentation/o2-case-study.pdf), [PowerPoint](presentation/o2-case-study.pptx)
- **Part 1 (RAG):** code in [src/rag](src/rag), see [Test results](#test-results)
- **Part 2 (Kubernetes):** manifests and answers in [k8s](k8s)

## Run it

Needs Docker and an Anthropic API key. Copy `.env.example` to `.env` and add the key, then:

```bash
docker compose up --build
```

UI: http://localhost:8501, API docs: http://localhost:8000/docs

## Test results

Measured with [src/rag/eval.py](src/rag/eval.py).

| Test | Result |
|---|---|
| Right store in the top 5 | 281 of 281 questions |
| Expected fact in the answer | 279 of 279 questions |
| No invented phone number or hours when there is no right answer | 9 of 9 questions |

Most questions come from two templates, and some were also used to improve the app. The results show that the pipeline works, not that it is always right.

Known weakness: city districts. OC Eden is in Vršovice, but the export only says "U Slavie 1527, Praha", so a question about Vršovice does not find it.

## Run it on Kubernetes

The manifests run one API pod and two UI pods, one on each node. The UI calls the API through its Service at `http://o2-rag-api`.

To try it locally with `kind` and `kubectl`:

```bash
docker compose build
kind create cluster --config k8s/kind-config.yaml
kind load docker-image o2-rag-api:v1 o2-rag-ui:v1 --name o2-rag
kubectl create secret generic anthropic --from-env-file=.env
kubectl apply -f k8s/api.yaml -f k8s/ui.yaml
kubectl get pods -o wide
kubectl port-forward service/o2-rag-ui 8501:80
```

Open http://localhost:8501. Delete the cluster with `kind delete cluster --name o2-rag`.
