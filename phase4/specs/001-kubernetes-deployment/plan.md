# Phase IV: Kubernetes Deployment Plan

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         MINIKUBE CLUSTER                        │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    NGINX INGRESS                          │  │
│  │                   todo.local:80                           │  │
│  └─────────────────────────┬─────────────────────────────────┘  │
│                            │                                     │
│            ┌───────────────┴───────────────┐                    │
│            │                               │                    │
│            ▼                               ▼                    │
│  ┌─────────────────────┐       ┌─────────────────────┐         │
│  │   Frontend Service  │       │   Backend Service   │         │
│  │    ClusterIP:3000   │       │   ClusterIP:8000    │         │
│  └─────────┬───────────┘       └─────────┬───────────┘         │
│            │                              │                     │
│            ▼                              ▼                     │
│  ┌─────────────────────┐       ┌─────────────────────┐         │
│  │  Frontend Pods (2)  │       │  Backend Pods (2)   │         │
│  │  Next.js + React    │       │  FastAPI + SQLModel │         │
│  └─────────────────────┘       └─────────────────────┘         │
│                                          │                      │
│  ┌─────────────────────┐                 │                      │
│  │    ConfigMap        │                 │                      │
│  │  (Environment)      │                 │                      │
│  └─────────────────────┘                 │                      │
│  ┌─────────────────────┐                 │                      │
│  │    Secrets          │                 │                      │
│  │  (DB_URL, API_KEYS) │─────────────────┘                      │
│  └─────────────────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────┐
                    │     NEON DATABASE       │
                    │   (External PostgreSQL) │
                    └─────────────────────────┘
```

## Implementation Phases

### Phase 1: Docker Containerization
1. Create multi-stage Dockerfile for backend
2. Create multi-stage Dockerfile for frontend
3. Optimize image sizes with Alpine base
4. Add .dockerignore files
5. Test local builds

### Phase 2: Kubernetes Manifests
1. Create namespace definition
2. Define ConfigMaps for environment
3. Define deployment manifests
4. Define service manifests
5. Configure Ingress rules

### Phase 3: Helm Chart
1. Initialize Helm chart structure
2. Create Chart.yaml and values.yaml
3. Templatize manifests
4. Add helper functions
5. Validate with `helm lint`

### Phase 4: Deployment
1. Start Minikube cluster
2. Enable required addons
3. Build and load images
4. Create namespace and secrets
5. Deploy via Helm
6. Verify deployment

### Phase 5: Validation
1. Check pod status
2. Test health endpoints
3. Verify ingress routing
4. Test full application flow
5. Document results

## Key Decisions

### D-001: Alpine Base Images
**Decision:** Use Alpine Linux for minimal image size
**Rationale:** Reduces attack surface and improves deployment speed
**Trade-off:** May need additional packages for runtime dependencies

### D-002: Minikube Docker Environment
**Decision:** Build images directly in Minikube's Docker daemon
**Rationale:** Eliminates need to push to registry; faster iteration
**Trade-off:** Images not persisted if Minikube is deleted

### D-003: External Database
**Decision:** Keep Neon PostgreSQL as external service
**Rationale:** Simplifies cluster setup; production-like architecture
**Trade-off:** Requires network access from pods; dependency on external service

### D-004: Ingress Routing
**Decision:** Use path-based routing (/api/* -> backend, /* -> frontend)
**Rationale:** Single domain, clear separation of concerns
**Trade-off:** Requires ingress controller; adds slight latency

## Resource Allocations

| Component | Replicas | CPU Request | Memory Request | CPU Limit | Memory Limit |
|-----------|----------|-------------|----------------|-----------|--------------|
| Backend   | 2        | 100m        | 256Mi          | 500m      | 512Mi        |
| Frontend  | 2        | 50m         | 128Mi          | 200m      | 256Mi        |

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Image build failures | High | Multi-stage builds, explicit dependencies |
| Pod startup failures | High | Health probes, resource limits |
| Network connectivity | Medium | Test with curl pods, verify DNS |
| Ingress misconfiguration | Medium | Validate with `kubectl describe ingress` |
| Secret exposure | High | Never commit secrets, use env vars |
