/**
 * TravelAdvicePanel Component
 * Displays travel insights and recommendations
 */

"use client";

import React from "react";
import { TravelInsights, TravelAdvice } from "@/types";

interface TravelAdvicePanelProps {
  insights: TravelInsights;
  advice: TravelAdvice;
}

const RISK_COLOR: Record<string, string> = {
  low: "bg-green-100 text-green-800 border-green-300",
  medium: "bg-yellow-100 text-yellow-800 border-yellow-300",
  high: "bg-red-100 text-red-800 border-red-300",
};

const RISK_EMOJI: Record<string, string> = {
  heat: "🔥",
  cold: "❄️",
  rain: "🌧️",
  wind: "💨",
  altitude: "⛰️",
  terrain: "🗻",
};

export function TravelAdvicePanel({ insights, advice }: TravelAdvicePanelProps) {
  return (
    <div className="space-y-6">
      {/* Overall Risk Assessment */}
      <div className={`rounded-lg border-2 p-6 ${RISK_COLOR[insights.overall_risk]}`}>
        <div className="flex items-center gap-4">
          <div className="text-4xl">
            {insights.overall_risk === "low" && "✅"}
            {insights.overall_risk === "medium" && "⚠️"}
            {insights.overall_risk === "high" && "🚨"}
          </div>
          <div>
            <h3 className="text-2xl font-bold mb-1 capitalize">{insights.overall_risk} Risk Level</h3>
            <p className="font-semibold">Comfort Level: {insights.comfort_level}%</p>
          </div>
        </div>
      </div>

      {/* Travel Summary */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-xl font-bold mb-3">📋 Travel Summary</h3>
        <p className="text-gray-700 leading-relaxed">{advice.summary}</p>
      </div>

      {/* Risks */}
      {insights.risks.length > 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-xl font-bold mb-4">⚠️ Potential Risks</h3>
          <div className="space-y-3">
            {insights.risks.map((risk, idx) => (
              <div
                key={idx}
                className={`rounded-lg p-4 border-l-4 ${RISK_COLOR[risk.severity]}`}
              >
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{RISK_EMOJI[risk.risk_type]}</span>
                  <div className="flex-1">
                    <h4 className="font-bold capitalize mb-1">{risk.risk_type}</h4>
                    <p className="text-sm mb-2">{risk.description}</p>
                    {risk.recommendations && risk.recommendations.length > 0 && (
                      <div className="text-sm">
                        <p className="font-semibold mb-1">Recommendations:</p>
                        <ul className="list-disc list-inside">
                          {risk.recommendations.map((rec, i) => (
                            <li key={i}>{rec}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Activities Grid */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Recommended Activities */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-lg font-bold mb-4">✅ Recommended Activities</h3>
          <div className="space-y-2">
            {advice.recommended_activities && advice.recommended_activities.length > 0 ? (
              advice.recommended_activities.map((activity, idx) => (
                <div key={idx} className="flex items-start gap-3 p-3 bg-green-50 rounded-lg">
                  <span className="text-2xl">{activity.icon || "✅"}</span>
                  <div className="flex-1">
                    <h4 className="font-bold text-sm">{activity.name}</h4>
                    <p className="text-xs text-gray-600 mb-1">{activity.description}</p>
                    <div className="flex gap-2 text-xs">
                      <span className="bg-green-200 text-green-800 px-2 py-1 rounded">
                        {activity.duration}
                      </span>
                      <span className={`px-2 py-1 rounded ${
                        activity.risk_level === "low"
                          ? "bg-green-200 text-green-800"
                          : activity.risk_level === "medium"
                          ? "bg-yellow-200 text-yellow-800"
                          : "bg-red-200 text-red-800"
                      }`}>
                        {activity.risk_level} risk
                      </span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-sm">No recommended activities available</p>
            )}
          </div>
        </div>

        {/* Activities to Avoid */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-lg font-bold mb-4">❌ Avoid Activities</h3>
          <div className="space-y-2">
            {advice.avoid_activities && advice.avoid_activities.length > 0 ? (
              advice.avoid_activities.map((activity, idx) => (
                <div key={idx} className="flex items-start gap-3 p-3 bg-red-50 rounded-lg">
                  <span className="text-2xl">{activity.icon || "🚫"}</span>
                  <div className="flex-1">
                    <h4 className="font-bold text-sm">{activity.name}</h4>
                    <p className="text-xs text-gray-600">{activity.description}</p>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-sm">All activities are suitable!</p>
            )}
          </div>
        </div>
      </div>

      {/* Packing & Safety Tips */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-lg font-bold mb-4">🎒 Packing Tips</h3>
          <ul className="space-y-2">
            {advice.packing_tips && advice.packing_tips.length > 0 ? (
              advice.packing_tips.map((tip, idx) => (
                <li key={idx} className="flex gap-2 text-sm">
                  <span className="text-lg">📦</span>
                  <span>{tip}</span>
                </li>
              ))
            ) : (
              <p className="text-gray-500 text-sm">No packing tips available</p>
            )}
          </ul>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-lg font-bold mb-4">🛡️ Safety Tips</h3>
          <ul className="space-y-2">
            {advice.safety_tips && advice.safety_tips.length > 0 ? (
              advice.safety_tips.map((tip, idx) => (
                <li key={idx} className="flex gap-2 text-sm">
                  <span className="text-lg">⚠️</span>
                  <span>{tip}</span>
                </li>
              ))
            ) : (
              <p className="text-gray-500 text-sm">No safety tips available</p>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
}
