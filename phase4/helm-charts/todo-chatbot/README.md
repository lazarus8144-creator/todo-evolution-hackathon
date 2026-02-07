# Todo AI Chatbot Helm Chart

Helm chart for deploying the Phase IV Todo AI Chatbot to Kubernetes.

## Installation

```bash
# Create namespace and secrets first
kubectl create namespace todo-chatbot
kubectl create secret generic todo-chatbot-secrets \
  --from-literal=DATABASE_URL='<url>' \
  --from-literal=JWT_SECRET='<secret>' \
  --from-literal=GROQ_API_KEY='<key>' \
  --from-literal=BETTER_AUTH_SECRET='<secret>' \
  -n todo-chatbot

# Install chart
helm install todo-chatbot ./helm-charts/todo-chatbot -n todo-chatbot --wait
```

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend.replicaCount` | Backend pod replicas | `2` |
| `backend.image.repository` | Backend image name | `todo-chatbot-backend` |
| `backend.image.tag` | Backend image tag | `v1.0.0` |
| `backend.image.pullPolicy` | Image pull policy | `Never` |
| `backend.service.port` | Backend service port | `8000` |
| `backend.resources.requests.cpu` | Backend CPU request | `100m` |
| `backend.resources.requests.memory` | Backend memory request | `256Mi` |
| `backend.resources.limits.cpu` | Backend CPU limit | `500m` |
| `backend.resources.limits.memory` | Backend memory limit | `512Mi` |
| `frontend.replicaCount` | Frontend pod replicas | `2` |
| `frontend.image.repository` | Frontend image name | `todo-chatbot-frontend` |
| `frontend.image.tag` | Frontend image tag | `v1.0.0` |
| `frontend.image.pullPolicy` | Image pull policy | `Never` |
| `frontend.service.port` | Frontend service port | `3000` |
| `frontend.resources.requests.cpu` | Frontend CPU request | `50m` |
| `frontend.resources.requests.memory` | Frontend memory request | `128Mi` |
| `frontend.resources.limits.cpu` | Frontend CPU limit | `200m` |
| `frontend.resources.limits.memory` | Frontend memory limit | `256Mi` |
| `ingress.enabled` | Enable ingress | `true` |
| `ingress.host` | Ingress hostname | `todo.local` |
| `ingress.annotations` | Ingress annotations | `{}` |
| `config.logLevel` | Application log level | `info` |
| `config.corsOrigins` | CORS allowed origins | `http://todo.local` |
| `config.nodeEnv` | Node environment | `production` |
| `config.apiUrl` | Backend API URL | `http://todo.local/api/v1` |
| `config.betterAuthUrl` | Auth URL | `http://todo.local/api/auth` |
| `secrets.externalSecret` | Secret name reference | `todo-chatbot-secrets` |

## Upgrading

```bash
helm upgrade todo-chatbot ./helm-charts/todo-chatbot -n todo-chatbot \
  --set backend.replicaCount=3
```

## Uninstalling

```bash
helm uninstall todo-chatbot -n todo-chatbot
```
