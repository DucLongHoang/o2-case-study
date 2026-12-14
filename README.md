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

The cluster is two servers in one private network, running [k3s](https://k3s.io):

| Node | Role | Pods |
|---|---|---|
| `hetzner-01` | worker | UI |
| `hetzner-02` | control plane, also runs pods | UI, API |

The UI calls the API through its Service at `http://o2-rag-api`, so the UI on `hetzner-01` gets its answers from the API on `hetzner-02`.

### 1. Create the cluster

`IP_1` and `IP_2` are the private IPs of the two servers, and `enp7s0` is the private network interface.

Allow traffic between the servers, pods and services. Run this on both, with the IP of the other server:

```bash
sudo ufw allow in on enp7s0 from OTHER_IP
sudo ufw allow from 10.42.0.0/16
sudo ufw allow from 10.43.0.0/16
```

On `hetzner-02`, install the control plane and show the join token:

```bash
curl -sfL https://get.k3s.io | sh -s - server \
  --node-ip IP_2 --advertise-address IP_2 --flannel-iface enp7s0 \
  --disable traefik --disable servicelb
sudo cat /var/lib/rancher/k3s/server/node-token
```

On `hetzner-01`, join the cluster:

```bash
curl -sfL https://get.k3s.io | K3S_URL=https://IP_2:6443 K3S_TOKEN=TOKEN \
  sh -s - agent --node-ip IP_1 --flannel-iface enp7s0
```

### 2. Copy the images and manifests

There is no image registry, so the images are copied to the servers:

```bash
docker compose build
docker save o2-rag-api:v1 o2-rag-ui:v1 | gzip | ssh hetzner-02 "cat > o2-rag.tar.gz"
docker save o2-rag-ui:v1 | gzip | ssh hetzner-01 "cat > o2-rag.tar.gz"
scp k8s/api.yaml k8s/ui.yaml hetzner-02:
```

On both servers:

```bash
gunzip -c o2-rag.tar.gz | sudo k3s ctr images import -
```

### 3. Start the app

On `hetzner-02`:

```bash
sudo k3s kubectl create secret generic anthropic --from-literal=ANTHROPIC_API_KEY=YOUR_KEY
sudo k3s kubectl apply -f api.yaml -f ui.yaml
sudo k3s kubectl get pods -o wide
```

The app is live at https://o2.duclonghoang.com. Caddy on `hetzner-02` handles HTTPS and the login, and forwards requests to the `o2-rag-ui` Service.
