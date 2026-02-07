#!/bin/bash
# T042: Automated Helm deployment script

set -euo pipefail

NAMESPACE="todo-chatbot"
RELEASE_NAME="todo-chatbot"
CHART_PATH="$(dirname "$0")/../helm-charts/todo-chatbot"

echo "=== Todo AI Chatbot Helm Deployment ==="

# Check prerequisites
echo "[1/5] Checking prerequisites..."
command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl not found"; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "ERROR: helm not found"; exit 1; }
command -v minikube >/dev/null 2>&1 || { echo "ERROR: minikube not found"; exit 1; }

minikube status >/dev/null 2>&1 || { echo "ERROR: Minikube not running. Run: minikube start"; exit 1; }

# Create namespace if needed
echo "[2/5] Ensuring namespace exists..."
kubectl create namespace "$NAMESPACE" --dry-run=client -o yaml | kubectl apply -f -

# Create secrets if not exist
echo "[3/5] Checking secrets..."
if ! kubectl get secret todo-chatbot-secrets -n "$NAMESPACE" >/dev/null 2>&1; then
    echo "WARNING: Secret 'todo-chatbot-secrets' not found."
    echo "Create it with:"
    echo "  kubectl create secret generic todo-chatbot-secrets \\"
    echo "    --from-literal=DATABASE_URL='your-db-url' \\"
    echo "    --from-literal=JWT_SECRET='your-jwt-secret' \\"
    echo "    --from-literal=GROQ_API_KEY='your-groq-key' \\"
    echo "    --from-literal=BETTER_AUTH_SECRET='your-auth-secret' \\"
    echo "    -n $NAMESPACE"
    exit 1
fi

# Install or upgrade via Helm
echo "[4/5] Deploying via Helm..."
helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
    -n "$NAMESPACE" \
    --wait \
    --timeout 3m

# Print status
echo "[5/5] Deployment complete!"
echo ""
kubectl get all -n "$NAMESPACE"
echo ""
echo "Access URL: http://todo.local"
echo "NOTE: Ensure '$(minikube ip) todo.local' is in /etc/hosts"
