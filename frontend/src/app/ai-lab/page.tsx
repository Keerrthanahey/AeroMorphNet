import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";
import { StatusStrip } from "@/components/status-strip";

export default function AiLabPage() {
  return (
    <PageShell
      title="AI Lab"
      subtitle="Surrogate-assisted loop: train a model on a dataset, predict on candidate designs, then feed the most informative candidates to the solver adapters."
    >
      <StatusStrip />
      <ResourceList
        path="/api/v1/models"
        emptyLabel="No trained models yet. POST /api/v1/models/train to fit a surrogate."
      />
      <ResourceList
        path="/api/v1/experiments"
        emptyLabel="No experiments recorded yet. POST /api/v1/experiments to log a study."
      />
    </PageShell>
  );
}
