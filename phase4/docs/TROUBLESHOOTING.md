# Troubleshooting Guide

## Common Issues

| Symptom | Cause | Resolution |
|---------|-------|------------|
| `ImagePullBackOff` | Image not loaded into Minikube | Run `eval $(minikube docker-env) && docker build` or verify `imagePullPolicy: Never` |
| `CrashLoopBackOff` on backend | Missing env vars or DB connection failure | Check `kubectl logs <pod> -n todo-chatbot`; verify secret exists with `kubectl get secret -n todo-chatbot` |
| Ingress returns 404 | Ingress controller not ready or wrong host | Verify NGINX controller: `kubectl get pods -n ingress-nginx`; check Host header matches `todo.local` |
| Connection refused on port 80 | Minikube IP not configured in /etc/hosts | Add `$(minikube ip) todo.local` to `/etc/hosts` or use `curl -H "Host: todo.local" http://$(minikube ip)/` |
| Readiness probe failing | Database unreachable from pod | Check `kubectl logs <pod>` for DB errors; verify `DATABASE_URL` in secret is correct |
| OOMKilled | Pod exceeding memory limit | Increase `resources.limits.memory` in values.yaml; check for memory leaks |
| DNS resolution failure | CoreDNS not running | Verify: `kubectl get pods -n kube-system -l k8s-app=kube-dns` |
| Pods stuck in Pending | Insufficient cluster resources | Check `kubectl describe pod <pod>` for events; increase Minikube resources |

## Diagnostic Commands

### Check Pod Status
```bash
kubectl get pods -n todo-chatbot -o wide
kubectl describe pod <pod-name> -n todo-chatbot
```

### Check Logs
```bash
kubectl logs <pod-name> -n todo-chatbot
kubectl logs <pod-name> -n todo-chatbot --previous  # crashed container
```

### Check Service Connectivity
```bash
# From inside the cluster
kubectl run test --image=curlimages/curl --rm -it --restart=Never \
  -n todo-chatbot -- curl -s http://todo-chatbot-backend:8000/health

# From host via ingress
curl -H "Host: todo.local" http://$(minikube ip)/api/v1/tasks
```

### Check Resource Usage
```bash
kubectl top pods -n todo-chatbot
kubectl top nodes
```

### Check Events
```bash
kubectl get events -n todo-chatbot --sort-by='.lastTimestamp'
```

### Helm Debugging
```bash
helm list -n todo-chatbot
helm history todo-chatbot -n todo-chatbot
helm get values todo-chatbot -n todo-chatbot
helm install --dry-run --debug todo-chatbot ./helm-charts/todo-chatbot -n todo-chatbot
```

## Rollback

If a Helm upgrade fails:
```bash
helm rollback todo-chatbot <revision> -n todo-chatbot
```

## Complete Teardown

```bash
helm uninstall todo-chatbot -n todo-chatbot
kubectl delete secret todo-chatbot-secrets -n todo-chatbot
kubectl delete namespace todo-chatbot
```
