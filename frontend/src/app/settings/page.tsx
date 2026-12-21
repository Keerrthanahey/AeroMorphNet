"use client";

import { PageShell } from "@/components/page-shell";
import {
  API_BASE,
  getReadiness,
  getSystemInfo,
  type Readiness,
  type SystemInfo,
} from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

export default function SettingsPage() {
  const ready = useApi<Readiness>(getReadiness);
  const info = useApi<SystemInfo>(getSystemInfo);

  return (
    <PageShell
      title="Settings"
      subtitle="Runtime configuration and live integration status. Set NEXT_PUBLIC_API_URL to point the UI at a different backend."
    >
      <section className="space-y-2 rounded-xl border border-white/5 bg-white/5 p-6 text-sm">
        <p className="text-xs uppercase tracking-[0.4em] text-slate-400">
          API base
        </p>
        <p className="font-mono text-cyan-300">{API_BASE}</p>
        {ready.data && (
          <p className="text-xs text-slate-400">
            {ready.data.service} v{ready.data.version} · {ready.data.environment} ·
            database: {ready.data.database}
          </p>
        )}
        {ready.error && <p className="text-sm text-amber-300">{ready.error}</p>}
      </section>

      {info.data && (
        <>
          <section className="space-y-3">
            <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
              Integrations
            </h2>
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {Object.entries(info.data.integrations).map(([name, state]) => (
                <div
                  key={name}
                  className="flex items-center justify-between rounded-lg border border-white/5 bg-white/5 px-3 py-2 text-xs"
                >
                  <span className="text-slate-300">
                    {name.replace(/_/g, " ")}
                  </span>
                  <span
                    className={cn(
                      state === "CONNECTED" ? "text-emerald-300" : "text-amber-300",
                    )}
                  >
                    {state}
                  </span>
                </div>
              ))}
            </div>
          </section>

          <section className="grid gap-6 sm:grid-cols-2">
            <div className="space-y-3">
              <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
                Feature schema
              </h2>
              <ul className="space-y-1 text-xs text-slate-300">
                {info.data.features.map((name) => (
                  <li key={name} className="font-mono">
                    {name}
                  </li>
                ))}
              </ul>
            </div>
            <div className="space-y-3">
              <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
                Target schema
              </h2>
              <ul className="space-y-1 text-xs text-slate-300">
                {info.data.targets.map((name) => (
                  <li key={name} className="font-mono">
                    {name}
                  </li>
                ))}
              </ul>
            </div>
          </section>
        </>
      )}
    </PageShell>
  );
}
