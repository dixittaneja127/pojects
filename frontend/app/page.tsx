'use client';

import { motion } from 'framer-motion';
import { ArrowRight, BookOpen, CalendarDays, GraduationCap, Mail, Megaphone, Sparkles, Users } from 'lucide-react';

import { Button, Card } from '@/components/ui';

const quickActions = [
  { title: 'Admissions', icon: GraduationCap },
  { title: 'Latest Notices', icon: Megaphone },
  { title: 'Academics', icon: BookOpen },
  { title: 'Events', icon: CalendarDays },
  { title: 'Faculty', icon: Users },
  { title: 'Contact', icon: Mail },
];

export default function Home() {
  return (
    <main className="aurora min-h-screen overflow-hidden px-5 py-8 text-white">
      <div className="pointer-events-none fixed inset-0 opacity-60">
        {Array.from({ length: 24 }).map((_, index) => (
          <motion.span
            aria-hidden="true"
            className="absolute size-1 rounded-full bg-cyan-200"
            initial={{ opacity: 0, scale: 0 }}
            animate={{ opacity: [0.2, 0.8, 0.2], y: [-10, 20, -10], scale: [1, 1.8, 1] }}
            transition={{ duration: 5 + (index % 6), repeat: Infinity, delay: index * 0.15 }}
            style={{ left: `${(index * 37) % 100}%`, top: `${(index * 19) % 100}%` }}
            key={index}
          />
        ))}
      </div>

      <section className="relative mx-auto flex min-h-[90vh] max-w-6xl flex-col items-center justify-center text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass mb-8 rounded-full px-4 py-2 text-sm text-cyan-100"
        >
          <Sparkles className="mr-2 inline size-4" />
          Official HES website-grounded AI
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          className="max-w-4xl bg-gradient-to-br from-white via-cyan-100 to-violet-200 bg-clip-text text-5xl font-black tracking-tight text-transparent md:text-7xl"
        >
          Welcome to HES AI Assistant
        </motion.h1>

        <p className="mt-6 max-w-2xl text-lg text-slate-300">
          Your intelligent school assistant powered by AI.
        </p>

        <div className="mt-10 flex flex-wrap justify-center gap-4">
          <Button href="/chat">
            Start Chat <ArrowRight className="inline size-4" />
          </Button>
          <Button href="#learn">Learn More</Button>
        </div>

        <div id="learn" className="mt-16 grid w-full gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {quickActions.map(({ title, icon: Icon }, index) => (
            <Card key={title}>
              <div className="text-left">
                <span className="text-sm text-cyan-300">0{index + 1}</span>
                <Icon className="mt-4 size-7 text-violet-200" />
                <h2 className="mt-3 text-2xl font-bold">{title}</h2>
                <p className="mt-2 text-slate-300">
                  Ask current questions sourced only from the official Happy English School website.
                </p>
              </div>
            </Card>
          ))}
        </div>
      </section>
    </main>
  );
}
