'use client';

import { use } from 'react';
import { ChatContainer } from '@/components/features/chat';

interface ChatConversationPageProps {
  params: Promise<{ id: string }>;
}

export default function ChatConversationPage({ params }: ChatConversationPageProps) {
  const { id } = use(params);

  return (
    <div className="h-[calc(100vh-4rem)]">
      <ChatContainer conversationId={id} />
    </div>
  );
}
