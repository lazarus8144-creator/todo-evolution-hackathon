# Cluster Information
# Implements: T001, T002

## Cluster Details

| Property | Value |
|----------|-------|
| **Cluster Type** | Minikube (local development) |
| **Cluster Name** | minikube |
| **Kubernetes Version** | v1.35.0 |
| **Node Count** | 1 (control-plane) |
| **Node Resources** | 2 CPUs, 4GB RAM |
| **Container Runtime** | Docker 29.2.0 |
| **Internal IP** | 192.168.49.2 |
| **API Server** | https://192.168.49.2:8443 |

## Pre-installed Addons

| Addon | Status |
|-------|--------|
| default-storageclass | Enabled |
| ingress (nginx) | Enabled |
| metrics-server | Enabled |
| storage-provisioner | Enabled |

## Existing Deployments

The cluster has existing Phase 4 deployments in `todo-chatbot` namespace:
- todo-chatbot-backend (2 replicas)
- todo-chatbot-frontend (2 replicas)

## Access Commands

```bash
# Start cluster
minikube start --cpus=2 --memory=4096 --driver=docker

# Stop cluster
minikube stop

# Get cluster IP
minikube ip

# Access dashboard
minikube dashboard

# Tunnel for LoadBalancer services
minikube tunnel
```

## Network Configuration

For local development:
- Services accessible via `minikube service <service-name>`
- Ingress accessible via minikube IP + /etc/hosts
- Use `minikube tunnel` for LoadBalancer type services

## Phase 5 Infrastructure Status

| Component | Status | Notes |
|-----------|--------|-------|
| Cluster (T001) | Complete | Minikube running |
| kubectl (T002) | Complete | Context configured |
| Helm (T003) | Complete | v3.20.0 installed |
| cert-manager (T004) | Pending | To be installed |
| Ingress-nginx (T005) | Complete | Pre-installed addon |
| external-dns (T006) | Skipped | Not needed for local |
| Dapr (T007) | Pending | To be installed |
| Prometheus/Grafana (T008) | Pending | To be installed |
| Kafka/Strimzi (T009) | Pending | To be installed |

---
*Generated: 2026-02-09*
