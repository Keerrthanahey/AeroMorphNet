"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Plane, ArrowUpRight } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/research", label: "Research" },
  { href: "/ai-lab", label: "AI Lab" },
  { href: "/airfoil", label: "Airfoil" },
  { href: "/sma", label: "SMA" },
  { href: "/ansys", label: "ANSYS" },
  { href: "/optimization", label: "Optimise" },
  { href: "/simulation", label: "Simulation" },
  { href: "/digital-twin", label: "Digital Twin" },
  { href: "/models", label: "Models" },
  { href: "/datasets", label: "Data" },
  { href: "/predictions", label: "Predictions" },
];

export function SiteNav() {
  const pathname = usePathname();
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-cyan-100/[0.08] bg-[#030b16]/75 backdrop-blur-2xl">
      <nav className="mx-auto flex h-[70px] max-w-[1600px] items-center gap-5 px-5 sm:px-8">
        <Link href="/" className="group flex shrink-0 items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-lg border border-cyan-300/25 bg-cyan-300/[0.07] text-cyan-300 transition-colors group-hover:bg-cyan-300/15"><Plane size={17} /></span>
          <span className="hidden text-[10px] font-bold uppercase tracking-[.28em] text-slate-100 sm:block">AeroMorph<span className="text-cyan-300">Net</span></span>
        </Link>
        <div className="mx-auto flex min-w-0 flex-1 items-center gap-5 overflow-x-auto text-[9px] font-semibold uppercase tracking-[.16em] text-slate-500 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return <Link key={item.href} href={item.href} className={cn("shrink-0 py-2 transition-colors hover:text-cyan-200", active && "text-cyan-300")}>{item.label}</Link>;
          })}
        </div>
        <Link href="/ai-lab" className="hidden shrink-0 items-center gap-2 rounded-md border border-cyan-300/25 bg-cyan-300/[0.08] px-3 py-2 text-[9px] font-bold uppercase tracking-[.16em] text-cyan-100 transition-all hover:border-cyan-200/60 hover:bg-cyan-300/15 sm:inline-flex">Launch lab <ArrowUpRight size={13} /></Link>
      </nav>
    </header>
  );
}
