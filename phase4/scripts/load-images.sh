#!/bin/bash
# T043: Build and load Docker images to Minikube
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Phase IV Image Builder ==="
echo "Project directory: $PROJECT_DIR"
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

BACKEND_IMAGE="todo-chatbot-backend:v1.0.0"
FRONTEND_IMAGE="todo-chatbot-frontend:v1.0.0"

check_minikube() {
    echo "--- Checking Minikube ---"
    if minikube status &> /dev/null; then
        echo -e "${GREEN}[OK]${NC} Minikube is running"
        return 0
    else
        echo -e "${RED}[ERROR]${NC} Minikube is not running"
        echo "Start with: minikube start --driver=docker --cpus=4 --memory=8192"
        exit 1
    fi
}

setup_docker_env() {
    echo ""
    echo "--- Setting up Minikube Docker Environment ---"
    eval $(minikube docker-env)
    echo -e "${GREEN}[OK]${NC} Docker environment configured for Minikube"
}

build_backend() {
    echo ""
    echo "--- Building Backend Image ---"
    cd "$PROJECT_DIR/backend"

    echo "Building $BACKEND_IMAGE..."
    docker build -t $BACKEND_IMAGE .

    SIZE=$(docker images $BACKEND_IMAGE --format "{{.Size}}")
    echo -e "${GREEN}[OK]${NC} Backend image built: $SIZE"

    cd "$PROJECT_DIR"
}

build_frontend() {
    echo ""
    echo "--- Building Frontend Image ---"
    cd "$PROJECT_DIR/frontend"

    echo "Building $FRONTEND_IMAGE..."
    docker build -t $FRONTEND_IMAGE .

    SIZE=$(docker images $FRONTEND_IMAGE --format "{{.Size}}")
    echo -e "${GREEN}[OK]${NC} Frontend image built: $SIZE"

    cd "$PROJECT_DIR"
}

verify_images() {
    echo ""
    echo "--- Verifying Images in Minikube ---"
    minikube image ls | grep todo-chatbot || true

    echo ""
    docker images | grep todo-chatbot
}

# Parse arguments
BUILD_BACKEND=false
BUILD_FRONTEND=false
VERIFY_ONLY=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --backend)
            BUILD_BACKEND=true
            shift
            ;;
        --frontend)
            BUILD_FRONTEND=true
            shift
            ;;
        --verify)
            VERIFY_ONLY=true
            shift
            ;;
        --all)
            BUILD_BACKEND=true
            BUILD_FRONTEND=true
            shift
            ;;
        *)
            echo "Usage: $0 [--backend] [--frontend] [--all] [--verify]"
            echo ""
            echo "Options:"
            echo "  --backend   Build backend image only"
            echo "  --frontend  Build frontend image only"
            echo "  --all       Build both images (default if no option)"
            echo "  --verify    Only verify existing images"
            exit 0
            ;;
    esac
done

# Default to building both if no option specified
if ! $BUILD_BACKEND && ! $BUILD_FRONTEND && ! $VERIFY_ONLY; then
    BUILD_BACKEND=true
    BUILD_FRONTEND=true
fi

# Run steps
check_minikube
setup_docker_env

if $VERIFY_ONLY; then
    verify_images
    exit 0
fi

if $BUILD_BACKEND; then
    build_backend
fi

if $BUILD_FRONTEND; then
    build_frontend
fi

verify_images

echo ""
echo "==================================="
echo -e "${GREEN}Image build completed!${NC}"
echo ""
echo "Images available:"
echo "  - $BACKEND_IMAGE"
echo "  - $FRONTEND_IMAGE"
