import type { ReactNode } from "react";
import type { Metadata } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import "@/styles/globals.css";

// designed for Vietnamese diacritics (Hà Nội, Đà Nẵng) rather than patched with fallbacks
const font = Be_Vietnam_Pro({ subsets: ["latin", "vietnamese"], weight: ["400", "500", "600", "700"], variable: "--font-sans" });

export const metadata: Metadata = {
  title: "TravelGO - Weather Forecasting & AI Travel Advisory",
  description: "ML weather forecasts for Vietnamese locations with an AI travel advisory.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={font.variable}>
      <body>{children}</body>
    </html>
  );
}
