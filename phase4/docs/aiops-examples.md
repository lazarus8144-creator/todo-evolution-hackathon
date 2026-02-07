# AI-Assisted Operations Examples

**Tool**: kubectl-ai v0.0.12 with Groq LLM (llama-3.3-70b-versatile)
**Date**: 2026-02-05
**Cluster**: Minikube (local), Namespace: `todo-chatbot`

## Operation 1: Check Deployment Status

**Natural Language Input**:
```
show me the status of all deployments in todo-chatbot namespace
```

**AI-Generated Command**:
```bash
kubectl get deployments -n todo-chatbot -o jsonpath='{.items[*].status}'
```

**AI Output**:
```
The status of all deployments in the todo-chatbot namespace is:

- Deployment todo-chatbot-backend:
    - Available Replicas: 2
    - Conditions: Progressing: True, Available: True
    - Ready Replicas: 2
    - Updated Replicas: 2

- Deployment todo-chatbot-frontend:
    - Available Replicas: 2
    - Conditions: Progressing: True, Available: True
    - Ready Replicas: 2
    - Updated Replicas: 2

Both deployments are available and have minimum replicas available.
```

**Outcome**: AI correctly identified and executed the appropriate kubectl command, parsed the JSON output, and provided a human-readable summary of all deployment statuses.

---

## Operation 2: Describe Ingress Configuration

**Natural Language Input**:
```
describe the ingress in todo-chatbot namespace
```

**AI-Generated Command**:
```bash
kubectl describe ingress -n todo-chatbot
```

**AI Output**:
```
The ingress in the todo-chatbot namespace is named 'todo-chatbot-ingress'
and uses the 'nginx' ingress class. It has two rules:
- 'todo.local/api' routes to 'todo-chatbot-backend' service on port 8000
- 'todo.local/' routes to 'todo-chatbot-frontend' service on port 3000
```

**Outcome**: AI correctly described the ingress resource, identifying the host, ingress class, and both routing rules with their target services and ports.

---

## Operation 3: List Services

**Natural Language Input**:
```
show me all services in todo-chatbot namespace
```

**AI-Generated Command**:
```bash
kubectl get services -n todo-chatbot
```

**AI Output**:
```
There are two services in the todo-chatbot namespace:
1. todo-chatbot-backend with ClusterIP 10.110.46.175 and port 8000/TCP
2. todo-chatbot-frontend with ClusterIP 10.110.216.147 and port 3000/TCP
```

**Outcome**: AI correctly listed all services with their types, cluster IPs, and port configurations.

---

## Configuration

kubectl-ai was configured to use Groq's OpenAI-compatible API:

```bash
OPENAI_API_KEY="<groq-api-key>"
OPENAI_BASE_URL="https://api.groq.com/openai/v1"
kubectl-ai --llm-provider openai --model llama-3.3-70b-versatile \
  --enable-tool-use-shim --quiet --skip-permissions "<query>"
```

**Key flags**:
- `--llm-provider openai`: Uses OpenAI-compatible API (Groq)
- `--model llama-3.3-70b-versatile`: Groq's LLama 3.3 70B model
- `--enable-tool-use-shim`: Compatibility layer for non-OpenAI providers
- `--quiet`: Non-interactive mode
- `--skip-permissions`: Auto-approve kubectl commands
