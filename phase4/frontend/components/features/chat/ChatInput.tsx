// Enhanced ChatInput with modern design

'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles } from 'lucide-react';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export function ChatInput({ onSend, disabled, placeholder = "Type a message..." }: ChatInputProps) {
  const [message, setMessage] = useState('');
  const [isFocused, setIsFocused] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [message]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (message.trim() && !disabled) {
      onSend(message.trim());
      setMessage('');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="p-4">
      <div className={`
        relative flex items-end gap-3 p-2 rounded-2xl border-2 bg-card transition-all duration-200
        ${isFocused ? 'border-primary/50 shadow-lg shadow-primary/10' : 'border-border'}
        ${disabled ? 'opacity-60' : ''}
      `}>
        {/* AI indicator */}
        <div className="flex-shrink-0 self-end pb-2 pl-2">
          <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
            <Sparkles className="w-4 h-4 text-primary" />
          </div>
        </div>

        {/* Input area */}
        <textarea
          ref={textareaRef}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          placeholder={placeholder}
          disabled={disabled}
          rows={1}
          className="flex-1 resize-none bg-transparent py-3 text-sm placeholder:text-muted-foreground focus:outline-none disabled:cursor-not-allowed"
        />

        {/* Send button */}
        <button
          type="submit"
          disabled={disabled || !message.trim()}
          className={`
            flex-shrink-0 self-end mb-1 mr-1 inline-flex items-center justify-center rounded-xl w-10 h-10
            transition-all duration-200
            ${message.trim() && !disabled
              ? 'gradient-primary text-white shadow-lg shadow-primary/25 hover:shadow-primary/40 hover:scale-105'
              : 'bg-muted text-muted-foreground'
            }
            disabled:pointer-events-none disabled:opacity-50
          `}
        >
          {disabled ? (
            <Loader2 className="h-5 w-5 animate-spin" />
          ) : (
            <Send className="h-5 w-5" />
          )}
        </button>
      </div>

      {/* Helper text */}
      <p className="text-[11px] text-muted-foreground/60 text-center mt-3">
        Press <kbd className="px-1.5 py-0.5 rounded bg-muted text-[10px] font-mono">Enter</kbd> to send
        <span className="mx-2">·</span>
        <kbd className="px-1.5 py-0.5 rounded bg-muted text-[10px] font-mono">Shift + Enter</kbd> for new line
      </p>
    </form>
  );
}
