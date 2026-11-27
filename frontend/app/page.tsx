"use client";

import React from "react";
import Link from "next/link";

export default function Home() {
  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <section className="text-center py-12">
        <h2 className="text-4xl font-bold text-gray-800 mb-4">
          Plan Your Vietnam Adventure with Weather Intelligence
        </h2>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto mb-8">
          Get personalized travel advice based on real-time weather forecasts for over 60 Vietnamese destinations.
          From tropical beaches to mountain highlands, we help you make the best travel decisions.
        </p>
        <div className="flex gap-4 justify-center">
          <Link
            href="/trip-planner"
            className="bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 transition"
          >
            Plan Your Trip
          </Link>
          <Link
            href="/chat"
            className="bg-indigo-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-indigo-700 transition"
          >
            Chat with AI Assistant
          </Link>
        </div>
      </section>

      {/* Features Section */}
      <section className="grid md:grid-cols-3 gap-8">
        <div className="bg-white p-6 rounded-lg shadow-lg">
          <div className="text-3xl mb-3">🌤️</div>
          <h3 className="text-xl font-bold mb-2">Weather Forecasting</h3>
          <p className="text-gray-600">
            Accurate 7-day weather forecasts for any Vietnamese destination to help you prepare.
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-lg">
          <div className="text-3xl mb-3">🎒</div>
          <h3 className="text-xl font-bold mb-2">Smart Recommendations</h3>
          <p className="text-gray-600">
            AI-powered activity suggestions based on weather conditions and travel preferences.
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-lg">
          <div className="text-3xl mb-3">🛡️</div>
          <h3 className="text-xl font-bold mb-2">Safety Insights</h3>
          <p className="text-gray-600">
            Risk assessments and safety tips for every destination and weather scenario.
          </p>
        </div>
      </section>

      {/* Popular Destinations */}
      <section className="bg-white p-8 rounded-lg shadow-lg">
        <h3 className="text-2xl font-bold mb-6">Popular Destinations</h3>
        <div className="grid md:grid-cols-4 gap-4">
          {[
            { name: "Hà Nội", emoji: "🏙️", description: "Capital City" },
            { name: "Đà Nẵng", emoji: "🏖️", description: "Coastal Paradise" },
            { name: "Sa Pa", emoji: "⛰️", description: "Mountain Town" },
            { name: "TP. Hồ Chí Minh", emoji: "🌃", description: "Southern Hub" },
          ].map((dest) => (
            <div key={dest.name} className="border rounded-lg p-4 text-center hover:shadow-lg transition">
              <div className="text-4xl mb-2">{dest.emoji}</div>
              <h4 className="font-bold">{dest.name}</h4>
              <p className="text-sm text-gray-600">{dest.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-gradient-to-r from-blue-50 to-indigo-50 p-8 rounded-lg">
        <h3 className="text-2xl font-bold mb-6 text-center">How It Works</h3>
        <div className="grid md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="bg-blue-600 text-white rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-3 font-bold">1</div>
            <h4 className="font-bold mb-2">Choose Location</h4>
            <p className="text-sm text-gray-600">Select your Vietnamese destination</p>
          </div>
          <div className="text-center">
            <div className="bg-blue-600 text-white rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-3 font-bold">2</div>
            <h4 className="font-bold mb-2">Pick Dates</h4>
            <p className="text-sm text-gray-600">Specify your travel dates</p>
          </div>
          <div className="text-center">
            <div className="bg-blue-600 text-white rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-3 font-bold">3</div>
            <h4 className="font-bold mb-2">Get Forecast</h4>
            <p className="text-sm text-gray-600">See detailed weather prediction</p>
          </div>
          <div className="text-center">
            <div className="bg-blue-600 text-white rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-3 font-bold">4</div>
            <h4 className="font-bold mb-2">Plan Activities</h4>
            <p className="text-sm text-gray-600">Get recommendations & safety tips</p>
          </div>
        </div>
      </section>
    </div>
  );
}
