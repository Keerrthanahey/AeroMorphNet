import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function DatasetsPage() {
  return (
    <PageShell
      title="Datasets"
      subtitle="Registered datasets with row counts and a source breakdown (SYNTHETIC, SOLVER, EXPERIMENTAL, REFERENCE)."
    >
      <ResourceList
        path="/api/v1/datasets"
        emptyLabel="No datasets registered yet. POST /api/v1/datasets or /api/v1/datasets/import."
      />
    </PageShell>
  );
}
