/**
 * API client utilities for communicating with the Next.js API Gateway
 */

import axios, { AxiosInstance } from "axios";
import { PredictionResponse, ChatResponse, ChatMessage } from "@/types";

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: process.env.NEXT_PUBLIC_API_BASE || "http://localhost:3000/api",
      timeout: 10000,
      headers: {
        "Content-Type": "application/json",
      },
    });
  }

  /**
   * Predict weather and get travel advice for a location and date
   */
  async predictWeather(location: string, dateText: string): Promise<PredictionResponse> {
    try {
      const response = await this.client.post<PredictionResponse>("/weather/predict", {
        location,
        date_text: dateText,
      });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * Send a chat message and get a response
   */
  async sendChatMessage(
    message: string,
    context?: { location?: string; date?: string }
  ): Promise<ChatResponse> {
    try {
      const response = await this.client.post<ChatResponse>("/chat", {
        message,
        context,
      });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * Get weather data only (without advice)
   */
  async getWeather(location: string, dateText: string) {
    try {
      const response = await this.client.get("/weather", {
        params: { location, date_text: dateText },
      });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * Health check for API
   */
  async healthCheck(): Promise<{ status: string }> {
    try {
      const response = await this.client.get<{ status: string }>("/health");
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  private handleError(error: any): Error {
    if (axios.isAxiosError(error)) {
      if (error.response) {
        return new Error(
          error.response.data?.error || `API error: ${error.response.status}`
        );
      } else if (error.request) {
        return new Error("No response from API. Is the server running?");
      }
    }
    return error instanceof Error ? error : new Error("Unknown error occurred");
  }
}

export const apiClient = new APIClient();
