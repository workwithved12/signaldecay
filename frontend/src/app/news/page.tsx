"use client";

import { useEffect, useState } from "react";
import { ExternalLink } from "lucide-react";
import { api } from "@/services/api";
import { NewsArticle } from "@/types";
import { EpistemicNotice, ErrorState, LoadingState } from "@/components/ui/StateBanner";

export default function NewsPage() {
  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getNews().then(setArticles).catch((e) => setError(e.message));
  }, []);

  return (
    <div className="flex flex-col gap-5">
      <header>
        <h2 className="text-2xl font-semibold text-white tracking-tight">News Intelligence</h2>
        <p className="text-sm text-slate-400 mt-0.5">NLP entity extraction, topic classification, and event-tone scoring</p>
      </header>

      <EpistemicNotice message="News events are shown alongside economic indicators for contextual monitoring only. SignalDecay never claims that a news event caused an economic change." />

      {error ? (
        <ErrorState message={error} />
      ) : articles.length === 0 ? (
        <LoadingState label="Loading news intelligence..." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {articles.map((art) => (
            <article key={art.id} className="glass-panel glass-panel-hover rounded-2xl p-5 flex flex-col gap-3">
              <div className="flex items-start justify-between gap-2">
                <span className="text-[11px] uppercase tracking-wider text-sky-300 font-medium">
                  {art.topic.replace("_", " ")} · {art.country_iso3 || "GLOBAL"}
                </span>
                <span
                  className={`text-[11px] px-2 py-0.5 rounded-full border ${
                    art.tone_label === "negative"
                      ? "bg-rose-500/15 text-rose-200 border-rose-400/25"
                      : art.tone_label === "positive"
                      ? "bg-emerald-500/15 text-emerald-200 border-emerald-400/25"
                      : "bg-slate-500/20 text-slate-200 border-white/15"
                  }`}
                >
                  {art.tone_label} ({art.tone_score.toFixed(2)})
                </span>
              </div>
              <h3 className="text-sm font-semibold text-white leading-snug">{art.title}</h3>
              <p className="text-xs text-slate-300 leading-relaxed">{art.summary}</p>
              <div className="flex flex-wrap gap-1.5">
                {art.entities_json.map((ent) => (
                  <span key={ent} className="text-[10px] px-2 py-0.5 rounded-md bg-white/[0.06] text-slate-300 border border-white/10">
                    {ent}
                  </span>
                ))}
              </div>
              <div className="mt-auto pt-2 flex items-center justify-between text-[11px] text-slate-400 border-t border-white/[0.06]">
                <span>{art.publisher}</span>
                <a href={art.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-sky-300 hover:text-sky-200">
                  Source <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
