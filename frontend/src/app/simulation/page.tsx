"use client";

import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";
import { getAdapters, type Adapter } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

export default function SimulationPage() {
  const adapters = useApi<{ adapters: Adapter[] }>(getAdapters);

  return (
    <PageShell
      title="Simulation"
      subtitle="Simulation jobs and solver adapters. The SYNTHETIC adapter is always available; solver adapters (XFOIL, SU2, ANSYS) report availability honestly."
    >
      <section className="space-y-4">
        <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
          Adapters
        </h2>
        {adapters.error && (
          <p className="text-sm text-amber-300">{adapters.error}</p>
        )}
        {adapters.data && (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {adapters.data.adapters.map((adapter) => (
              <div
                key={adapter.name}
                className="space-y-2 rounded-xl border border-white/5 bg-white/5 p-4"
              >
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm font-medium text-slate-100">
                    {adapter.name}
                  </p>
                  <span
                    className={cn(
                      "rounded-full border px-2 py-0.5 text-[0.65rem] uppercase tracking-[0.2em]",
                      adapter.available
                        ? "border-emerald-400/40 bg-emerald-400/10 text-emerald-300"
                        : "border-amber-400/30 bg-amber-400/10 text-amber-300",
                    )}
                  >
                    {adapter.available ? "AVAILABLE" : "NOT CONNECTED"}
                  </span>
                </div>
                <p className="text-[0.7rem] uppercase tracking-[0.2em] text-slate-500">
                  source: {adapter.source} · validation L{adapter.validation_level}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      <ResourceList
        path="/api/v1/simulations"
        emptyLabel="No simulation results stored yet. POST /api/v1/simulations/jobs to run one."
      />
    </PageShell>
  );
}
