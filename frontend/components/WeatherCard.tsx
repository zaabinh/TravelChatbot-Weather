/**
 * WeatherCard Component
 * Displays weather forecast for a location
 */

"use client";

import React from "react";
import { WeatherData } from "@/types";

interface WeatherCardProps {
  weather: WeatherData;
}

const CONDITION_EMOJI: Record<string, string> = {
  sunny: "☀️",
  cloudy: "☁️",
  rainy: "🌧️",
  stormy: "⛈️",
};

const CONDITION_COLOR: Record<string, string> = {
  sunny: "bg-yellow-50 border-yellow-200",
  cloudy: "bg-gray-50 border-gray-200",
  rainy: "bg-blue-50 border-blue-200",
  stormy: "bg-red-50 border-red-200",
};

export function WeatherCard({ weather }: WeatherCardProps) {
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", {
      weekday: "long",
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  return (
    <div className={`rounded-lg border-2 p-6 space-y-4 ${CONDITION_COLOR[weather.condition]}`}>
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h3 className="text-2xl font-bold text-gray-800">{weather.location.name}</h3>
          <p className="text-sm text-gray-600">{formatDate(weather.date)}</p>
        </div>
        <div className="text-5xl">{CONDITION_EMOJI[weather.condition]}</div>
      </div>

      {/* Main Temperature */}
      <div className="grid grid-cols-3 gap-4">
        <div className="text-center">
          <div className="text-3xl font-bold text-gray-800">{weather.temperature}°C</div>
          <p className="text-xs text-gray-600 mt-1">Current</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-red-600">{weather.temp_max}°C</div>
          <p className="text-xs text-gray-600 mt-1">High</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-600">{weather.temp_min}°C</div>
          <p className="text-xs text-gray-600 mt-1">Low</p>
        </div>
      </div>

      {/* Weather Conditions Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="bg-white rounded p-3 shadow-sm">
          <p className="text-xs text-gray-600 mb-1">💨 Wind</p>
          <p className="text-lg font-bold text-gray-800">{weather.wind_speed} km/h</p>
        </div>
        <div className="bg-white rounded p-3 shadow-sm">
          <p className="text-xs text-gray-600 mb-1">💧 Humidity</p>
          <p className="text-lg font-bold text-gray-800">{weather.humidity}%</p>
        </div>
        <div className="bg-white rounded p-3 shadow-sm">
          <p className="text-xs text-gray-600 mb-1">🌧️ Rain</p>
          <p className="text-lg font-bold text-gray-800">{weather.rain_sum}mm</p>
        </div>
        <div className="bg-white rounded p-3 shadow-sm">
          <p className="text-xs text-gray-600 mb-1">☁️ Cloud</p>
          <p className="text-lg font-bold text-gray-800">{weather.cloud_cover}%</p>
        </div>
      </div>

      {/* Location Info */}
      <div className="pt-3 border-t border-gray-200 text-sm text-gray-600">
        <p className="mb-1"><strong>Region:</strong> {weather.region.replace(/_/g, " ")}</p>
        <p><strong>Area Type:</strong> {weather.area.replace(/_/g, " ")}</p>
      </div>
    </div>
  );
}
