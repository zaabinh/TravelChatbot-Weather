/**
 * Weather and travel-related type definitions
 * These are used throughout the application for type safety
 */

export type Region = 
  | "red_river_delta"
  | "northeast"
  | "northwest"
  | "north_central"
  | "central_highlands"
  | "south_central_coast"
  | "southern";

export interface Location {
  id: string;
  name: string;
  region: Region;
  latitude: number;
  longitude: number;
  area_type: "urban" | "rural" | "mountainous" | "coastal";
}

export interface WeatherData {
  location: Location;
  date: string; // YYYY-MM-DD format
  temperature: number;
  temp_max: number;
  temp_min: number;
  humidity: number;
  rain_sum: number; // mm
  cloud_cover: number; // percentage
  wind_speed: number; // km/h
  condition: "sunny" | "cloudy" | "rainy" | "stormy";
}

export interface TravelRisk {
  risk_type: "heat" | "cold" | "rain" | "wind" | "altitude" | "terrain";
  severity: "low" | "medium" | "high";
  description: string;
  recommendations: string[];
}

export interface TravelInsights {
  location: Location;
  date: string;
  overall_risk: "low" | "medium" | "high";
  risks: TravelRisk[];
  comfort_level: number; // 0-100
  best_activities: string[];
  avoid_activities: string[];
}

export interface Activity {
  name: string;
  description: string;
  duration: string;
  risk_level: "low" | "medium" | "high";
  icon: string;
}

export interface TravelAdvice {
  location: Location;
  date: string;
  summary: string;
  recommended_activities: Activity[];
  avoid_activities: Activity[];
  packing_tips: string[];
  safety_tips: string[];
}

export interface PredictionResponse {
  weather: WeatherData;
  insights: TravelInsights;
  advice: TravelAdvice;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  context?: {
    location?: Location;
    date?: string;
  };
}

export interface ChatResponse {
  message: string;
  suggestions?: string[];
  context?: {
    location?: Location;
    date?: string;
  };
}
