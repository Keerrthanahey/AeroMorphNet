"use client";

import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { CameraControls, Cloud, Environment, Lightformer, useGLTF } from "@react-three/drei";
import type CameraControlsImpl from "camera-controls";
import * as THREE from "three";

const MODEL_URL = "/aeromorphnet-private-jet.glb";

function Jet({ stage, reducedMotion }: { stage: number; reducedMotion: boolean }) {
  const { scene } = useGLTF(MODEL_URL);
  const controls = useRef<CameraControlsImpl>(null);
  const plane = useRef<THREE.Group>(null);
  const axis = useMemo(() => {
    const bounds = new THREE.Box3().setFromObject(scene);
    const size = bounds.getSize(new THREE.Vector3());
    const center = bounds.getCenter(new THREE.Vector3());
    const scale = 3.8 / Math.max(size.x, size.y, size.z);
    const model = scene.clone(true);
    model.scale.setScalar(scale);
    model.position.set(-center.x * scale, -center.y * scale, -center.z * scale);
    return {
      model,
      forward: size.x >= size.z ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1),
    };
  }, [scene]);

  useEffect(() => {
    const camera = controls.current;
    if (!camera) return;
    const forward = axis.forward;
    const side = new THREE.Vector3(-forward.z, 0, forward.x);
    const views = [
      { direction: forward.clone().multiplyScalar(1.1).addScaledVector(side, 0.92).add(new THREE.Vector3(0, 0.8, 0)), target: forward.clone().multiplyScalar(-0.62).addScaledVector(side, 0.78) },
      { direction: side.clone().multiplyScalar(1.9).add(new THREE.Vector3(0, 0.42, 0)), target: forward.clone().multiplyScalar(-0.85) },
      { direction: forward.clone().multiplyScalar(1.05).addScaledVector(side, 0.95).add(new THREE.Vector3(0, 1.9, 0)), target: forward.clone().multiplyScalar(-0.52).add(new THREE.Vector3(0, 0.08, 0)) },
      { direction: forward.clone().multiplyScalar(1.45).addScaledVector(side, 0.35).add(new THREE.Vector3(0, 0.38, 0)), target: forward.clone().multiplyScalar(0.72).add(new THREE.Vector3(0, 0.18, 0)) },
      { direction: forward.clone().multiplyScalar(-1.18).addScaledVector(side, 0.9).add(new THREE.Vector3(0, 0.7, 0)), target: forward.clone().multiplyScalar(0.48).addScaledVector(side, -0.55) },
    ];
    const view = views[stage];
    const distance = [8.1, 8.3, 8.3, 4.7, 8.1][stage];
    const position = view.target.clone().add(view.direction.clone().normalize().multiplyScalar(distance));
    camera.smoothTime = reducedMotion ? 0 : 2.25;
    void camera.setLookAt(position.x, position.y, position.z, view.target.x, view.target.y, view.target.z, !reducedMotion);
  }, [axis, stage, reducedMotion]);

  useFrame(() => {
    if (plane.current && !reducedMotion) {
      plane.current.position.y = Math.sin(performance.now() * 0.0007) * 0.012;
    }
  });

  return (
    <>
      <group ref={plane}><primitive object={axis.model} /></group>
      <CameraControls ref={controls} makeDefault enabled={false} minDistance={2.4} maxDistance={10} dollyToCursor={false} />
    </>
  );
}

function PointerRimLight() {
  const light = useRef<THREE.PointLight>(null);
  useFrame(({ pointer }) => {
    if (light.current) light.current.position.set(pointer.x * 2.3, 1.8 + pointer.y * 1.5, 2.4);
  });
  return <pointLight ref={light} position={[0, 1.8, 2.4]} intensity={30} distance={14} color="#72cfff" />;
}

function DriftCloud({ position, reducedMotion }: { position: [number, number, number]; reducedMotion: boolean }) {
  const ref = useRef<THREE.Group>(null);
  useFrame((_, delta) => {
    if (!ref.current || reducedMotion) return;
    ref.current.position.z += delta * 0.18;
    if (ref.current.position.z > 5) ref.current.position.z = -8;
  });
  return <Cloud ref={ref} position={position} scale={2.2} bounds={[6, 1.7, 1]} volume={12} segments={10} speed={reducedMotion ? 0 : 0.025} opacity={0.12} color="#718ca3" />;
}

function ParticleField({ reducedMotion }: { reducedMotion: boolean }) {
  const points = useRef<THREE.Points>(null);
  const links = useRef<THREE.LineSegments>(null);
  const geometries = useMemo(() => {
    const count = 96;
    const base = new Float32Array(count * 3);
    const positions = new Float32Array(count * 3);
    let seed = 28;
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    for (let i = 0; i < count; i++) {
      base[i * 3] = (rand() - 0.5) * 11;
      base[i * 3 + 1] = (rand() - 0.5) * 6.5;
      base[i * 3 + 2] = -3.5 + rand() * 3;
    }
    positions.set(base);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geo.userData.base = base;
    const pairs: number[] = [];
    for (let a = 0; a < count; a++) for (let b = a + 1; b < count; b++) {
      const dx = base[a * 3] - base[b * 3];
      const dy = base[a * 3 + 1] - base[b * 3 + 1];
      if (dx * dx + dy * dy < 2.25) pairs.push(a, b);
    }
    const linkGeo = new THREE.BufferGeometry();
    linkGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pairs.length * 3), 3));
    linkGeo.userData.pairs = new Uint16Array(pairs);
    return { points: geo, links: linkGeo };
  }, []);
  useFrame(({ pointer }) => {
    if (!points.current || reducedMotion) return;
    const attr = geometries.points.attributes.position as THREE.BufferAttribute;
    const lineAttr = geometries.links.attributes.position as THREE.BufferAttribute;
    const pairs = geometries.links.userData.pairs as Uint16Array;
    const base = geometries.points.userData.base as Float32Array;
    for (let i = 0; i < base.length / 3; i++) {
      const x = base[i * 3];
      const y = base[i * 3 + 1];
      const dx = x - pointer.x * 5;
      const dy = y - pointer.y * 3;
      const distance = Math.hypot(dx, dy);
      const repel = distance < 1.15 ? (1.15 - distance) * 0.18 : 0;
      attr.setXYZ(i, x + Math.sin(performance.now() * 0.0005 + i) * 0.035 + dx * repel, y + dy * repel, base[i * 3 + 2]);
    }
    attr.needsUpdate = true;
    for (let i = 0; i < pairs.length; i++) lineAttr.setXYZ(i, attr.getX(pairs[i]), attr.getY(pairs[i]), attr.getZ(pairs[i]));
    lineAttr.needsUpdate = true;
  });
  return <>
    <lineSegments ref={links} geometry={geometries.links}><lineBasicMaterial color="#46b9e7" transparent opacity={0.11} depthWrite={false} /></lineSegments>
    <points ref={points} geometry={geometries.points}><pointsMaterial color="#56cfff" size={0.026} transparent opacity={0.5} depthWrite={false} /></points>
  </>;
}

export default function Aircraft3D({ stage, className = "" }: { stage: number; className?: string }) {
  const host = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(true);
  const [reducedMotion, setReducedMotion] = useState(false);
  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReducedMotion(media.matches);
    update();
    media.addEventListener("change", update);
    const observer = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting), { threshold: 0.01 });
    if (host.current) observer.observe(host.current);
    return () => { media.removeEventListener("change", update); observer.disconnect(); };
  }, []);

  return (
    <div ref={host} className={`aircraft-canvas ${className}`} role="img" aria-label="Interactive three-dimensional private jet in a dark cloud environment">
      <Canvas fallback={<img src="/aero-noir-aircraft.png" alt="Aircraft climbing through dark clouds" className="aero-model-poster" />} frameloop={visible ? "always" : "demand"} dpr={[1, 1.5]} camera={{ position: [4.2, 1.7, 4.5], fov: 38, near: 0.1, far: 80 }} gl={{ alpha: true, antialias: true, powerPreference: "high-performance" }}>
        <ambientLight intensity={0.62} color="#9abbd2" />
        <directionalLight position={[-4, 5, 4]} intensity={2.2} color="#e5f3ff" />
        <PointerRimLight />
        <Suspense fallback={null}>
          <Jet stage={stage} reducedMotion={reducedMotion} />
          <Environment resolution={128}>
            <Lightformer form="rect" intensity={2.2} position={[0, 4, -4]} scale={[8, 3, 1]} color="#dcefff" />
            <Lightformer form="rect" intensity={1.5} position={[-5, 1, 2]} scale={[2, 7, 1]} color="#4dbdff" />
            <Lightformer form="rect" intensity={1.2} position={[5, 2, -1]} scale={[2, 6, 1]} color="#8baec5" />
          </Environment>
          <DriftCloud position={[-3.5, 1.3, -5]} reducedMotion={reducedMotion} />
          <DriftCloud position={[3.8, -1, -7]} reducedMotion={reducedMotion} />
          <DriftCloud position={[0, 2.8, -11]} reducedMotion={reducedMotion} />
          <ParticleField reducedMotion={reducedMotion} />
        </Suspense>
      </Canvas>
    </div>
  );
}
