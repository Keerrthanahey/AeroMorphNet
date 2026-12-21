import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function ModelsPage() {
  return (
    <PageShell
      title="Models & Datasets"
      subtitle="Model registry and dataset provenance. Every artifact is tagged with its data source and validation level."
    >
      <ResourceList
        path="/api/v1/models"
        emptyLabel="No registered models yet. POST /api/v1/models/train to fit a surrogate."
      />
      <ResourceList
        path="/api/v1/datasets"
        emptyLabel="No datasets registered yet. POST /api/v1/datasets or /api/v1/datasets/import."
      />
    </PageShell>
  );
}
