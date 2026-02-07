// Enhanced ChatContainer with modern design

'use client';

import { useState, useRef, useEffect } from 'react';
import { ChatMessage } from '@/lib/types/chat';
import { apiClient } from '@/lib/api-client';
import { MessageBubble } from './MessageBubble';
import { ChatInput } from './ChatInput';
import { Loader2, Sparkles, Zap, ListTodo, CheckCircle2 } from 'lucide-react';

interface ChatContainerProps {
  conversationId?: string;
  onConversationCreated?: (id: string) => void;
}

export function ChatContainer({ conversationId, onConversationCreated }: ChatContainerProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState(conversationId);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (conversationId) {
      loadConversation(conversationId);
    }
  }, [conversationId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadConversation = async (id: string) => {
    setIsLoading(true);
    try {
      const response = await apiClient.chat.getConversation(id);
      setMessages(response.messages || []);
      setCurrentConversationId(id);
    } catch (error) {
      console.error('Failed to load conversation:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSend = async (content: string) => {
    setIsSending(true);

    const tempUserMessage: ChatMessage = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempUserMessage]);

    try {
      let convId = currentConversationId;

      if (!convId) {
        const newConv = await apiClient.chat.createConversation({ initial_message: content });
        convId = newConv.id;
        setCurrentConversationId(convId);
        setMessages(newConv.messages || []);
        onConversationCreated?.(convId);
      } else {
        const response = await apiClient.chat.sendMessage(convId, { content });
        setMessages(prev => [
          ...prev.filter(m => m.id !== tempUserMessage.id),
          response.user_message,
          response.assistant_message,
        ]);
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      setMessages(prev => prev.filter(m => m.id !== tempUserMessage.id));
    } finally {
      setIsSending(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 rounded-2xl gradient-primary flex items-center justify-center">
            <Loader2 className="w-6 h-6 text-white animate-spin" />
          </div>
          <p className="text-muted-foreground">Loading conversation...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-3xl mx-auto px-4 py-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center min-h-[500px] text-center animate-fade-in">
              {/* Hero Icon */}
              <div className="relative mb-8">
                <div className="w-24 h-24 rounded-3xl gradient-primary flex items-center justify-center shadow-2xl shadow-primary/30">
                  <Sparkles className="w-12 h-12 text-white" />
                </div>
                <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-green-500 flex items-center justify-center shadow-lg">
                  <Zap className="w-4 h-4 text-white" />
                </div>
              </div>

              <h2 className="text-2xl sm:text-3xl font-bold mb-3">
                AI Task Assistant
              </h2>
              <p className="text-muted-foreground max-w-md mb-10">
                Manage your tasks with natural language. Just tell me what you need!
              </p>

              {/* Suggestion Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 w-full max-w-2xl">
                <button
                  onClick={() => handleSend("Add 'Buy groceries' to my list")}
                  disabled={isSending}
                  className="group p-4 rounded-2xl border border-border bg-card hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5 transition-all text-left"
                >
                  <div className="w-10 h-10 rounded-xl bg-green-500/10 flex items-center justify-center mb-3 group-hover:bg-green-500/20 transition-colors">
                    <ListTodo className="w-5 h-5 text-green-500" />
                  </div>
                  <p className="font-medium text-sm mb-1">Create a task</p>
                  <p className="text-xs text-muted-foreground">&quot;Add buy groceries to my list&quot;</p>
                </button>

                <button
                  onClick={() => handleSend("Show me all my tasks")}
                  disabled={isSending}
                  className="group p-4 rounded-2xl border border-border bg-card hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5 transition-all text-left"
                >
                  <div className="w-10 h-10 rounded-xl bg-blue-500/10 flex items-center justify-center mb-3 group-hover:bg-blue-500/20 transition-colors">
                    <Sparkles className="w-5 h-5 text-blue-500" />
                  </div>
                  <p className="font-medium text-sm mb-1">View tasks</p>
                  <p className="text-xs text-muted-foreground">&quot;Show me all my tasks&quot;</p>
                </button>

                <button
                  onClick={() => handleSend("Mark my first task as done")}
                  disabled={isSending}
                  className="group p-4 rounded-2xl border border-border bg-card hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5 transition-all text-left"
                >
                  <div className="w-10 h-10 rounded-xl bg-purple-500/10 flex items-center justify-center mb-3 group-hover:bg-purple-500/20 transition-colors">
                    <CheckCircle2 className="w-5 h-5 text-purple-500" />
                  </div>
                  <p className="font-medium text-sm mb-1">Complete task</p>
                  <p className="text-xs text-muted-foreground">&quot;Mark first task as done&quot;</p>
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-1">
              {messages.map((message, index) => (
                <div
                  key={message.id}
                  className="animate-fade-in"
                  style={{ animationDelay: `${index * 50}ms` }}
                >
                  <MessageBubble message={message} />
                </div>
              ))}
            </div>
          )}

          {/* Typing indicator */}
          {isSending && (
            <div className="flex gap-4 py-4 animate-fade-in">
              <div className="w-10 h-10 rounded-xl gradient-primary flex items-center justify-center flex-shrink-0">
                <Sparkles className="w-5 h-5 text-white animate-pulse" />
              </div>
              <div className="flex items-center gap-2 px-4 py-3 rounded-2xl bg-muted">
                <div className="flex gap-1">
                  <span className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                <span className="text-sm text-muted-foreground ml-2">Thinking...</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="border-t bg-background/80 backdrop-blur-lg">
        <div className="max-w-3xl mx-auto">
          <ChatInput
            onSend={handleSend}
            disabled={isSending}
            placeholder="Ask me to manage your tasks..."
          />
        </div>
      </div>
    </div>
  );
}
