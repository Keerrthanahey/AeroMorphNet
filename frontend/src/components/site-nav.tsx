"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sparkles } from "lucide-react";

import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/research", label: "Research" },
  { href: "/ai-lab", label: "AI Lab" },
  { href: "/airfoil", label: "Airfoil" },
  { href: "/sma", label: "SMA" },
  { href: "/ansys", label: "ANSYS" },
  { href: "/optimization", label: "Optimization" },
  { href: "/simulation", label: "Simulation" },
  { href: "/digital-twin", label: "Digital Twin" },
  { href: "/models", label: "Models" },
  { href: "/datasets", label: "Datasets" },
  { href: "/predictions", label: "Predictions" },
  { href: "/settings", label: "Settings" },
];

export function SiteNav() {
  const pathname = usePathname();

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/5 bg-slate-950/70 backdrop-blur-xl">
      <nav className="mx-auto flex max-w-7xl items-center gap-4 px-6 py-3">
        <Link href="/" className="flex shrink-0 items-center gap-2">
          <Sparkles className="h-5 w-5 text-cyan-400" />
          <span className="text-xs font-semibold uppercase tracking-[0.5em] text-slate-200">
            AeroMorphNet
          </span>
        </Link>

        <div className="flex flex-1 items-center gap-5 overflow-x-auto text-[0.7rem] font-medium uppercase tracking-[0.25em] text-slate-400 [scrollbar-width:none]">
          {NAV_ITEMS.map((item) => {
            const active =
              pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "shrink-0 transition-colors hover:text-cyan-200",
                  active && "text-cyan-300",
                )}
              >
                {item.label}
              </Link>
            );
          })}
        </div>

        <Link
          href="/ai-lab"
          className={cn(
            buttonVariants({ size: "sm" }),
            "shrink-0 border-cyan-400/40 bg-cyan-500/10 text-cyan-200 hover:bg-cyan-500/20",
          )}
        >
          Launch AI Lab
        </Link>
      </nav>
    </header>
  );
}
