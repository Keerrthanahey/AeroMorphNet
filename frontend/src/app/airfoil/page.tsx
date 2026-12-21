import { PageShell } from "@/components/page-shell";
import { ResourceList } from "@/components/resource-list";

export default function AirfoilPage() {
  return (
    <PageShell
      title="PARSEC Airfoil Lab"
      subtitle="Stored PARSEC airfoil configurations. PARSEC parameters feed geometry generation, surrogate training and the ANSYS file-exchange contract."
    >
      <ResourceList
        path="/api/v1/airfoils"
        emptyLabel="No airfoil configurations stored yet. POST /api/v1/airfoils or /api/v1/airfoils/generate to create one."
      />
    </PageShell>
  );
}
