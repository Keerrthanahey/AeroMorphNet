import { PageShell } from "@/components/page-shell";

export default function ResearchPage() {
  return (
    <PageShell
      title="Research"
      subtitle="AeroMorphNet is a research platform linking PARSEC geometry, SMA actuation, surrogate modelling, PSO and ANSYS file-exchange with explicit data provenance."
    >
      <section className="space-y-4 rounded-xl border border-white/5 bg-white/5 p-6 text-sm text-slate-300">
        <h2 className="text-xs uppercase tracking-[0.4em] text-slate-400">
          Primary reference
        </h2>
        <p>
          Bourisli et al. (2025), “Morphing and control of airfoils for optimum
          lift-to-drag ratio using shape-memory alloy with particle swarm
          optimization of PARSEC parameters”, <em>Engineering Applications of
          Computational Fluid Mechanics</em>.
        </p>
        <p className="font-mono text-xs text-cyan-300">
          DOI: 10.1080/19942060.2025.2525904
        </p>
        <p className="text-xs text-slate-400">
          The NACA 2411 PARSEC parameters shipped with the platform are a
          literature reference only; they are never presented as simulation
          output.
        </p>
      </section>
    </PageShell>
  );
}
