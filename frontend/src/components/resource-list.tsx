"use client";

import { api, type Paged } from "@/lib/api";
import { useApi } from "@/lib/use-api";

function renderValue(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function ItemCard({ item }: { item: Record<string, unknown> }) {
  const key = String(item.id ?? item.run_id ?? item.job_id ?? "item");
  const entries = Object.entries(item)
    .filter(([k]) => k !== "id")
    .slice(0, 12);

  return (
    <div className="rounded-xl border border-white/5 bg-white/5 p-4">
      <p className="mb-3 truncate font-mono text-xs text-cyan-300">{key}</p>
      <dl className="grid gap-1 text-xs sm:grid-cols-2">
        {entries.map(([k, v]) => (
          <div key={k} className="flex min-w-0 gap-2">
            <dt className="shrink-0 text-slate-500">{k}</dt>
            <dd className="truncate text-slate-200">{renderValue(v)}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export function ResourceList({
  description,
  emptyLabel,
  path,
}: {
  path: string;
  description?: string;
  emptyLabel: string;
}) {
  const { data, error, loading, reload } = useApi<Paged<Record<string, unknown>>>(
    () => api.get<Paged<Record<string, unknown>>>(path),
  );

  return (
    <section className="space-y-4">
      {description && <p className="text-sm text-slate-300">{description}</p>}

      {loading && (
        <p className="text-xs uppercase tracking-[0.3em] text-slate-500">
          Loading…
        </p>
      )}

      {error && (
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4 text-sm text-amber-200">
          <p>{error}</p>
          <button
            type="button"
            onClick={reload}
            className="mt-2 text-xs uppercase tracking-[0.3em] underline underline-offset-4"
          >
            Retry
          </button>
        </div>
      )}

      {data && data.items.length === 0 && (
        <p className="rounded-xl border border-white/5 bg-white/5 p-4 text-sm text-slate-400">
          {emptyLabel}
        </p>
      )}

      {data && data.items.length > 0 && (
        <div className="grid gap-3 md:grid-cols-2">
          {data.items.map((item, index) => (
            <ItemCard key={index} item={item} />
          ))}
        </div>
      )}
    </section>
  );
}
