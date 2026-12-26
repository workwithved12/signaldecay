"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Activity,
  LineChart,
  Newspaper,
  Globe2,
  FlaskConical,
  BookOpen,
  Radio,
} from "lucide-react";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/signals", label: "Signals", icon: Activity },
  { href: "/economic", label: "Economic", icon: LineChart },
  { href: "/news", label: "News", icon: Newspaper },
  { href: "/regional", label: "Regional", icon: Globe2 },
  { href: "/research", label: "Research", icon: FlaskConical },
  { href: "/methodology", label: "Methodology", icon: BookOpen },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <header className="sticky top-4 z-30 flex flex-wrap items-center justify-between gap-4 px-5 py-3 rounded-full glass-panel">
      <Link href="/" className="flex items-center gap-3 group">
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-sky-400/30 to-indigo-500/30 border border-white/20 flex items-center justify-center group-hover:border-sky-300/50 transition-colors">
          <Radio className="w-4 h-4 text-sky-300" />
        </div>
        <div className="flex items-baseline gap-2">
          <span className="font-serif text-xl tracking-tight text-white">SignalDecay</span>
          <span className="hidden sm:inline text-[11px] uppercase tracking-[0.18em] text-slate-400">
            Terminal
          </span>
        </div>
      </Link>

      <nav className="flex items-center gap-1 overflow-x-auto max-w-full py-0.5">
        {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-all ${
                active
                  ? "bg-white text-slate-950 shadow-sm"
                  : "text-slate-300/85 hover:text-white hover:bg-white/[0.08]"
              }`}
            >
              <Icon className={`w-3.5 h-3.5 ${active ? "text-slate-900" : "text-slate-400"}`} />
              <span>{label}</span>
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
