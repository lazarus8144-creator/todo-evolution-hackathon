#!/bin/bash
# T041: Validate Phase IV deployment status
set -e

NAMESPACE="${1:-todo-chatbot}"

echo "=== Phase IV Deployment Validation ==="
echo "Namespace: $NAMESPACE"
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

ERRORS=0

check_namespace() {
    echo "--- Namespace ---"
    if kubectl get namespace $NAMESPACE &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} Namespace $NAMESPACE exists"
        return 0
    else
        echo -e "${RED}[ERROR]${NC} Namespace $NAMESPACE not found"
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

check_deployments() {
    echo ""
    echo "--- Deployments ---"
    kubectl get deployments -n $NAMESPACE -o wide

    BACKEND_READY=$(kubectl get deployment todo-chatbot-backend -n $NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
    FRONTEND_READY=$(kubectl get deployment todo-chatbot-frontend -n $NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")

    if [ "$BACKEND_READY" -ge 1 ]; then
        echo -e "${GREEN}[OK]${NC} Backend deployment ready: $BACKEND_READY replicas"
    else
        echo -e "${RED}[ERROR]${NC} Backend deployment not ready"
        ERRORS=$((ERRORS + 1))
    fi

    if [ "$FRONTEND_READY" -ge 1 ]; then
        echo -e "${GREEN}[OK]${NC} Frontend deployment ready: $FRONTEND_READY replicas"
    else
        echo -e "${RED}[ERROR]${NC} Frontend deployment not ready"
        ERRORS=$((ERRORS + 1))
    fi
}

check_pods() {
    echo ""
    echo "--- Pods ---"
    kubectl get pods -n $NAMESPACE -o wide

    NOT_RUNNING=$(kubectl get pods -n $NAMESPACE --field-selector=status.phase!=Running -o name 2>/dev/null | wc -l)
    if [ "$NOT_RUNNING" -eq 0 ]; then
        echo -e "${GREEN}[OK]${NC} All pods are running"
    else
        echo -e "${YELLOW}[WARN]${NC} $NOT_RUNNING pod(s) not in Running state"
    fi
}

check_services() {
    echo ""
    echo "--- Services ---"
    kubectl get services -n $NAMESPACE

    BACKEND_SVC=$(kubectl get svc todo-chatbot-backend -n $NAMESPACE -o jsonpath='{.spec.clusterIP}' 2>/dev/null || echo "")
    FRONTEND_SVC=$(kubectl get svc todo-chatbot-frontend -n $NAMESPACE -o jsonpath='{.spec.clusterIP}' 2>/dev/null || echo "")

    if [ -n "$BACKEND_SVC" ]; then
        echo -e "${GREEN}[OK]${NC} Backend service: $BACKEND_SVC:8000"
    else
        echo -e "${RED}[ERROR]${NC} Backend service not found"
        ERRORS=$((ERRORS + 1))
    fi

    if [ -n "$FRONTEND_SVC" ]; then
        echo -e "${GREEN}[OK]${NC} Frontend service: $FRONTEND_SVC:3000"
    else
        echo -e "${RED}[ERROR]${NC} Frontend service not found"
        ERRORS=$((ERRORS + 1))
    fi
}

check_ingress() {
    echo ""
    echo "--- Ingress ---"
    kubectl get ingress -n $NAMESPACE

    INGRESS_HOST=$(kubectl get ingress todo-chatbot-ingress -n $NAMESPACE -o jsonpath='{.spec.rules[0].host}' 2>/dev/null || echo "")
    if [ -n "$INGRESS_HOST" ]; then
        echo -e "${GREEN}[OK]${NC} Ingress configured for: $INGRESS_HOST"
    else
        echo -e "${YELLOW}[WARN]${NC} Ingress not configured"
    fi
}

check_secrets() {
    echo ""
    echo "--- Secrets ---"
    if kubectl get secret todo-chatbot-secrets -n $NAMESPACE &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} Secrets configured"
    else
        echo -e "${YELLOW}[WARN]${NC} Secrets not found (may need to create)"
    fi
}

check_health() {
    echo ""
    echo "--- Health Checks ---"

    # Port forward temporarily for health check
    BACKEND_POD=$(kubectl get pods -n $NAMESPACE -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].metadata.name}' 2>/dev/null || echo "")
    if [ -n "$BACKEND_POD" ]; then
        kubectl port-forward -n $NAMESPACE $BACKEND_POD 8888:8000 &>/dev/null &
        PF_PID=$!
        sleep 2

        HEALTH=$(curl -s http://localhost:8888/health 2>/dev/null || echo "")
        if echo "$HEALTH" | grep -q "healthy"; then
            echo -e "${GREEN}[OK]${NC} Backend health check passed"
        else
            echo -e "${YELLOW}[WARN]${NC} Backend health check failed or unavailable"
        fi

        kill $PF_PID 2>/dev/null || true
    fi
}

# Run all checks
check_namespace
check_deployments
check_pods
check_services
check_ingress
check_secrets
check_health

echo ""
echo "==================================="
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}Deployment validation passed!${NC}"
    echo ""
    echo "Access your application:"
    echo "  URL: http://todo.local"
    echo "  Backend: http://todo.local/api"
    exit 0
else
    echo -e "${RED}$ERRORS validation check(s) failed${NC}"
    exit 1
fi
