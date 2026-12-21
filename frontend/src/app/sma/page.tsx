import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function SmaPage() {
  return (
    <PageShell
      title="SMA Lab"
      subtitle="Shape-memory-alloy actuation configurations. Estimates are reduced-order unless a validated FEA adapter is connected (currently NOT CONNECTED)."
    >
      <ResourceList
        path="/api/v1/sma/configurations"
        emptyLabel="No SMA configurations stored yet. POST /api/v1/sma/configurations to create one."
      />
    </PageShell>
  );
}
