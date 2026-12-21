"use client";

import { PageShell } from "@/components/page-shell";
import {
  getAdapters,
  getAnsysStatus,
  type Adapter,
  type AnsysStatus,
} from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

function DomainBadge({ available }: { available: boolean }) {
  return (
    <span
      className={cn(
        "rounded-full border px-2 py-0.5 text-[0.65rem] uppercase tracking-[0.2em]",
        available
          ? "border-emerald-400/40 bg-emerald-400/10 text-emerald-300"
          : "border-amber-400/30 bg-amber-400/10 text-amber-300",
      )}
    >
      {available ? "AVAILABLE" : "NOT CONNECTED"}
    </span>
  );
}

export default function AnsysPage() {
  const status = useApi<AnsysStatus>(getAnsysStatus);
  const adapters = useApi<{ adapters: Adapter[] }>(getAdapters);

  return (
    <PageShell
      title="ANSYS Bridge"
      subtitle="Schema-validated file exchange for external CFD/FEA. No result is fabricated: ANSYS is only CONNECTED when a solver adapter is actually available."
    >
      <section className="space-y-4 rounded-xl border border-white/5 bg-white/5 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
            Bridge status
          </h2>
          {status.data && (
            <DomainBadge available={status.data.ansys_bridge_enabled} />
          )}
        </div>

        {status.loading && (
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">
            Checking…
          </p>
        )}
        {status.error && (
          <p className="text-sm text-amber-300">{status.error}</p>
        )}
        {status.data && (
          <dl className="grid gap-2 text-xs text-slate-300 sm:grid-cols-2">
            <div>
              <dt className="text-slate-500">Incoming</dt>
              <dd className="truncate font-mono text-[0.7rem]">
                {status.data.incoming}
              </dd>
            </div>
            <div>
              <dt className="text-slate-500">Outgoing</dt>
              <dd className="truncate font-mono text-[0.7rem]">
                {status.data.outgoing}
              </dd>
            </div>
            <div>
              <dt className="text-slate-500">Pending incoming files</dt>
              <dd>{status.data.incoming_files.length}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Pending outgoing files</dt>
              <dd>{status.data.outgoing_files.length}</dd>
            </div>
          </dl>
        )}
      </section>

      <section className="space-y-4">
        <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
          Solver adapters
        </h2>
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
                  <DomainBadge available={adapter.available} />
                </div>
                <p className="text-[0.7rem] uppercase tracking-[0.2em] text-slate-500">
                  source: {adapter.source} · validation L{adapter.validation_level}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      <p className="text-xs text-slate-500">
        Use <span className="font-mono text-slate-400">POST /api/v1/ansys/exchange</span>{" "}
        to queue a design for an external solver and{" "}
        <span className="font-mono text-slate-400">/api/v1/ansys/import</span> to
        import a genuine solver result.
      </p>
    </PageShell>
  );
}
