"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

type VisualKind = "airfoil" | "sma" | "design-space";

function Airfoil() {
  const shape = useMemo(() => {
    const profile = new THREE.Shape();
    const thickness = 0.12;
    const points: Array<[number, number]> = [];
    for (let i = 0; i <= 64; i++) {
      const x = 1 - i / 64;
      const y = 5 * thickness * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4);
      points.push([x * 2.8 - 1.4, y * 2.5]);
    }
    for (let i = 0; i <= 64; i++) {
      const x = i / 64;
      const y = 5 * thickness * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4);
      points.push([x * 2.8 - 1.4, -y * 2.5]);
    }
    profile.moveTo(points[0][0], points[0][1]);
    for (const [x, y] of points.slice(1)) profile.lineTo(x, y);
    profile.closePath();
    return profile;
  }, []);
  const streamlines = useMemo(() => Array.from({ length: 9 }, (_, i) => {
    const y = (i - 4) * 0.23;
    return new THREE.CatmullRomCurve3(Array.from({ length: 9 }, (_, j) => {
      const x = (j - 4) * 0.47;
      const influence = Math.exp(-x * x * 0.7) * (y >= 0 ? 1 : -1) * 0.18;
      return new THREE.Vector3(x, y + influence, -0.12);
    }));
  }), []);
  return (
    <group>
      <mesh>
        <extrudeGeometry args={[shape, { depth: 0.14, bevelEnabled: true, bevelSegments: 2, steps: 1, bevelSize: 0.025, bevelThickness: 0.025 }]} />
        <meshStandardMaterial color="#9abdd0" metalness={0.72} roughness={0.28} />
      </mesh>
      {streamlines.map((curve, i) => <mesh key={i}><tubeGeometry args={[curve, 36, 0.008, 5, false]} /><meshBasicMaterial color={i === 4 ? "#72dcff" : "#378eb6"} transparent opacity={i === 4 ? 0.82 : 0.43} /></mesh>)}
    </group>
  );
}

function SMAConcept() {
  const coil = useMemo(() => {
    const points: THREE.Vector3[] = [];
    for (let i = 0; i <= 220; i++) {
      const t = i / 220;
      const angle = t * Math.PI * 18;
      points.push(new THREE.Vector3(Math.cos(angle) * 0.48, (t - 0.5) * 2.7, Math.sin(angle) * 0.48));
    }
    return new THREE.CatmullRomCurve3(points);
  }, []);
  return (
    <group rotation={[0.15, 0, -0.16]}>
      <mesh><tubeGeometry args={[coil, 240, 0.045, 8, false]} /><meshStandardMaterial color="#a3d9ed" metalness={0.8} roughness={0.2} emissive="#0b3448" emissiveIntensity={0.4} /></mesh>
      <mesh position={[0, 0, -0.65]}><cylinderGeometry args={[0.1, 0.1, 3.25, 16]} /><meshStandardMaterial color="#29485a" metalness={0.7} roughness={0.32} /></mesh>
      <mesh position={[0, -1.76, 0]}><torusGeometry args={[0.58, 0.035, 8, 44]} /><meshBasicMaterial color="#53d5ff" transparent opacity={0.8} /></mesh>
      <mesh position={[0, 1.76, 0]}><torusGeometry args={[0.58, 0.035, 8, 44]} /><meshBasicMaterial color="#53d5ff" transparent opacity={0.8} /></mesh>
    </group>
  );
}

function DesignSpace() {
  const points = useMemo(() => Array.from({ length: 64 }, (_, i) => {
    const row = Math.floor(i / 8);
    const col = i % 8;
    return new THREE.Vector3((col - 3.5) * 0.38, (row - 3.5) * 0.38, Math.sin(col * 0.72) * Math.cos(row * 0.5) * 0.38);
  }), []);
  return (
    <group>
      {points.map((p, i) => <mesh key={i} position={p}><sphereGeometry args={[i === 35 ? 0.07 : 0.035, 10, 10]} /><meshBasicMaterial color={i === 35 ? "#dcf7ff" : "#3a9cc5"} transparent opacity={i === 35 ? 0.95 : 0.52} /></mesh>)}
      <mesh position={[0, -0.9, -0.75]} rotation={[-0.22, 0, 0]}><planeGeometry args={[3.5, 3.5, 10, 10]} /><meshBasicMaterial color="#2a6a89" wireframe transparent opacity={0.18} /></mesh>
    </group>
  );
}

function Scene({ kind, reducedMotion }: { kind: VisualKind; reducedMotion: boolean }) {
  const group = useRef<THREE.Group>(null);
  useFrame((_, delta) => {
    if (!group.current || reducedMotion) return;
    group.current.rotation.y = Math.sin(performance.now() * 0.00028) * 0.13;
    group.current.position.y = Math.sin(performance.now() * 0.00055) * 0.045;
    void delta;
  });
  return (
    <>
      <ambientLight intensity={0.62} color="#91b9d0" />
      <directionalLight position={[-3, 4, 5]} intensity={2.1} color="#e5f5ff" />
      <pointLight position={[3, -1, 3]} intensity={18} distance={12} color="#3ab7ec" />
      <group ref={group}>
        {kind === "airfoil" ? <Airfoil /> : kind === "sma" ? <SMAConcept /> : <DesignSpace />}
      </group>
    </>
  );
}

export function EngineeringVisual({ kind, label }: { kind: VisualKind; label: string }) {
  const host = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);
  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    const onMotion = () => setReducedMotion(media.matches);
    onMotion();
    media.addEventListener("change", onMotion);
    const observer = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting), { threshold: 0.05 });
    if (host.current) observer.observe(host.current);
    return () => { media.removeEventListener("change", onMotion); observer.disconnect(); };
  }, []);

  return (
    <div ref={host} className="engineering-visual" role="img" aria-label={label}>
      {visible && <Canvas frameloop={reducedMotion ? "demand" : "always"} dpr={[1, 1.35]} camera={{ position: [0, 0, 5.6], fov: 42 }} gl={{ alpha: true, antialias: true, powerPreference: "low-power" }} fallback={<span>{label}</span>}>
        <Scene kind={kind} reducedMotion={reducedMotion} />
      </Canvas>}
      <span className="visual-label">{label}</span>
    </div>
  );
}
