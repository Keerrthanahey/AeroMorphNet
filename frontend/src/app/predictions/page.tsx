import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function PredictionsPage() {
  return (
    <PageShell
      title="Predictions"
      subtitle="Surrogate predictions with their uncertainty and warnings. Predictions are SURROGATE-sourced and clearly separated from validated solver results."
    >
      <ResourceList
        path="/api/v1/predictions"
        emptyLabel="No predictions stored yet. POST /api/v1/predictions to run a surrogate inference."
      />
    </PageShell>
  );
}
