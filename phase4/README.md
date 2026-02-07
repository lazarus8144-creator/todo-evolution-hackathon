# Phase IV: Kubernetes Deployment - Todo AI Chatbot

Cloud-native deployment of the Phase III Todo AI Chatbot on a local Kubernetes cluster using Minikube and Helm 3.

## Prerequisites

- Docker >= 24.0
- Minikube >= 1.32
- kubectl >= 1.28
- Helm >= 3.12

## Quick Start (< 10 Commands)

```bash
# 1. Start Minikube
minikube start --driver=docker --cpus=4 --memory=8192 \
  --addons=ingress,metrics-server

# 2. Use Minikube's Docker daemon
eval $(minikube docker-env)

# 3. Build backend image
docker build -t todo-chatbot-backend:v1.0.0 ./backend/

# 4. Build frontend image
docker build -t todo-chatbot-frontend:v1.0.0 ./frontend/

# 5. Create namespace
kubectl create namespace todo-chatbot

# 6. Create secrets (replace with your values)
kubectl create secret generic todo-chatbot-secrets \
  --from-literal=DATABASE_URL='<your-neon-db-url>' \
  --from-literal=JWT_SECRET='<your-jwt-secret>' \
  --from-literal=GROQ_API_KEY='<your-groq-key>' \
  --from-literal=BETTER_AUTH_SECRET='<your-auth-secret>' \
  -n todo-chatbot

# 7. Deploy via Helm
helm install todo-chatbot ./helm-charts/todo-chatbot -n todo-chatbot --wait

# 8. Add DNS entry
echo "$(minikube ip) todo.local" | sudo tee -a /etc/hosts

# 9. Verify
curl -H "Host: todo.local" http://$(minikube ip)/
```

## Validation

```bash
# Check all pods are running
kubectl get pods -n todo-chatbot

# Test backend health
kubectl run test --image=curlimages/curl --rm -it --restart=Never \
  -n todo-chatbot -- curl -s http://todo-chatbot-backend:8000/health

# Test frontend
curl -s -o /dev/null -w "%{http_code}" -H "Host: todo.local" http://$(minikube ip)/

# Check resource usage
kubectl top pods -n todo-chatbot
```

## Scaling

```bash
kubectl scale deployment todo-chatbot-backend --replicas=3 -n todo-chatbot
kubectl scale deployment todo-chatbot-frontend --replicas=3 -n todo-chatbot
```

## AI-Assisted Operations

```bash
# Install kubectl-ai
kubectl krew install ai

# Example operations (requires LLM API key)
export OPENAI_API_KEY="<your-groq-key>"
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"
kubectl-ai --llm-provider openai --model llama-3.3-70b-versatile \
  --enable-tool-use-shim "show deployment status in todo-chatbot"
```

See [docs/aiops-examples.md](docs/aiops-examples.md) for detailed examples.

## Teardown

```bash
helm uninstall todo-chatbot -n todo-chatbot
kubectl delete secret todo-chatbot-secrets -n todo-chatbot
kubectl delete namespace todo-chatbot
minikube stop
```

## Documentation

- [Architecture Diagram](docs/ARCHITECTURE.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- [AIOps Examples](docs/aiops-examples.md)
- [Helm Chart](helm-charts/todo-chatbot/README.md)

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Backend | FastAPI + SQLModel | Python 3.11 |
| Frontend | Next.js + React | Node 20 |
| Database | Neon PostgreSQL | External |
| Container | Docker (Alpine) | Multi-stage |
| Orchestration | Minikube + kubectl | K8s 1.35 |
| Packaging | Helm 3 | v0.1.0 |
| Ingress | NGINX | Minikube addon |
| AI Ops | kubectl-ai + Groq | LLaMA 3.3 70B |
