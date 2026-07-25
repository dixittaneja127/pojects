'use client';

import type { ReactNode } from 'react';
import { motion } from 'framer-motion';
import Link from 'next/link';

export function Button({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link
      href={href}
      className="rounded-full bg-white px-5 py-3 font-semibold text-slate-950 shadow-lg shadow-cyan-500/20 transition hover:scale-105 focus:outline-none focus:ring-2 focus:ring-cyan-300"
    >
      {children}
    </Link>
  );
}

export function Card({ children }: { children: ReactNode }) {
  return (
    <motion.div whileHover={{ y: -6, scale: 1.02 }} className="glass rounded-3xl p-6">
      {children}
    </motion.div>
  );
}
