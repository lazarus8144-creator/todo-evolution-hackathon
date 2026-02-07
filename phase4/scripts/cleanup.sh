#!/bin/bash
# T042: Cleanup Phase IV deployment
set -e

NAMESPACE="${1:-todo-chatbot}"

echo "=== Phase IV Cleanup ==="
echo "Namespace: $NAMESPACE"
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Confirm cleanup
read -p "Are you sure you want to delete the deployment? (y/N): " CONFIRM
if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "Cleanup cancelled"
    exit 0
fi

echo ""
echo "--- Uninstalling Helm Release ---"
if helm list -n $NAMESPACE | grep -q todo-chatbot; then
    helm uninstall todo-chatbot -n $NAMESPACE
    echo -e "${GREEN}[OK]${NC} Helm release uninstalled"
else
    echo -e "${YELLOW}[SKIP]${NC} No Helm release found"
fi

echo ""
echo "--- Deleting Secrets ---"
if kubectl get secret todo-chatbot-secrets -n $NAMESPACE &> /dev/null; then
    kubectl delete secret todo-chatbot-secrets -n $NAMESPACE
    echo -e "${GREEN}[OK]${NC} Secrets deleted"
else
    echo -e "${YELLOW}[SKIP]${NC} No secrets found"
fi

echo ""
echo "--- Deleting Namespace ---"
if kubectl get namespace $NAMESPACE &> /dev/null; then
    kubectl delete namespace $NAMESPACE
    echo -e "${GREEN}[OK]${NC} Namespace deleted"
else
    echo -e "${YELLOW}[SKIP]${NC} Namespace not found"
fi

echo ""
echo "--- Removing /etc/hosts Entry ---"
if grep -q "todo.local" /etc/hosts; then
    echo "Removing todo.local from /etc/hosts (requires sudo)"
    sudo sed -i '/todo.local/d' /etc/hosts
    echo -e "${GREEN}[OK]${NC} /etc/hosts entry removed"
else
    echo -e "${YELLOW}[SKIP]${NC} No /etc/hosts entry found"
fi

echo ""
echo "==================================="
echo -e "${GREEN}Cleanup completed!${NC}"
echo ""
echo "Optional: Stop Minikube with:"
echo "  minikube stop"
echo ""
echo "Optional: Delete Docker images with:"
echo "  docker rmi todo-chatbot-backend:v1.0.0"
echo "  docker rmi todo-chatbot-frontend:v1.0.0"
