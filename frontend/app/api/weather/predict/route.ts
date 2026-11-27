/**
 * API Gateway Route: POST /api/weather/predict
 * 
 * This route acts as the API Gateway between the Next.js frontend and FastAPI backend.
 * It accepts a location and date, calls the FastAPI backend, and returns weather/insights/advice.
 * 
 * Architecture: Client -> This Route (API Gateway) -> FastAPI Backend on port 8001
 */

import { NextRequest, NextResponse } from "next/server";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_BASE || "http://localhost:8000";

interface PredictRequest {
  location: string;
  date_text: string;
}

export async function POST(request: NextRequest) {
  try {
    const body: PredictRequest = await request.json();
    const { location, date_text } = body;

    // Validate input
    if (!location || !date_text) {
      return NextResponse.json(
        { error: "location and date_text are required" },
        { status: 400 }
      );
    }

    console.log(`[API Gateway] Calling backend: ${BACKEND_URL}/predict?date=${date_text}&location=${location}`);

    // Call FastAPI backend - combine weather, insights, and advice
    // First get prediction (use GET to match backend)
    const predictResponse = await fetch(`${BACKEND_URL}/predict?date=${encodeURIComponent(date_text)}&location=${encodeURIComponent(location)}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });

    console.log(`[API Gateway] Predict response status: ${predictResponse.status}`);

    if (!predictResponse.ok) {
      const errorData = await predictResponse.json().catch(() => ({}));
      console.error(`[API Gateway] Backend error:`, errorData);
      return NextResponse.json(
        {
          error: errorData.message || `Backend returned status ${predictResponse.status}`,
        },
        { status: predictResponse.status }
      );
    }

    const weatherData = await predictResponse.json();
    
    // Then get insights
    const insightsResponse = await fetch(`${BACKEND_URL}/insights?date=${encodeURIComponent(date_text)}&location=${encodeURIComponent(location)}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });
    
    let insightsData = null;
    if (insightsResponse.ok) {
      const insightsJson = await insightsResponse.json();
      insightsData = insightsJson.data;
    }
    
    // Finally get advice
    const adviceResponse = await fetch(`${BACKEND_URL}/advice?date=${encodeURIComponent(date_text)}&location=${encodeURIComponent(location)}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });
    
    let adviceData = null;
    if (adviceResponse.ok) {
      const adviceJson = await adviceResponse.json();
      adviceData = adviceJson.data;
    }

    // Combine responses
    const combinedResponse = {
      status: "success",
      weather: weatherData.data,
      insights: insightsData,
      advice: adviceData
    };

    // Return backend response
    return NextResponse.json(combinedResponse);
  } catch (error) {
    console.error("API Gateway Error:", error);

    if (error instanceof Error) {
      if (error.message.includes("ECONNREFUSED")) {
        return NextResponse.json(
          { error: "Backend service is not running. Please start the FastAPI server on port 8000." },
          { status: 503 }
        );
      }
    }

    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}

export async function GET(request: NextRequest) {
  try {
    const searchParams = request.nextUrl.searchParams;
    const location = searchParams.get("location");
    const date_text = searchParams.get("date_text");

    if (!location || !date_text) {
      return NextResponse.json(
        { error: "location and date_text query parameters are required" },
        { status: 400 }
      );
    }

    // Call FastAPI backend
    const response = await fetch(
      `${BACKEND_URL}/weather/predict?location=${encodeURIComponent(
        location
      )}&date_text=${encodeURIComponent(date_text)}`,
      {
        method: "GET",
      }
    );

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return NextResponse.json(
        {
          error: errorData.error || `Backend returned status ${response.status}`,
        },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error) {
    console.error("[API Gateway] Network Error:", error);
    const errorMsg = error instanceof Error ? error.message : String(error);
    return NextResponse.json(
      { 
        error: `Failed to reach backend at ${BACKEND_URL}. Error: ${errorMsg}. Is the backend running?`
      },
      { status: 500 }
    );
  }
}
