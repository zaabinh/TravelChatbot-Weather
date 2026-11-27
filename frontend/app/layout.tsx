import React, { ReactNode } from "react";
import type { Metadata } from "next";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "Weather-Aware Travel Planner",
  description: "Plan your Vietnam trip with real-time weather forecasts and personalized advice",
};

export default function RootLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <header className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-lg">
          <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
            <h1 className="text-2xl font-bold">🌍 Vietnam Travel Planner</h1>
            <ul className="flex gap-6">
              <li><a href="/" className="hover:text-blue-200 transition">Home</a></li>
              <li><a href="/trip-planner" className="hover:text-blue-200 transition">Plan Trip</a></li>
              <li><a href="/chat" className="hover:text-blue-200 transition">Chat Assistant</a></li>
            </ul>
          </nav>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>

        <footer className="bg-gray-800 text-white text-center py-6 mt-12">
          <p>&copy; 2024 Vietnam Travel Planner | Weather-Aware Journey Planning</p>
        </footer>
      </body>
    </html>
  );
}
