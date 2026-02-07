# AI-Assisted Kubernetes Operations Guide

This guide demonstrates how to use AI tools for managing the Phase IV Todo Chatbot deployment.

## Tools Overview

| Tool | Purpose | Provider |
|------|---------|----------|
| kubectl-ai | Natural language K8s commands | CLI Plugin |
| kagent | AI-powered K8s agent | Kagent Project |
| Gordon | AI container troubleshooting | Docker/Mirantis |

## Prerequisites

```bash
# Install krew (kubectl plugin manager)
(
  set -x; cd "$(mktemp -d)" &&
  OS="$(uname | tr '[:upper:]' '[:lower:]')" &&
  ARCH="$(uname -m | sed -e 's/x86_64/amd64/' -e 's/arm.*$/arm64/')" &&
  KREW="krew-${OS}_${ARCH}" &&
  curl -fsSLO "https://github.com/kubernetes-sigs/krew/releases/latest/download/${KREW}.tar.gz" &&
  tar zxvf "${KREW}.tar.gz" &&
  ./"${KREW}" install krew
)

# Add krew to PATH
export PATH="${KREW_ROOT:-$HOME/.krew}/bin:$PATH"

# Install kubectl-ai
kubectl krew install ai
```

## kubectl-ai Setup

### Configure with Groq (Free LLaMA 3.3 70B)

```bash
# Set environment variables
export OPENAI_API_KEY="gsk_your_groq_api_key"
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"

# Verify installation
kubectl ai --help
```

### Configuration File

Create `~/.config/kubectl-ai/config.yaml`:

```yaml
llm:
  provider: openai
  model: llama-3.3-70b-versatile
  base_url: https://api.groq.com/openai/v1
settings:
  enable_tool_use_shim: true
  safe_mode: true
```

## Common Operations

### Deployment Status

```bash
# Check deployment status
kubectl-ai --llm-provider openai --model llama-3.3-70b-versatile \
  --enable-tool-use-shim \
  "show me the deployment status in todo-chatbot namespace"

# Get pod details
kubectl-ai "list all pods in todo-chatbot namespace with their status"

# Check resource usage
kubectl-ai "show CPU and memory usage for pods in todo-chatbot"
```

### Troubleshooting

```bash
# Debug failing pods
kubectl-ai "why are pods failing in todo-chatbot namespace?"

# Check logs
kubectl-ai "show recent errors from backend pods in todo-chatbot"

# Network issues
kubectl-ai "verify service connectivity between frontend and backend in todo-chatbot"
```

### Scaling

```bash
# Scale deployments
kubectl-ai "scale backend deployment to 3 replicas in todo-chatbot"

# Check HPA status
kubectl-ai "show horizontal pod autoscaler status in todo-chatbot"
```

### Configuration

```bash
# View ConfigMaps
kubectl-ai "show all configmaps in todo-chatbot namespace"

# Check secrets (names only)
kubectl-ai "list secrets in todo-chatbot namespace"

# View ingress configuration
kubectl-ai "describe the ingress in todo-chatbot namespace"
```

## Example Session

```bash
# Start an interactive session
kubectl-ai --interactive

# Example prompts:
> show all resources in todo-chatbot namespace
> are all pods healthy?
> what's the current replica count for backend?
> show me the ingress rules
> check if the backend service has endpoints
```

## Gordon (Container AI)

Gordon provides AI-assisted container debugging.

### Installation

```bash
# Install via Docker CLI plugin
mkdir -p ~/.docker/cli-plugins
curl -sSL https://github.com/docker/gordon/releases/latest/download/gordon-linux-amd64 \
  -o ~/.docker/cli-plugins/docker-gordon
chmod +x ~/.docker/cli-plugins/docker-gordon
```

### Usage

```bash
# Debug a running container
docker gordon debug todo-chatbot-backend

# Analyze container logs
docker gordon logs todo-chatbot-backend "why is it crashing?"

# Get optimization suggestions
docker gordon optimize todo-chatbot-backend
```

## Safety Guidelines

1. **Review before executing**: Always review AI-suggested commands
2. **Use safe mode**: Enable `--safe-mode` to prevent destructive operations
3. **Test in dev first**: Verify commands work in development before production
4. **Keep secrets secure**: Never share API keys in prompts

## Troubleshooting kubectl-ai

### Common Issues

**Error: API key not found**
```bash
# Verify environment variable
echo $OPENAI_API_KEY

# Set explicitly
export OPENAI_API_KEY="your-key"
```

**Error: Model not available**
```bash
# Use correct Groq model name
kubectl-ai --model llama-3.3-70b-versatile "your prompt"
```

**Error: Connection refused**
```bash
# Check base URL
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"
```

## Best Practices

1. **Be specific**: "show backend pods in todo-chatbot" is better than "show pods"
2. **Include namespace**: Always specify the namespace to avoid confusion
3. **Use natural language**: kubectl-ai understands conversational prompts
4. **Ask for explanations**: "explain why pod X is pending" gives more context

## Resources

- [kubectl-ai GitHub](https://github.com/sozercan/kubectl-ai)
- [Groq API Documentation](https://console.groq.com/docs)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Gordon GitHub](https://github.com/docker/gordon)
