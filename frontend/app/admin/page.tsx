'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

import { API_URL, stats } from '@/lib/api';

type Stats = {
  pages_indexed?: number;
  last_crawl?: string | null;
  pages_updated?: number;
  pages_added?: number;
  pages_deleted?: number;
  total_questions?: number;
  logs?: string[];
};

export default function Admin() {
  const [dashboardStats, setDashboardStats] = useState<Stats>({});
  const [syncing, setSyncing] = useState(false);

  useEffect(() => {
    stats().then(setDashboardStats);
  }, []);

  async function syncWebsite() {
    setSyncing(true);
    try {
      await fetch(`${API_URL}/sync`, { method: 'POST' });
      setDashboardStats(await stats());
    } finally {
      setSyncing(false);
    }
  }

  const cards = [
    ['Pages Indexed', dashboardStats.pages_indexed],
    ['Last Crawl', dashboardStats.last_crawl || 'Never'],
    ['Pages Updated', dashboardStats.pages_updated],
    ['Pages Added', dashboardStats.pages_added],
    ['Pages Deleted', dashboardStats.pages_deleted],
    ['Total Questions', dashboardStats.total_questions],
  ];

  return (
    <main className="aurora min-h-screen p-6 text-white">
      <div className="mx-auto max-w-6xl">
        <h1 className="text-4xl font-bold">Admin Dashboard</h1>
        <button onClick={syncWebsite} className="my-6 rounded-full bg-white px-5 py-3 font-bold text-black">
          {syncing ? 'Syncing…' : 'Sync Now'}
        </button>
        <button
          onClick={() => navigator.clipboard.writeText(JSON.stringify(dashboardStats.logs || [], null, 2))}
          className="ml-3 rounded-full border border-white/20 px-5 py-3"
        >
          Export Logs
        </button>

        <div className="grid gap-4 md:grid-cols-3">
          {cards.map(([label, value]) => (
            <motion.div whileHover={{ scale: 1.02 }} className="glass rounded-3xl p-6" key={String(label)}>
              <p className="text-slate-300">{label}</p>
              <b className="mt-2 block text-2xl">{String(value ?? 0)}</b>
            </motion.div>
          ))}
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          {['Daily Crawls', 'Popular Questions', 'Website Changes'].map((title) => (
            <div className="glass h-56 rounded-3xl p-6" key={title}>
              <h2 className="font-bold">{title}</h2>
              <div className="mt-8 h-24 rounded-2xl bg-gradient-to-r from-cyan-400/30 to-violet-500/30" />
            </div>
          ))}
        </div>

        <pre className="glass mt-6 max-h-80 overflow-auto rounded-3xl p-6">
          {(dashboardStats.logs || []).join('\n')}
        </pre>
      </div>
    </main>
  );
}
