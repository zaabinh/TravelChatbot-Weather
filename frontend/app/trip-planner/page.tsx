/**
 * Trip Planner Page
 * Main page where users select location, date, and see weather/advice
 */

"use client";

import React, { useState } from "react";
import { Location, WeatherData, TravelInsights, TravelAdvice } from "@/types";
import { LocationSearch } from "@/components/LocationSearch";
import { DateInput } from "@/components/DateInput";
import { WeatherCard } from "@/components/WeatherCard";
import { TravelAdvicePanel } from "@/components/TravelAdvicePanel";
import { useTravelStore } from "@/store/travelStore";
import { apiClient } from "@/lib/api";

export default function TripPlannerPage() {
  const store = useTravelStore();
  const [localLocation, setLocalLocation] = useState<Location | null>(null);
  const [localDate, setLocalDate] = useState<string | null>(null);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [insights, setInsights] = useState<TravelInsights | null>(null);
  const [advice, setAdvice] = useState<TravelAdvice | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handlePredict = async () => {
    if (!localLocation || !localDate) {
      setError("Please select both location and date");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.predictWeather(localLocation.name, localDate);
      
      setWeather(response.weather);
      setInsights(response.insights);
      setAdvice(response.advice);

      // Update store
      store.setLocation(localLocation);
      store.setDate(localDate);
      store.setTravelData(response.weather, response.insights, response.advice);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to fetch weather data";
      setError(errorMessage);
      console.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setLocalLocation(null);
    setLocalDate(null);
    setWeather(null);
    setInsights(null);
    setAdvice(null);
    setError(null);
    store.resetTrip();
  };

  const isReadyToPredic = localLocation && localDate;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center space-y-3">
        <h1 className="text-4xl font-bold text-gray-800">Plan Your Trip</h1>
        <p className="text-lg text-gray-600">
          Select a destination and date to get weather forecasts and travel recommendations
        </p>
      </div>

      {/* Input Section */}
      <div className="bg-white rounded-lg shadow-lg p-8 space-y-6">
        <div className="grid md:grid-cols-2 gap-6">
          {/* Location Input */}
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              📍 Choose Destination
            </label>
            <LocationSearch
              value={localLocation}
              onChange={setLocalLocation}
              placeholder="Search for a Vietnamese destination..."
            />
          </div>

          {/* Date Input */}
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              📅 Select Travel Date
            </label>
            <DateInput
              value={localDate}
              onChange={setLocalDate}
              placeholder="When are you traveling?"
            />
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="p-4 bg-red-50 border border-red-300 rounded-lg text-red-800">
            <p className="font-semibold mb-1">⚠️ Error</p>
            <p>{error}</p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3 justify-center">
          <button
            onClick={handlePredict}
            disabled={!isReadyToPredic || loading}
            className={`px-8 py-3 rounded-lg font-bold transition ${
              isReadyToPredic && !loading
                ? "bg-blue-600 text-white hover:bg-blue-700 cursor-pointer"
                : "bg-gray-300 text-gray-500 cursor-not-allowed"
            }`}
          >
            {loading ? "Loading..." : "Get Weather & Advice"}
          </button>

          {(localLocation || localDate) && (
            <button
              onClick={handleReset}
              className="px-6 py-3 bg-gray-200 text-gray-700 rounded-lg font-bold hover:bg-gray-300 transition"
            >
              Reset
            </button>
          )}
        </div>
      </div>

      {/* Results Section */}
      {weather && insights && advice && (
        <div className="space-y-8">
          {/* Weather Card */}
          <div>
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Weather Forecast</h2>
            <WeatherCard weather={weather} />
          </div>

          {/* Travel Advice */}
          <div>
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Travel Recommendations</h2>
            <TravelAdvicePanel insights={insights} advice={advice} />
          </div>
        </div>
      )}

      {/* Empty State */}
      {!weather && !loading && (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg">🏖️ Select a destination and date to see personalized travel recommendations</p>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="text-center py-12">
          <div className="inline-block">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Analyzing weather and preparing recommendations...</p>
          </div>
        </div>
      )}
    </div>
  );
}
