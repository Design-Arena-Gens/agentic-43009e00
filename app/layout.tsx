import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "Stock Analyzer & Recommendation System",
  description: "Real-time quantitative insights for global equities.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className="bg-slate-950">
      <body className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950">
        {children}
      </body>
    </html>
  );
}
