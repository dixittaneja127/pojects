'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { Copy, LayoutDashboard, Mic, Paperclip, RefreshCw, Send, Settings } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

import { Source, chat } from '@/lib/api';

type Message = {
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
};

const suggestions = [
  'What are the admissions details?',
  'Show latest notices',
  'How can I contact the school?',
];

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [conversationId, setConversationId] = useState<string>();
  const [loading, setLoading] = useState(false);

  async function submit(prompt = input) {
    if (!prompt.trim() || loading) return;
    setInput('');
    setMessages((current) => [...current, { role: 'user', content: prompt }]);
    setLoading(true);

    try {
      const response = await chat(prompt, conversationId);
      setConversationId(response.conversation_id);
      setMessages((current) => [
        ...current,
        { role: 'assistant', content: response.answer, sources: response.sources },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen bg-[#05060a] text-white">
      <aside className="hidden w-72 border-r border-white/10 p-4 md:block">
        <button
          onClick={() => {
            setMessages([]);
            setConversationId(undefined);
          }}
          className="glass w-full rounded-2xl p-3 text-left"
        >
          New Chat
        </button>
        {['Conversation History', 'Search Chats', 'Settings', 'Admin Dashboard', 'Profile'].map((item, index) => (
          <a
            href={item === 'Admin Dashboard' ? '/admin' : '#'}
            className="mt-3 flex gap-2 rounded-xl p-3 text-slate-300 hover:bg-white/10"
            key={item}
          >
            {index === 2 ? <Settings /> : null}
            {index === 3 ? <LayoutDashboard /> : null}
            {item}
          </a>
        ))}
      </aside>

      <section className="aurora flex flex-1 flex-col">
        <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col p-4">
          <div className="flex-1 space-y-5 overflow-y-auto pb-36">
            {messages.length === 0 ? (
              <div className="pt-24 text-center">
                <h1 className="text-4xl font-bold">How can I help with HES today?</h1>
                <div className="mt-8 flex flex-wrap justify-center gap-3">
                  {suggestions.map((prompt) => (
                    <button className="glass rounded-full px-4 py-2" onClick={() => submit(prompt)} key={prompt}>
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            ) : null}

            {messages.map((message, index) => (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                key={`${message.role}-${index}`}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-3xl p-4 ${
                    message.role === 'user' ? 'bg-cyan-500 text-slate-950' : 'glass'
                  }`}
                >
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                  {message.sources?.length ? (
                    <div className="mt-4 border-t border-white/10 pt-3 text-sm">
                      <b>Sources</b>
                      {message.sources.map((source) => (
                        <a className="block text-cyan-300" href={source.url} key={source.url}>
                          {source.title}
                        </a>
                      ))}
                    </div>
                  ) : null}
                  <div className="mt-3 flex gap-3 opacity-70">
                    <Copy className="size-4" />
                    <RefreshCw className="size-4" />
                    <button aria-label="Helpful response">👍</button>
                    <button aria-label="Unhelpful response">👎</button>
                  </div>
                </div>
              </motion.div>
            ))}
            {loading ? <div className="glass w-fit rounded-3xl p-4">Typing…</div> : null}
          </div>

          <form onSubmit={(event) => { event.preventDefault(); submit(); }} className="fixed bottom-4 left-4 right-4 mx-auto max-w-4xl">
            <div className="glass flex items-end gap-2 rounded-3xl p-3">
              <Paperclip />
              <textarea
                value={input}
                onChange={(event) => setInput(event.target.value)}
                rows={1}
                className="max-h-40 flex-1 resize-none bg-transparent p-2 outline-none"
                placeholder="Ask about Happy English School…"
              />
              <Mic />
              <button className="rounded-full bg-white p-3 text-black" aria-label="Send message">
                <Send className="size-4" />
              </button>
            </div>
          </form>
        </div>
      </section>
    </main>
  );
}
