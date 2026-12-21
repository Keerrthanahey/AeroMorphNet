import type { Metadata } from "next";
import "./globals.css";

import { SiteNav } from "@/components/site-nav";

export const metadata: Metadata = {
  title: "AeroMorphNet",
  description: "AI-driven aerodynamic and SMA morphing optimization network. Surrogate-assisted ANSYS loop with active learning.",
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
