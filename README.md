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

## Kubernetes

The app runs on two servers with [k3s](https://k3s.io), live at https://o2.duclonghoang.com (login required).

| Node | Role | Pods |
|---|---|---|
| `hetzner-01` | worker | UI |
| `hetzner-02` | control plane, also runs pods | UI, API |

The UI calls the API through its Service at `http://o2-rag-api`, so the UI on `hetzner-01` gets its answers from the API on `hetzner-02`. The servers talk over a private network, and Caddy handles HTTPS and the login.

The cluster was created with:

```bash
# hetzner-02
curl -sfL https://get.k3s.io | sh -s - server --node-ip IP_2 --advertise-address IP_2 \
  --flannel-iface enp7s0 --disable traefik --disable servicelb

# hetzner-01
curl -sfL https://get.k3s.io | K3S_URL=https://IP_2:6443 K3S_TOKEN=TOKEN \
  sh -s - agent --node-ip IP_1 --flannel-iface enp7s0
```

The app is defined in [api.yaml](k8s/api.yaml) and [ui.yaml](k8s/ui.yaml), and started with `kubectl apply -f api.yaml -f ui.yaml`.
