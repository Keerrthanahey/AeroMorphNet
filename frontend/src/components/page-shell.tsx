import type { ReactNode } from "react";

export function PageShell({
  title,
  subtitle,
  actions,
  children,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  children?: ReactNode;
}) {
  return (
    <main className="min-h-screen bg-slate-950 px-6 pb-24 pt-28 text-slate-100">
      <div className="mx-auto max-w-5xl space-y-8">
        <header className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="space-y-3">
            <h1 className="text-3xl font-semibold tracking-tight text-slate-50 sm:text-5xl">
              {title}
            </h1>
            {subtitle && (
              <p className="max-w-3xl text-sm text-slate-300">{subtitle}</p>
            )}
          </div>
          {actions}
        </header>
        {children}
      </div>
    </main>
  );
}
