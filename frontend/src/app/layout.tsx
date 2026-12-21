import type { Metadata } from "next";
import "./globals.css";

import { SiteNav } from "@/components/site-nav";

export const metadata: Metadata = {
  title: {
    default: "AeroMorphNet — Intelligence for Adaptive Wings",
    template: "%s | AeroMorphNet",
  },
  description:
    "Explore adaptive airfoil geometry, shape memory alloy actuation, AI-assisted aerodynamic optimisation and simulation workflows with AeroMorphNet.",
  keywords: [
    "AeroMorphNet",
    "adaptive wings",
    "morphing airfoils",
    "shape memory alloys",
    "aerodynamic optimisation",
    "AI surrogate modelling",
    "computational aerodynamics",
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-slate-950 text-slate-100 antialiased">
        <SiteNav />
        {children}
      </body>
    </html>
  );
}
