export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

export type Source = {
  title: string;
  url: string;
};

export async function chat(message: string, conversationId?: string) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId }),
  });

  if (!response.ok) {
    throw new Error('Chat failed');
  }

  return response.json() as Promise<{
    answer: string;
    sources: Source[];
    conversation_id: string;
  }>;
}

export async function stats() {
  const response = await fetch(`${API_URL}/stats`, { cache: 'no-store' });

  if (!response.ok) {
    throw new Error('Stats request failed');
  }

  return response.json();
}
