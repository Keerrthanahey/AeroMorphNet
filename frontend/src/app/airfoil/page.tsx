export default function AirfoilPage() {
  return (
    <main className="min-h-screen bg-slate-950 px-6 py-24 text-slate-100">
      <div className="mx-auto max-w-4xl">
        <h1 className="mb-6 text-3xl font-semibold tracking-tight text-slate-50 sm:text-5xl">PARSEC Airfoil Lab</h1>
        <p className="text-sm text-slate-300">Interactive PARSEC editor. Status: <span className="text-amber-300">NOT CONNECTED</span> to ANSYS. Display modes: Original / AI Optimised / ANSYS Validated.</p>
      </div>
    </main>
  );
}
