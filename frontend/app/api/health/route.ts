/**
 * API Gateway Route: POST /api/health
 * Health check endpoint to verify both Next.js and FastAPI backend are running
 */

import { NextResponse } from "next/server";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_BASE || "http://localhost:8001";

export async function GET() {
  try {
    const backendHealthCheck = await fetch(`${BACKEND_URL}/health`, {
      method: "GET",
    }).then((res) => res.ok);

    return NextResponse.json({
      status: "healthy",
      services: {
        frontend: "running",
        backend: backendHealthCheck ? "running" : "unavailable",
      },
    });
  } catch (error) {
    return NextResponse.json(
      {
        status: "partial",
        services: {
          frontend: "running",
          backend: "unavailable",
        },
        error: "Backend service is not responding",
      },
      { status: 503 }
    );
  }
}
