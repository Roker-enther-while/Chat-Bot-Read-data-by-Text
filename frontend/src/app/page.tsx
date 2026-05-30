"use client";

import { useEffect, useState } from "react";

type HealthResponse = {
  status: string;
  services: Record<string, string>;
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function SearchPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [query, setQuery] = useState("Tim canh nguoi mac ao do dung gan xe may");
  const [topK, setTopK] = useState(20);

  useEffect(() => {
    fetch(`${apiBaseUrl}/health`)
      .then((response) => response.json())
      .then(setHealth)
      .catch(() =>
        setHealth({
          status: "offline",
          services: { backend: "error" }
        })
      );
  }, []);

  return (
    <main className="min-h-screen bg-panel">
      <header className="border-b border-ink/10 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.28em] text-signal">VietMIRA</p>
            <h1 className="text-2xl font-semibold text-ink">Multimedia Retrieval Console</h1>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <span className="rounded border border-ink/15 bg-panel px-3 py-1">Dataset: local</span>
            <span className="rounded border border-ink/15 bg-panel px-3 py-1">Mode: Interactive</span>
            <span className="rounded border border-signal/40 bg-signal/10 px-3 py-1 text-signal">
              Backend: {health?.status ?? "checking"}
            </span>
          </div>
        </div>
      </header>

      <section className="mx-auto grid max-w-7xl gap-6 px-6 py-8 lg:grid-cols-[280px_1fr]">
        <aside className="border border-ink/10 bg-white p-4">
          <h2 className="text-sm font-semibold uppercase tracking-[0.18em] text-ink/60">Filters</h2>
          <div className="mt-4 space-y-4 text-sm">
            <label className="block">
              <span className="mb-1 block text-ink/70">Asset type</span>
              <select className="w-full border border-ink/15 bg-panel px-3 py-2">
                <option>video + image</option>
                <option>video</option>
                <option>image</option>
                <option>audio</option>
                <option>text</option>
              </select>
            </label>
            <label className="block">
              <span className="mb-1 block text-ink/70">Modality</span>
              <select className="w-full border border-ink/15 bg-panel px-3 py-2">
                <option>hybrid</option>
                <option>visual</option>
                <option>ocr</option>
                <option>transcript</option>
              </select>
            </label>
          </div>
        </aside>

        <div className="space-y-6">
          <section className="border border-ink/10 bg-white p-5">
            <div className="grid gap-3 md:grid-cols-[1fr_120px_auto]">
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                className="border border-ink/15 bg-panel px-4 py-3 outline-none focus:border-signal"
                aria-label="Search query"
              />
              <input
                type="number"
                min={1}
                max={100}
                value={topK}
                onChange={(event) => setTopK(Number(event.target.value))}
                className="border border-ink/15 bg-panel px-4 py-3 outline-none focus:border-signal"
                aria-label="Top K"
              />
              <button className="bg-ink px-5 py-3 font-semibold text-white hover:bg-signal">
                Search
              </button>
            </div>
          </section>

          <section className="grid gap-6 xl:grid-cols-[1fr_360px]">
            <div className="border border-dashed border-ink/20 bg-white p-6">
              <h2 className="text-lg font-semibold">Results</h2>
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                {[1, 2, 3, 4].map((rank) => (
                  <article key={rank} className="border border-ink/10 bg-panel p-4">
                    <div className="aspect-video border border-ink/10 bg-[linear-gradient(135deg,#111827_0%,#334155_55%,#00a36c_100%)]" />
                    <div className="mt-3 flex items-center justify-between text-sm">
                      <span className="font-semibold">Rank {rank}</span>
                      <span className="text-signal">score pending</span>
                    </div>
                    <p className="mt-2 text-sm text-ink/70">Evidence will appear after Milestone 7-8 search implementation.</p>
                  </article>
                ))}
              </div>
            </div>

            <div className="space-y-6">
              <section className="border border-ink/10 bg-white p-5">
                <h2 className="text-lg font-semibold">Query Plan</h2>
                <pre className="mt-3 overflow-auto bg-ink p-4 text-xs text-white">
{`{
  "status": "waiting_for_search",
  "top_k": ${topK}
}`}
                </pre>
              </section>
              <section className="border border-ink/10 bg-white p-5">
                <h2 className="text-lg font-semibold">Evidence Panel</h2>
                <p className="mt-3 text-sm text-ink/70">
                  Select a result to inspect captions, OCR, transcript, objects, audio events, and validation score.
                </p>
              </section>
            </div>
          </section>
        </div>
      </section>
    </main>
  );
}
