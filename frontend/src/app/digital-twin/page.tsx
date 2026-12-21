import { PageShell } from "@/components/page-shell";
import { StatusStrip } from "@/components/status-strip";

export default function DigitalTwinPage() {
  return (
    <PageShell
      title="Digital Twin"
      subtitle="Visualisation of morphing, stress and performance with explicit data-source transparency."
    >
      <StatusStrip />
      <section className="rounded-xl border border-white/5 bg-white/5 p-6 text-sm text-slate-300">
        <p>
          No simulation results are loaded, so the twin renders nothing rather
          than inventing data. FEA/CFD-backed visualisation requires a connected
          adapter. Open the{" "}
          <a href="/simulation" className="text-cyan-300 underline underline-offset-4">
            Simulation
          </a>{" "}
          page to inspect adapters and jobs.
        </p>
      </section>
    </PageShell>
  );
}
