"use client";

import Link from "next/link";
import dynamic from "next/dynamic";
import { motion, useScroll, useTransform } from "framer-motion";
import {
  Activity, ArrowDown, ArrowRight, ArrowUpRight, Atom, Box, Cpu,
  Gauge, Layers3, Orbit, Plane, Sparkles, Waves, Wind, Zap,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";

const Aircraft3D = dynamic(() => import("@/components/aircraft-3d"), {
  ssr: false,
  loading: () => <img src="/aero-noir-aircraft.png" alt="Aircraft climbing through dark clouds" className="aero-model-poster" />,
});
import { EngineeringVisual } from "@/components/engineering-visual";

const stats = [
  { value: "01", label: "Adaptive airfoil system" },
  { value: "03", label: "SMA actuation modes" },
  { value: "AI", label: "Surrogate-assisted design" },
  { value: "CFD / FEA", label: "Validation workflow" },
];

const capabilities = [
  { n: "01", icon: Layers3, title: "PARSEC geometry", text: "Generate parameterised airfoil profiles with a consistent geometry contract for analysis, optimisation and downstream simulation.", href: "/airfoil", tag: "GEOMETRY ENGINE" },
  { n: "02", icon: Atom, title: "Shape memory alloys", text: "Explore temperature-driven actuation states and the mechanics behind adaptive wing morphing.", href: "/sma", tag: "SMART MATERIALS" },
  { n: "03", icon: Cpu, title: "AI surrogate modelling", text: "Connect flight conditions, geometry and material states to fast aerodynamic and structural predictions.", href: "/ai-lab", tag: "MACHINE LEARNING" },
  { n: "04", icon: Zap, title: "Swarm optimisation", text: "Search design spaces with particle-swarm optimisation while respecting engineering constraints.", href: "/optimization", tag: "DESIGN EXPLORATION" },
  { n: "05", icon: Activity, title: "CFD & structural validation", text: "Prepare simulation workflows and preserve the distinction between computed, imported and unavailable results.", href: "/ansys", tag: "ENGINEERING VALIDATION" },
  { n: "06", icon: Orbit, title: "Digital twin", text: "Bring morphing configurations and performance signals together in an interactive engineering view.", href: "/digital-twin", tag: "VISUAL INTELLIGENCE" },
];

const steps = [
  ["01", "Define the wing", "Build a parametric airfoil using PARSEC design variables."],
  ["02", "Set the morphing state", "Specify SMA configuration and flight conditions."],
  ["03", "Predict & optimise", "Use the surrogate model to explore promising candidates."],
  ["04", "Validate the design", "Compare predictions with available CFD and FEA evidence."],
];

export default function HomePage() {
  const heroRef = useRef<HTMLElement>(null);
  const { scrollYProgress } = useScroll({ target: heroRef, offset: ["start start", "end start"] });
  const heroY = useTransform(scrollYProgress, [0, 1], [0, 130]);
  const heroOpacity = useTransform(scrollYProgress, [0, 0.82], [1, 0.25]);
  const stageLabels = ["FRONT THREE-QUARTER", "SIDE PROFILE", "ELEVATED VIEW", "COCKPIT DETAIL", "ENGINE / REAR"];
  const [stage, setStage] = useState(0);
  const transitionLock = useRef(false);
  const touchStart = useRef<number | null>(null);
  const changeStage = (direction: number) => {
    if (transitionLock.current) return;
    const next = Math.max(0, Math.min(4, stage + direction));
    if (next === stage) return;
    transitionLock.current = true;
    setStage(next);
    window.setTimeout(() => { transitionLock.current = false; }, 2400);
  };
  useEffect(() => {
    const hero = heroRef.current;
    if (!hero) return;
    const wheel = (event: WheelEvent) => {
      const direction = Math.sign(event.deltaY);
      if ((direction > 0 && stage < 4) || (direction < 0 && stage > 0) || transitionLock.current) {
        event.preventDefault();
        if (!transitionLock.current) changeStage(direction);
      }
    };
    hero.addEventListener("wheel", wheel, { passive: false });
    return () => hero.removeEventListener("wheel", wheel);
  }, [stage]);

  return (
    <main className="aero-home overflow-hidden">
      <section ref={heroRef} tabIndex={0} onKeyDown={(event) => { if (event.key === "ArrowDown" || event.key === "PageDown") { event.preventDefault(); changeStage(1); } if (event.key === "ArrowUp" || event.key === "PageUp") { event.preventDefault(); changeStage(-1); } }} onTouchStart={(event) => { touchStart.current = event.touches[0]?.clientY ?? null; }} onTouchEnd={(event) => { if (touchStart.current === null) return; const delta = touchStart.current - (event.changedTouches[0]?.clientY ?? touchStart.current); if (Math.abs(delta) > 45) changeStage(Math.sign(delta)); touchStart.current = null; }} className={`aero-hero relative flex min-h-[100svh] items-center px-6 pb-20 pt-32 sm:px-10 lg:px-16 hero-stage-${stage}`}>
        <div className="hero-grid absolute inset-0" />
        <div className="hero-orbit hero-orbit-one" /><div className="hero-orbit hero-orbit-two" />
        <div className="hero-noise absolute inset-0" />
        <motion.div style={{ y: heroY, opacity: heroOpacity }} className="relative z-10 mx-auto grid w-full max-w-[1440px] items-center gap-12 lg:grid-cols-[.92fr_1.08fr]">
          <div className="hero-copy max-w-2xl">
            <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .7 }} className="mb-8 inline-flex items-center gap-3 rounded-full border border-cyan-300/20 bg-cyan-300/[0.06] px-4 py-2 text-[10px] font-semibold uppercase tracking-[.28em] text-cyan-200">
              <span className="live-dot" /> Adaptive aerospace intelligence
            </motion.div>
            <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: .2 }} className="mb-4 text-[11px] uppercase tracking-[.48em] text-slate-400">Research / Engineering / AI</motion.p>
            <motion.h1 initial={{ opacity: 0, y: 28 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .85, delay: .12 }} className="aero-display text-[clamp(3.4rem,8vw,7.8rem)] leading-[.88] tracking-[-.075em] text-white">
              WINGS THAT
              <span className="block text-gradient">THINK.</span>
              <span className="block text-outline">WINGS THAT</span>
              <span className="block text-gradient">MORPH.</span>
            </motion.h1>
            <motion.p initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: .42, duration: .7 }} className="mt-8 max-w-xl text-sm leading-7 text-slate-300 sm:text-base">
              An AI-assisted engineering environment exploring adaptive airfoils, shape memory alloy actuation and intelligent aerodynamic optimisation.
            </motion.p>
            <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: .58 }} className="mt-9 flex flex-wrap items-center gap-4">
              <Link href="/ai-lab" className="aero-primary group">Enter AI Lab <ArrowUpRight size={16} className="transition-transform group-hover:translate-x-1 group-hover:-translate-y-1" /></Link>
              <Link href="/research" className="aero-secondary">Explore the research <ArrowRight size={15} /></Link>
              <button type="button" onClick={() => changeStage(1)} className="aero-secondary">Explore the aircraft <ArrowDown size={14} /></button>
            </motion.div>
            <div className="mt-14 flex items-center gap-4 text-[10px] uppercase tracking-[.28em] text-slate-500">
              <span className="h-px w-12 bg-cyan-400/60" /> Scroll to explore <ArrowDown size={13} className="animate-bounce text-cyan-300" />
            </div>
          </div>

          <div className="aircraft-stage aero-noir-stage relative mx-auto w-full max-w-[760px]">
            <Aircraft3D stage={stage} className="aero-model-layer" />
            <div className="aero-noir-shade" />
            <div className="stage-topline"><span>AMN / FLIGHT STUDY 001</span><span>3D MODEL / CAMERA STUDY</span></div>
            <div className="stage-coordinate camera-caption"><span>CAMERA SEQUENCE / 0{stage + 1}</span><b>{stageLabels[stage]}</b></div>
            <div className="stage-crosshair crosshair-a">+</div><div className="stage-crosshair crosshair-b">+</div>
            <div className="stage-sequence" aria-label="Aircraft camera stages">{stageLabels.map((label, index) => <button key={label} aria-label={`Show ${label.toLowerCase()}`} aria-current={stage === index ? "step" : undefined} onClick={() => { if (stage !== index && !transitionLock.current) { setStage(index); transitionLock.current = true; window.setTimeout(() => { transitionLock.current = false; }, 2400); } }} className={`stage-step ${stage === index ? "stage-step-active" : ""}`}><i />{label}</button>)}</div>
            <div className="stage-footer"><span>SCROLL / SWIPE / ARROW KEYS</span><span>0{stage + 1} — 05</span></div>
          </div>
        </motion.div>
        <div className="hero-bottom absolute inset-x-6 bottom-0 flex items-center justify-between border-t border-white/10 py-5 text-[9px] uppercase tracking-[.3em] text-slate-500 sm:inset-x-10 lg:inset-x-16">
          <span>Intelligence for adaptive wings</span><span className="hidden sm:block">Computational design · Material intelligence · Aerodynamics</span><span>EST. 2026</span>
        </div>
      </section>

      <section className="stats-band border-y border-white/[0.07] px-6 py-9 sm:px-10 lg:px-16">
        <div className="mx-auto grid max-w-[1440px] grid-cols-2 gap-8 lg:grid-cols-4">
          {stats.map((s, i) => <motion.div key={s.label} initial={{ opacity: 0, y: 18 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: .5 }} transition={{ delay: i * .08 }} className="stat-cell">
            <div className="mb-2 text-3xl font-light tracking-tight text-white sm:text-4xl">{s.value}</div><div className="text-[9px] uppercase tracking-[.22em] text-slate-500">{s.label}</div>
          </motion.div>)}
        </div>
      </section>

      <section className="cinematic-stories px-6 py-20 sm:px-10 lg:px-16">
        <div className="mx-auto max-w-[1440px]">
          <div className="mb-16 flex flex-wrap items-end justify-between gap-8">
            <div><p className="section-kicker"><span>01</span> / A WING IN MOTION</p><h2 className="aero-heading mt-5">Flight adapts.<br /><span className="text-gradient">So should wings.</span></h2></div>
            <p className="max-w-lg text-sm leading-8 text-slate-400">AeroMorphNet brings geometry, responsive materials and computational exploration together to study how an adaptive wing could respond across its operating envelope.</p>
          </div>
          <motion.article className="story-panel grid gap-8 lg:grid-cols-[.82fr_1.18fr] lg:items-center" initial={{ opacity: 0, y: 28 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: .2 }}>
            <div className="story-copy"><p className="story-index">01 / SHAPE THE FLOW</p><h3>One profile.<br /><span className="text-gradient">Many conditions.</span></h3><p>Explore parameterised airfoil geometry and the airflow ideas that motivate adaptive profiles. This illustrative visual introduces the concept; it is not a CFD result.</p><Link href="/airfoil" className="story-link">Explore airfoil geometry <ArrowUpRight size={15} /></Link></div>
            <EngineeringVisual kind="airfoil" label="Illustrative 3D airfoil with conceptual airflow lines" />
          </motion.article>
          <motion.article className="story-panel story-panel-reverse mt-8 grid gap-8 lg:grid-cols-[1.18fr_.82fr] lg:items-center" initial={{ opacity: 0, y: 28 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: .2 }}>
            <EngineeringVisual kind="sma" label="Conceptual 3D shape-memory alloy actuator coil" />
            <div className="story-copy"><p className="story-index">02 / MATERIALS THAT RESPOND</p><h3>Turn material<br /><span className="text-gradient">into motion.</span></h3><p>Shape-memory alloys offer a route to compact actuation. Explore their role in morphing concepts and compare material states in the dedicated workspace.</p><Link href="/sma" className="story-link">Explore SMA actuation <ArrowUpRight size={15} /></Link></div>
          </motion.article>
          <motion.article className="story-panel mt-8 grid gap-8 lg:grid-cols-[.82fr_1.18fr] lg:items-center" initial={{ opacity: 0, y: 28 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: .2 }}>
            <div className="story-copy"><p className="story-index">03 / SEARCH THE POSSIBLE</p><h3>Intelligence<br /><span className="text-gradient">behind each design.</span></h3><p>Connect flight conditions, geometry and actuation settings to explore candidate designs. Predictions and validated simulation evidence stay clearly distinguishable.</p><Link href="/optimization" className="story-link">Explore design optimisation <ArrowUpRight size={15} /></Link></div>
            <EngineeringVisual kind="design-space" label="Illustrative 3D design-space point cloud, not measured data" />
          </motion.article>
        </div>
      </section>

      <section id="platform" className="aero-section px-6 py-28 sm:px-10 lg:px-16">
        <div className="mx-auto max-w-[1440px]">
          <motion.div initial={{ opacity: 0, y: 25 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="mb-16 grid gap-8 lg:grid-cols-[.8fr_1.2fr] lg:items-end">
            <div><p className="section-kicker"><span>01</span> / THE PLATFORM</p><h2 className="aero-heading mt-5">Engineering the<br /><span className="text-gradient">next wing.</span></h2></div>
            <p className="max-w-2xl text-sm leading-8 text-slate-400 lg:justify-self-end">A connected workflow for investigating how an aircraft wing can adapt its shape to changing operating conditions. From parametric geometry to material actuation, machine learning and simulation-led validation.</p>
          </motion.div>
          <div className="capability-grid grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {capabilities.map((item, i) => <motion.div key={item.n} initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: .2 }} transition={{ duration: .55, delay: (i % 3) * .08 }} whileHover={{ y: -7 }} onPointerMove={(event) => { const box = event.currentTarget.getBoundingClientRect(); const px = (event.clientX - box.left) / box.width; const py = (event.clientY - box.top) / box.height; event.currentTarget.style.setProperty("--mx", `${px * 100}%`); event.currentTarget.style.setProperty("--my", `${py * 100}%`); event.currentTarget.style.setProperty("--rx", `${(0.5 - py) * 3}deg`); event.currentTarget.style.setProperty("--ry", `${(px - 0.5) * 4}deg`); }} onPointerLeave={(event) => { event.currentTarget.style.setProperty("--rx", "0deg"); event.currentTarget.style.setProperty("--ry", "0deg"); }} className="capability-card group">
              <div className="mb-12 flex items-start justify-between"><span className="text-[10px] tracking-[.25em] text-cyan-300/70">{item.n} / 06</span><item.icon size={23} strokeWidth={1.25} className="text-cyan-300 transition-transform duration-500 group-hover:rotate-12 group-hover:scale-110" /></div>
              <p className="mb-3 text-[9px] tracking-[.25em] text-slate-500">{item.tag}</p><h3 className="mb-4 text-xl font-medium tracking-tight text-white">{item.title}</h3><p className="min-h-[76px] text-sm leading-7 text-slate-400">{item.text}</p>
              <Link href={item.href} className="mt-7 inline-flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[.2em] text-cyan-200">Explore module <ArrowUpRight size={14} className="transition-transform group-hover:translate-x-1 group-hover:-translate-y-1" /></Link>
              <div className="card-corner" />
            </motion.div>)}
          </div>
        </div>
      </section>

      <section className="workflow-section relative overflow-hidden px-6 py-28 sm:px-10 lg:px-16">
        <div className="workflow-glow" />
        <div className="relative z-10 mx-auto max-w-[1440px]">
          <div className="mb-16"><p className="section-kicker"><span>02</span> / ENGINEERING WORKFLOW</p><h2 className="aero-heading mt-5">From geometry<br />to <span className="text-gradient">flight insight.</span></h2></div>
          <div className="workflow-line hidden lg:block" />
          <div className="grid gap-10 md:grid-cols-2 lg:grid-cols-4">
            {steps.map(([n, title, body], i) => <motion.div key={n} initial={{ opacity: 0, y: 25 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * .1 }} className="workflow-step">
              <div className="workflow-number">{n}</div><h3 className="mb-3 mt-7 text-lg text-white">{title}</h3><p className="max-w-xs text-sm leading-7 text-slate-400">{body}</p>
            </motion.div>)}
          </div>
          <div className="mt-20 grid gap-5 rounded-2xl border border-cyan-200/10 bg-[#071a2c]/70 p-7 sm:grid-cols-[1fr_auto] sm:items-center sm:p-10">
            <div><p className="mb-3 text-[9px] uppercase tracking-[.3em] text-cyan-300">Explore the workspace</p><h3 className="text-2xl font-light tracking-tight text-white sm:text-3xl">Turn an aerodynamic question into an engineering workflow.</h3></div>
            <Link href="/research" className="aero-primary w-fit">View research <ArrowUpRight size={16} /></Link>
          </div>
        </div>
      </section>

      <section className="px-6 py-24 sm:px-10 lg:px-16">
        <div className="mx-auto grid max-w-[1440px] gap-12 border-b border-white/10 pb-24 lg:grid-cols-[1fr_.8fr] lg:items-center">
          <div><p className="section-kicker"><span>03</span> / BUILT FOR DISCOVERY</p><h2 className="aero-heading mt-5">A smarter way<br />to <span className="text-gradient">explore flight.</span></h2><p className="mt-7 max-w-xl text-sm leading-8 text-slate-400">AeroMorphNet brings computational tools into one research environment. Every module is designed to make the design process clearer, more connected and easier to investigate.</p><Link href="/ai-lab" className="aero-primary mt-9 inline-flex">Launch workspace <ArrowUpRight size={16} /></Link></div>
          <div className="closing-visual relative flex min-h-[340px] items-center justify-center overflow-hidden rounded-2xl border border-cyan-200/10 bg-[#06182a]">
            <div className="closing-rings" /><div className="closing-scan" /><div className="relative z-10 text-center"><Wind size={42} strokeWidth={1} className="mx-auto mb-5 text-cyan-300" /><div className="text-[10px] tracking-[.35em] text-cyan-200">AEROMORPHNET</div><div className="mt-3 text-2xl font-light text-white">Intelligence in motion.</div></div>
            <span className="absolute bottom-5 left-5 text-[8px] tracking-[.25em] text-slate-600">SYSTEM / AMN-001</span><span className="absolute right-5 top-5 text-[8px] tracking-[.25em] text-slate-600">ADAPTIVE FLIGHT</span>
          </div>
        </div>
      </section>

      <footer className="px-6 pb-10 sm:px-10 lg:px-16">
        <div className="mx-auto flex max-w-[1440px] flex-col gap-6 border-t border-white/[0.07] pt-8 sm:flex-row sm:items-center sm:justify-between">
          <Link href="/" className="flex items-center gap-3 text-xs font-semibold tracking-[.3em] text-slate-300"><Plane size={17} className="text-cyan-300" /> AEROMORPHNET</Link>
          <p className="text-[10px] tracking-[.12em] text-slate-600">AI-assisted adaptive aerodynamics research platform · 2026</p>
          <Link href="/research" className="inline-flex items-center gap-2 text-[10px] uppercase tracking-[.2em] text-cyan-300">Research overview <ArrowUpRight size={13} /></Link>
        </div>
      </footer>
    </main>
  );
}
