'use client';

import { ChatContainer } from '@/components/features/chat';

export default function ChatPage() {
  const handleConversationCreated = (id: string) => {
    // Update URL without full navigation
    window.history.pushState({}, '', `/chat/${id}`);
  };

  return (
    <div className="h-[calc(100vh-4rem)]">
      <ChatContainer onConversationCreated={handleConversationCreated} />
    </div>
  );
}
