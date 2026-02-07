// Enhanced MessageBubble with modern design

'use client';

import { ChatMessage } from '@/lib/types/chat';
import { User, Sparkles, Wrench, CheckCircle2 } from 'lucide-react';
import { cn } from '@/lib/utils';

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';
  const isTool = message.role === 'tool';

  // Format tool calls for display
  const toolInfo = message.tool_calls?.calls?.map(call => ({
    name: call.name.replace('todo_', ''),
    args: call.arguments,
  }));

  // Check if tool was successful
  const toolResults = message.tool_results?.results;
  const hasSuccess = toolResults?.some(r => r.result?.success);

  return (
    <div className={cn(
      "flex gap-4 py-4 group",
      isUser && "flex-row-reverse"
    )}>
      {/* Avatar */}
      <div className={cn(
        "flex-shrink-0 w-10 h-10 rounded-xl flex items-center justify-center shadow-sm",
        isUser && "gradient-primary text-white",
        isAssistant && "bg-gradient-to-br from-primary/20 to-purple-500/20 text-primary",
        isTool && "bg-amber-500/10 text-amber-500"
      )}>
        {isUser && <User className="w-5 h-5" />}
        {isAssistant && <Sparkles className="w-5 h-5" />}
        {isTool && <Wrench className="w-5 h-5" />}
      </div>

      {/* Message Content */}
      <div className={cn(
        "flex-1 max-w-[80%] space-y-2",
        isUser && "flex flex-col items-end"
      )}>
        {/* Role label */}
        <p className={cn(
          "text-xs font-medium",
          isUser ? "text-primary" : "text-muted-foreground"
        )}>
          {isUser ? 'You' : isAssistant ? 'AI Assistant' : 'Tool'}
        </p>

        {/* Message bubble */}
        <div className={cn(
          "rounded-2xl px-4 py-3 shadow-sm",
          isUser && "gradient-primary text-white rounded-tr-md",
          isAssistant && "bg-card border border-border rounded-tl-md",
          isTool && "bg-amber-50 dark:bg-amber-900/10 border border-amber-200 dark:border-amber-800/30 rounded-tl-md"
        )}>
          <p className={cn(
            "text-sm leading-relaxed whitespace-pre-wrap",
            isUser ? "text-white" : "text-foreground"
          )}>
            {message.content}
          </p>
        </div>

        {/* Tool calls indicator */}
        {toolInfo && toolInfo.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {toolInfo.map((tool, idx) => (
              <span
                key={idx}
                className={cn(
                  "inline-flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-full transition-colors",
                  hasSuccess
                    ? "bg-green-500/10 text-green-600 dark:text-green-400"
                    : "bg-blue-500/10 text-blue-600 dark:text-blue-400"
                )}
              >
                {hasSuccess ? (
                  <CheckCircle2 className="w-3.5 h-3.5" />
                ) : (
                  <Wrench className="w-3.5 h-3.5" />
                )}
                <span className="capitalize">{tool.name}</span>
              </span>
            ))}
          </div>
        )}

        {/* Timestamp */}
        <p className={cn(
          "text-[10px] text-muted-foreground/60 opacity-0 group-hover:opacity-100 transition-opacity"
        )}>
          {new Date(message.created_at).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
          })}
        </p>
      </div>
    </div>
  );
}
