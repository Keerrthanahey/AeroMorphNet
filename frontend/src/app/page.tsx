"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { BarChart3, Network, Cpu, Box } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusStrip } from "@/components/status-strip";
import { cn } from "@/lib/utils";

const stats = [
  { label: "PARSEC Params", value: 4, suffix: "", icon: Box },
  { label: "SMA Modes", value: 3, suffix: "", icon: Cpu },
  { label: "AI Surrogate", value: 1, suffix: "Active", icon: Network },
  { label: "Validation Levels", value: 7, suffix: "", icon: BarChart3 },
];

const features = [
  {
    title: "AeroMorphNet AI",
    description: "Modular PyTorch surrogate linking flight condition, SMA state, and PARSEC geometry to aerodynamic and structural outcomes.",
  },
  {
    title: "PSO Optimization",
    description: "Particle Swarm Optimization to maximise L/D while constraining stress, deformation, drag and actuation energy.",
  },
  {
    title: "PARSEC Geometry",
    description: "Parametric airfoil generation reusable across XFOIL, SU2, ANSYS and ML training.",
  },
  {
    title: "ANSYS Validation",
    description: "File-exchange contract for CFD/FEA with explicit provenance and 'NOT CONNECTED' fallbacks.",
  },
  {
    title: "Active Learning",
    description: "Uncertainty-guided candidate selection to run expensive ANSYS only on the most informative designs.",
  },
  {
    title: "Digital Twin",
    description: "React Three Fiber visualization of morphing, stress and performance with data-source transparency.",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <section className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden px-6 pt-24">
        <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(circle_at_top,_rgba(56,189,248,0.16),_transparent_55%)]" />
        <div className="absolute inset-0 -z-20 bg-[linear-gradient(180deg,_rgba(15,23,42,1)_0%,_rgba(2,6,23,1)_100%)]" />
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="mx-auto max-w-4xl px-6 text-center"
        >
          <p className="mb-6 text-xs uppercase tracking-[0.8em] text-slate-400">AeroMorphNet</p>
          <h1 className="mb-6 text-4xl font-semibold tracking-tight text-slate-50 sm:text-6xl md:text-7xl">
            THE WING THAT
            <br />
            LEARNS TO MORPH.
          </h1>
          <p className="mx-auto mb-10 max-w-2xl text-sm text-slate-300 sm:text-base">
            AI-driven Shape Memory Alloy optimization, validated through computational aerodynamics.
            Surrogate-assisted ANSYS loop with active learning and explicit data provenance.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <Link
              href="/ai-lab"
              className={cn(
                buttonVariants({ size: "lg" }),
                "border-cyan-400/60 bg-cyan-500/20 text-cyan-100 hover:bg-cyan-500/30",
              )}
            >
              Launch AI Lab
            </Link>
            <Link
              href="/research"
              className={cn(
                buttonVariants({ size: "lg", variant: "ghost" }),
                "border-white/10 text-slate-200 hover:bg-white/5",
              )}
            >
              Explore Research
            </Link>
          </div>
          <div className="mt-12 w-full max-w-3xl">
            <StatusStrip />
          </div>
        </motion.div>
      </section>

      <section className="mx-auto max-w-6xl px-6 pb-16">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {stats.map((stat) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 12 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4 }}
            >
              <Card className="border-white/5 bg-white/5 backdrop-blur">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-xs font-medium uppercase tracking-[0.4em] text-slate-400">
                    {stat.label}
                  </CardTitle>
                  <stat.icon className="h-4 w-4 text-cyan-300" />
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-semibold text-slate-50">
                    {stat.value}
                    <span className="ml-2 text-sm text-slate-400">{stat.suffix}</span>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-6 pb-24">
        <div className="mb-10 flex flex-col gap-4">
          <p className="text-xs uppercase tracking-[0.8em] text-slate-400">Domains</p>
          <h2 className="text-2xl font-semibold text-slate-50 sm:text-3xl">
            AI + Simulation Platform for Adaptive Wings
          </h2>
          <p className="max-w-3xl text-sm text-slate-300">
            Research-grade architecture linking PARSEC, SMA actuation, surrogate modelling, PSO, ANSYS CFD/FEA and digital twin — with strict data-source discipline (no fabricated results).
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((feature) => (
            <motion.div
              key={feature.title}
              whileHover={{ y: -4, rotateX: 2, rotateY: -2 }}
              transition={{ type: "spring", stiffness: 160, damping: 18 }}
              className="transform-gpu"
            >
              <Card className="h-full border-white/5 bg-white/5 backdrop-blur">
                <CardHeader>
                  <CardTitle className="text-base font-semibold text-slate-50">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-slate-300">{feature.description}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      <footer className="border-t border-white/5 bg-slate-950/80 py-8">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>© 2026 AeroMorphNet. Research platform under development.</p>
          <p>Tagline: “Intelligence for Adaptive Wings.”</p>
        </div>
      </footer>
    </main>
  );
}
