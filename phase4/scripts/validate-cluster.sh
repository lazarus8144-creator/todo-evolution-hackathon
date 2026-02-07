#!/bin/bash
# T040: Validate Kubernetes cluster health and prerequisites
set -e

echo "=== Phase IV Cluster Validation ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

ERRORS=0

check_command() {
    if command -v "$1" &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} $1 is installed: $(command -v $1)"
        return 0
    else
        echo -e "${RED}[ERROR]${NC} $1 is not installed"
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

check_minikube() {
    echo ""
    echo "--- Minikube Status ---"
    if minikube status &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} Minikube is running"
        minikube status
        return 0
    else
        echo -e "${RED}[ERROR]${NC} Minikube is not running"
        echo "Start with: minikube start --driver=docker --cpus=4 --memory=8192"
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

check_kubectl() {
    echo ""
    echo "--- Kubectl Connection ---"
    if kubectl cluster-info &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} kubectl is connected to cluster"
        kubectl cluster-info | head -2
        return 0
    else
        echo -e "${RED}[ERROR]${NC} kubectl cannot connect to cluster"
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

check_ingress() {
    echo ""
    echo "--- Ingress Controller ---"
    if kubectl get pods -n ingress-nginx 2>/dev/null | grep -q "Running"; then
        echo -e "${GREEN}[OK]${NC} Ingress controller is running"
        kubectl get pods -n ingress-nginx | grep ingress
        return 0
    else
        echo -e "${YELLOW}[WARN]${NC} Ingress controller not found"
        echo "Enable with: minikube addons enable ingress"
        return 1
    fi
}

check_docker_images() {
    echo ""
    echo "--- Docker Images ---"
    if eval $(minikube docker-env) 2>/dev/null; then
        if docker images | grep -q "todo-chatbot-backend"; then
            echo -e "${GREEN}[OK]${NC} Backend image found"
        else
            echo -e "${YELLOW}[WARN]${NC} Backend image not found"
        fi
        if docker images | grep -q "todo-chatbot-frontend"; then
            echo -e "${GREEN}[OK]${NC} Frontend image found"
        else
            echo -e "${YELLOW}[WARN]${NC} Frontend image not found"
        fi
    fi
}

check_helm() {
    echo ""
    echo "--- Helm ---"
    if command -v helm &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} Helm is installed: $(helm version --short)"
        return 0
    else
        echo -e "${RED}[ERROR]${NC} Helm is not installed"
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

# Run checks
echo "Checking prerequisites..."
echo ""
echo "--- Required Tools ---"
check_command docker
check_command minikube
check_command kubectl
check_command helm

check_minikube
check_kubectl
check_ingress
check_docker_images
check_helm

echo ""
echo "==================================="
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}All checks passed!${NC}"
    exit 0
else
    echo -e "${RED}$ERRORS check(s) failed${NC}"
    exit 1
fi
