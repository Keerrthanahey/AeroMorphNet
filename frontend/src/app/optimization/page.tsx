import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function OptimizationPage() {
  return (
    <PageShell
      title="Optimization"
      subtitle="Particle Swarm Optimization over PARSEC and SMA parameters. Runs execute against the surrogate (SYNTHETIC) unless a validated solver adapter is connected."
    >
      <ResourceList
        path="/api/v1/optimization/runs"
        emptyLabel="No optimization runs yet. POST /api/v1/optimization/runs to start one."
      />
    </PageShell>
  );
}
