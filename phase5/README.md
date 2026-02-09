# Phase 5: Cloud-Native Todo Application

Advanced cloud deployment of the Todo application with AI chatbot, real-time updates, and production-grade infrastructure.

## Architecture

```
                                    ┌─────────────────┐
                                    │   Ingress       │
                                    │   (NGINX)       │
                                    └────────┬────────┘
                                             │
                    ┌────────────────────────┼────────────────────────┐
                    │                        │                        │
                    ▼                        ▼                        │
            ┌───────────────┐        ┌───────────────┐               │
            │   Frontend    │        │   Backend     │               │
            │   (Next.js)   │◄──────►│   (FastAPI)   │               │
            └───────────────┘        └───────┬───────┘               │
                                             │                        │
                    ┌────────────────────────┼────────────────────────┤
                    │                        │                        │
                    ▼                        ▼                        ▼
            ┌───────────────┐        ┌───────────────┐        ┌───────────────┐
            │   PostgreSQL  │        │     Redis     │        │    Kafka      │
            │   (Database)  │        │    (Cache)    │        │   (Events)    │
            └───────────────┘        └───────────────┘        └───────────────┘
```

## Directory Structure

```
phase5/
├── backend/                 # FastAPI backend service
│   ├── src/
│   │   ├── api/v1/         # REST API endpoints
│   │   ├── models/         # Database models & schemas
│   │   ├── services/       # Business logic
│   │   ├── events/         # Dapr pub/sub events
│   │   └── config/         # Configuration
│   ├── alembic/            # Database migrations
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/               # Next.js frontend
│   ├── app/               # Next.js App Router
│   ├── components/        # React components
│   ├── lib/               # Utilities & API client
│   ├── types/             # TypeScript types
│   ├── Dockerfile
│   └── package.json
├── helm-charts/           # Kubernetes Helm charts
│   └── todo-app/
├── infrastructure/        # Infrastructure configs
│   ├── cert-manager/      # SSL/TLS certificates
│   ├── kafka/             # Kafka cluster
│   └── prometheus/        # Monitoring
├── docker-compose.yml     # Local development
└── README.md
```

## Quick Start

### Local Development

1. **Copy environment files:**
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

2. **Set your Anthropic API key** in `backend/.env`

3. **Start services:**
   ```bash
   docker-compose up -d
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### With Monitoring (optional)
```bash
docker-compose --profile monitoring up -d
```
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)

### With Event Streaming (optional)
```bash
docker-compose --profile events up -d
```

## Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (DigitalOcean DOKS recommended)
- kubectl configured
- Helm 3.x installed

### Deploy with Helm

1. **Create namespace:**
   ```bash
   kubectl create namespace todo-cloud
   ```

2. **Create secrets:**
   ```bash
   kubectl create secret generic todo-secrets \
     --from-literal=jwt-secret-key='your-jwt-secret' \
     --from-literal=anthropic-api-key='your-anthropic-key' \
     -n todo-cloud
   ```

3. **Install the chart:**
   ```bash
   helm install todo-cloud ./helm-charts/todo-app \
     --namespace todo-cloud \
     -f ./helm-charts/todo-app/values.yaml
   ```

4. **Verify deployment:**
   ```bash
   kubectl get pods -n todo-cloud
   kubectl get ingress -n todo-cloud
   ```

## Features

- **Advanced Task Management**: Priorities, due dates, tags, categories, reminders
- **AI Chatbot**: Natural language task management with Claude AI
- **Real-time Updates**: WebSocket-based live updates
- **Search & Filter**: Full-text search, multi-criteria filtering
- **Recurring Tasks**: Daily, weekly, monthly, yearly, custom schedules
- **Authentication**: JWT-based auth with refresh tokens
- **Monitoring**: Prometheus metrics, Grafana dashboards
- **Auto-scaling**: Kubernetes HPA for dynamic scaling
- **SSL/TLS**: Let's Encrypt certificates via cert-manager

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/register` | POST | Register new user |
| `/api/v1/auth/login` | POST | Login and get tokens |
| `/api/v1/tasks` | GET/POST | List/Create tasks |
| `/api/v1/tasks/{id}` | GET/PATCH/DELETE | Task operations |
| `/api/v1/tasks/{id}/complete` | POST | Mark as complete |
| `/api/v1/categories` | GET/POST | Manage categories |
| `/api/v1/tags` | GET/POST | Manage tags |
| `/api/v1/chat` | POST | AI chat endpoint |
| `/health` | GET | Liveness probe |
| `/ready` | GET | Readiness probe |
| `/metrics` | GET | Prometheus metrics |

## Environment Variables

### Backend
| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | - |
| `REDIS_URL` | Redis connection URL | - |
| `JWT_SECRET_KEY` | JWT signing key | - |
| `ANTHROPIC_API_KEY` | Claude AI API key | - |
| `ENVIRONMENT` | development/staging/production | development |
| `LOG_LEVEL` | Logging level | INFO |

### Frontend
| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | http://localhost:8000 |

## Technology Stack

- **Backend**: Python 3.11+, FastAPI, SQLModel, Alembic
- **Frontend**: TypeScript, Next.js 16, React 19, Tailwind CSS
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Events**: Apache Kafka (with Dapr)
- **Container**: Docker, Kubernetes
- **Monitoring**: Prometheus, Grafana
- **SSL/TLS**: cert-manager, Let's Encrypt
