import type { Metadata } from "next";
import "./globals.css";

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
      <body className="antialiased">{children}</body>
    </html>
  );
}
