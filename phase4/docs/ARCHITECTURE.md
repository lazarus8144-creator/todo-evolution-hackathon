# Architecture: Todo AI Chatbot - Kubernetes Deployment

## System Overview

```
                        +-----------------------+
                        |     Developer/User    |
                        |    http://todo.local  |
                        +-----------+-----------+
                                    |
                                    v
                    +-------------------------------+
                    |     Minikube Cluster           |
                    |  (Docker driver, 4 CPU, 8 GB)  |
                    |                               |
                    |  +-------------------------+  |
                    |  |  NGINX Ingress Controller|  |
                    |  |  (ingress-nginx ns)      |  |
                    |  +-----+----------+--------+  |
                    |        |          |           |
                    |   /api/*      /*              |
                    |        |          |           |
                    |        v          v           |
                    |  +----------+ +----------+   |
                    |  | Backend  | | Frontend |   |
                    |  | Service  | | Service  |   |
                    |  | :8000    | | :3000    |   |
                    |  +----+-----+ +----+-----+   |
                    |       |            |          |
                    |       v            v          |
                    |  +----------+ +----------+   |
                    |  | Backend  | | Frontend |   |
                    |  | Deploy   | | Deploy   |   |
                    |  | (2 pods) | | (2 pods) |   |
                    |  +----+-----+ +----+-----+   |
                    |       |            |          |
                    |       v            |          |
                    |  +----------+     |          |
                    |  | ConfigMap|<----+          |
                    |  | (config) |                |
                    |  +----------+                |
                    |       |                      |
                    |       v                      |
                    |  +----------+                |
                    |  | Secret   |                |
                    |  | (creds)  |                |
                    |  +----------+                |
                    |                               |
                    +-------------------------------+
                                    |
                                    v
                    +-------------------------------+
                    |  Neon PostgreSQL (External)    |
                    |  Managed serverless database   |
                    +-------------------------------+
```

## Components

### Backend (FastAPI)
- **Image**: `todo-chatbot-backend:v1.0.0` (153 MB, Python 3.11 Alpine)
- **Port**: 8000
- **Replicas**: 2 (scalable to 3+)
- **Health**: `/health` (liveness), `/ready` (readiness with DB check)
- **Routes**: `/api/v1/tasks`, `/api/v1/auth`, `/api/v1/chat`
- **Strategy**: RollingUpdate (maxSurge: 1, maxUnavailable: 0)

### Frontend (Next.js)
- **Image**: `todo-chatbot-frontend:v1.0.0` (208 MB, Node 20 Alpine)
- **Port**: 3000
- **Replicas**: 2 (scalable to 3+)
- **Health**: `/` (liveness and readiness)
- **Output**: Standalone build for minimal image size
- **Strategy**: RollingUpdate (maxSurge: 1, maxUnavailable: 0)

### Ingress (NGINX)
- **Host**: `todo.local`
- **Routing**: `/api/*` -> backend:8000, `/*` -> frontend:3000
- **Class**: nginx (Minikube addon)

### ConfigMap
- `LOG_LEVEL`, `NODE_ENV`, `API_CORS_ORIGINS`
- `NEXT_PUBLIC_API_BASE_URL`, `NEXT_PUBLIC_BETTER_AUTH_URL`

### Secret (`todo-chatbot-secrets`)
- `DATABASE_URL` (Neon PostgreSQL connection string)
- `JWT_SECRET` (JWT signing key)
- `GROQ_API_KEY` (AI chatbot LLM key)
- `BETTER_AUTH_SECRET` (Frontend auth secret)

## Resource Budgets

| Component | CPU Request | CPU Limit | Mem Request | Mem Limit |
|-----------|-------------|-----------|-------------|-----------|
| Backend   | 100m        | 500m      | 256Mi       | 512Mi     |
| Frontend  | 50m         | 200m      | 128Mi       | 256Mi     |
| **Total** | **300m**    | **1400m** | **768Mi**   | **1536Mi**|

## Namespace

All resources deployed to `todo-chatbot` namespace with consistent labels:
- `app.kubernetes.io/name: todo-chatbot`
- `app.kubernetes.io/component: backend|frontend`
- `app.kubernetes.io/managed-by: Helm`

## External Dependencies

- **Neon PostgreSQL**: Managed serverless database (not in cluster)
- **Groq API**: LLM provider for AI chatbot features
- **Minikube Addons**: ingress (NGINX), metrics-server
