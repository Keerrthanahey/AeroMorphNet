"use client";

import { getReadiness } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

function StatusDot({ connected }: { connected: boolean }) {
  return (
    <span
      className={cn(
        "inline-block h-1.5 w-1.5 rounded-full",
        connected ? "bg-emerald-400" : "bg-amber-400",
      )}
    />
  );
}

export function StatusStrip() {
  const { data, error, loading, reload } = useApi(getReadiness);

  const backendConnected = !loading && !error && !!data;
  const integrations = data?.integrations ?? {};

  return (
    <div className="rounded-xl border border-white/5 bg-white/5 px-4 py-3 backdrop-blur">
      <div className="flex flex-wrap items-center gap-x-5 gap-y-2 text-[0.7rem] uppercase tracking-[0.2em] text-slate-400">
        <span className="flex items-center gap-2">
          <StatusDot connected={backendConnected} />
          Backend{" "}
          <span className={backendConnected ? "text-emerald-300" : "text-amber-300"}>
            {loading ? "CHECKING" : backendConnected ? "CONNECTED" : "NOT CONNECTED"}
          </span>
        </span>

        {data && (
          <span className="flex items-center gap-2">
            <StatusDot connected={data.database === "ok"} />
            Database <span className="text-slate-300">{data.database}</span>
          </span>
        )}

        {Object.entries(integrations).map(([name, state]) => (
          <span key={name} className="flex items-center gap-2">
            <StatusDot connected={state === "CONNECTED"} />
            {name.replace(/_/g, " ")}
            <span className={state === "CONNECTED" ? "text-emerald-300" : "text-amber-300"}>
              {state}
            </span>
          </span>
        ))}

        {error && (
          <button
            type="button"
            onClick={reload}
            className="text-cyan-300 underline underline-offset-4 hover:text-cyan-200"
          >
            Retry
          </button>
        )}
      </div>
      {error && (
        <p className="mt-2 text-xs normal-case tracking-normal text-amber-300/80">
          {error}
        </p>
      )}
    </div>
  );
}
