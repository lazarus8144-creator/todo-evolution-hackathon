# Phase 3 Quickstart Guide: AI-Powered Todo Chatbot

**Feature Branch**: `001-phase3-ai-chatbot`
**Date**: 2026-01-20
**Spec Reference**: [spec.md](./spec.md)

## Prerequisites

Before starting Phase 3 implementation, ensure:

1. **Phase 1 Complete**: Authentication system running (Better Auth + JWT)
2. **Phase 2 Complete**: Backend API running (FastAPI + PostgreSQL)
3. **OpenAI API Key**: Access to OpenAI API with GPT-4 capabilities
4. **Python 3.11+**: Backend development environment
5. **Node.js 18+**: Frontend development environment

## Environment Setup

### Backend (.env additions)

```env
# Phase 3 additions (add to existing .env)
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4o
AI_MAX_TOKENS=4096
AI_TEMPERATURE=0.7
```

### Frontend (.env.local additions)

```env
# Phase 3 additions (add to existing .env.local)
NEXT_PUBLIC_CHAT_ENABLED=true
```

## Quick Implementation Steps

### Step 1: Database Migration

Run from backend directory:

```bash
cd phase2/backend

# Create migration files
alembic revision -m "add_conversations_table"
alembic revision -m "add_messages_table"

# Apply migrations
alembic upgrade head
```

### Step 2: Install Backend Dependencies

```bash
# Add to requirements.txt or pyproject.toml
pip install openai python-dateutil

# Or with poetry/uv
poetry add openai python-dateutil
```

### Step 3: Create Backend Files

Create these files in the backend:

```
backend/src/
├── models/
│   └── chat_models.py      # Conversation & Message SQLModel entities
├── services/
│   └── chat_service.py     # AI orchestration + tool execution
├── api/v1/
│   └── chat.py             # Chat API endpoints
└── tools/
    ├── __init__.py
    ├── tool_definitions.py # OpenAI function definitions
    └── tool_executor.py    # Tool execution logic
```

### Step 4: Install Frontend Dependencies

```bash
cd phase2/frontend

# Add chat UI dependencies
npm install @radix-ui/react-scroll-area
```

### Step 5: Create Frontend Files

Create these files in the frontend:

```
frontend/
├── components/chat/
│   ├── ChatContainer.tsx
│   ├── MessageList.tsx
│   ├── MessageBubble.tsx
│   ├── ChatInput.tsx
│   ├── ConversationSidebar.tsx
│   └── ToolIndicator.tsx
├── lib/
│   └── chat-client.ts      # Chat API client
├── lib/types/
│   └── chat.ts             # TypeScript interfaces
└── app/(dashboard)/chat/
    └── page.tsx            # Chat page
```

## Minimal Implementation Example

### Backend: Chat Service Skeleton

```python
# backend/src/services/chat_service.py

from openai import AsyncOpenAI
from sqlmodel import Session, select
from src.models.chat_models import Conversation, Message
from src.services.task_service import TaskService
from src.config import settings

class ChatService:
    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id
        self.openai = AsyncOpenAI(api_key=settings.openai_api_key)
        self.tools = self._get_tool_definitions()

    async def process_message(
        self,
        conversation_id: str,
        content: str
    ) -> dict:
        # 1. Save user message
        user_msg = self._save_message(conversation_id, "user", content)

        # 2. Load conversation history
        history = self._load_history(conversation_id)

        # 3. Call OpenAI with tools
        response = await self.openai.chat.completions.create(
            model=settings.openai_model,
            messages=history,
            tools=self.tools,
            tool_choice="auto"
        )

        # 4. Execute tool calls if any
        assistant_content = response.choices[0].message.content
        tool_calls = None

        if response.choices[0].message.tool_calls:
            tool_calls = await self._execute_tools(
                response.choices[0].message.tool_calls
            )
            # Get final response after tool execution
            # ...

        # 5. Save assistant message
        assistant_msg = self._save_message(
            conversation_id, "assistant", assistant_content, tool_calls
        )

        return {
            "user_message": user_msg,
            "assistant_message": assistant_msg
        }

    def _get_tool_definitions(self) -> list:
        """Return OpenAI function calling tool definitions."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "todo_create",
                    "description": "Create a new todo task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "description": {"type": "string"},
                            "due_date": {"type": "string", "format": "date"},
                            "priority": {"type": "string", "enum": ["low", "medium", "high"]}
                        },
                        "required": ["title"]
                    }
                }
            },
            # ... other tools
        ]

    async def _execute_tools(self, tool_calls) -> dict:
        """Execute MCP tools via existing TaskService."""
        for call in tool_calls:
            if call.function.name == "todo_create":
                args = json.loads(call.function.arguments)
                task = TaskService.create_task(
                    db=self.db,
                    user_id=self.user_id,  # From JWT, never from AI
                    title=args["title"],
                    description=args.get("description")
                )
                # ... build result
```

### Frontend: Chat Input Component Skeleton

```tsx
// frontend/components/chat/ChatInput.tsx

'use client';

import { useState } from 'react';
import { chatClient } from '@/lib/chat-client';

interface ChatInputProps {
  conversationId: string;
  onMessageSent: (response: ChatResponse) => void;
}

export function ChatInput({ conversationId, onMessageSent }: ChatInputProps) {
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || isLoading) return;

    setIsLoading(true);
    try {
      const response = await chatClient.sendMessage(conversationId, message);
      onMessageSent(response);
      setMessage('');
    } catch (error) {
      // Handle error
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-2 p-4 border-t">
      <input
        type="text"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Type a message..."
        className="flex-1 px-4 py-2 border rounded-lg"
        disabled={isLoading}
      />
      <button
        type="submit"
        disabled={isLoading || !message.trim()}
        className="px-4 py-2 bg-blue-500 text-white rounded-lg disabled:opacity-50"
      >
        {isLoading ? 'Sending...' : 'Send'}
      </button>
    </form>
  );
}
```

## Testing the Integration

### 1. Test Database Migration

```bash
# Verify tables created
psql $DATABASE_URL -c "\dt"
# Should show: conversations, messages (new) + users, tasks (existing)
```

### 2. Test Chat API

```bash
# Create conversation
curl -X POST http://localhost:8000/api/v1/chat/conversations \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test conversation"}'

# Send message
curl -X POST http://localhost:8000/api/v1/chat/conversations/{id}/messages \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "Add buy groceries to my list"}'
```

### 3. Test Tool Execution

Verify the AI correctly invokes tools by checking:
1. Task is created in database
2. Response includes tool_calls metadata
3. Task appears in both chat and REST API responses

## Common Issues & Solutions

### Issue: OpenAI Rate Limits

**Solution**: Implement exponential backoff:

```python
import asyncio
from openai import RateLimitError

async def call_with_retry(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await func()
        except RateLimitError:
            wait = 2 ** attempt
            await asyncio.sleep(wait)
    raise Exception("Max retries exceeded")
```

### Issue: Context Window Exceeded

**Solution**: Implement message truncation:

```python
def truncate_history(messages: list, max_tokens: int = 8000) -> list:
    # Keep system prompt + recent messages
    # Estimate 4 chars per token
    ...
```

### Issue: JWT Not Propagating

**Solution**: Ensure `get_current_user` dependency is applied to all chat endpoints:

```python
@router.post("/chat/conversations/{id}/messages")
async def send_message(
    id: str,
    data: MessageCreateRequest,
    user_id: str = Depends(get_current_user),  # CRITICAL
    db: Session = Depends(get_db)
):
    ...
```

## Next Steps

After quickstart setup:

1. **Run `/sp.tasks`** to generate detailed implementation tasks
2. **Follow TDD** - write tests before implementation
3. **Check constitution compliance** at each phase
4. **Create ADRs** for significant decisions

## Reference Files

| File | Purpose |
|------|---------|
| [spec.md](./spec.md) | Full feature specification |
| [research.md](./research.md) | Technology research findings |
| [data-model.md](./data-model.md) | Database schema details |
| [contracts/chat-api.yaml](./contracts/chat-api.yaml) | OpenAPI specification |
| [contracts/mcp-tools.yaml](./contracts/mcp-tools.yaml) | MCP tool definitions |
