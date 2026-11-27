/**
 * Zustand store for travel planning state management
 * Centralized state for: location, date, weather data, travel advice, chat history
 */

import { create } from "zustand";
import { Location, WeatherData, TravelInsights, TravelAdvice, ChatMessage } from "@/types";

interface TravelStore {
  // State
  location: Location | null;
  date: string | null; // YYYY-MM-DD format
  weather: WeatherData | null;
  insights: TravelInsights | null;
  advice: TravelAdvice | null;
  chatHistory: ChatMessage[];
  loading: boolean;
  error: string | null;

  // Actions
  setLocation: (location: Location | null) => void;
  setDate: (date: string | null) => void;
  setWeather: (weather: WeatherData) => void;
  setInsights: (insights: TravelInsights) => void;
  setAdvice: (advice: TravelAdvice) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;

  // Chat actions
  addChatMessage: (message: ChatMessage) => void;
  clearChatHistory: () => void;

  // Trip actions
  resetTrip: () => void;
  setTravelData: (weather: WeatherData, insights: TravelInsights, advice: TravelAdvice) => void;
}

export const useTravelStore = create<TravelStore>((set) => ({
  location: null,
  date: null,
  weather: null,
  insights: null,
  advice: null,
  chatHistory: [],
  loading: false,
  error: null,

  setLocation: (location) => set({ location }),
  setDate: (date) => set({ date }),
  setWeather: (weather) => set({ weather }),
  setInsights: (insights) => set({ insights }),
  setAdvice: (advice) => set({ advice }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),

  addChatMessage: (message) =>
    set((state) => ({
      chatHistory: [...state.chatHistory, message],
    })),

  clearChatHistory: () => set({ chatHistory: [] }),

  resetTrip: () =>
    set({
      location: null,
      date: null,
      weather: null,
      insights: null,
      advice: null,
      error: null,
    }),

  setTravelData: (weather, insights, advice) =>
    set({
      weather,
      insights,
      advice,
      loading: false,
    }),
}));
