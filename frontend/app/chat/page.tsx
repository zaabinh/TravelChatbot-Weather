/**
 * Chat Assistant Page
 * Conversational interface for travel planning questions
 */

"use client";

import React, { useState, useRef, useEffect } from "react";
import { ChatMessage } from "@/types";
import { useTravelStore } from "@/store/travelStore";
import { LocationSearch } from "@/components/LocationSearch";
import { DateInput } from "@/components/DateInput";
import { apiClient } from "@/lib/api";
import { Location } from "@/types";

const EXAMPLE_QUESTIONS = [
  "What's the weather like in Đà Nẵng this week?",
  "Is it safe to visit Sa Pa in October?",
  "What activities can I do in TP.HCM if it rains?",
  "What should I pack for a beach trip to Khánh Hòa?",
  "Give me recommendations for Hà Nội next week",
];

export default function ChatPage() {
  const store = useTravelStore();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [contextLocation, setContextLocation] = useState<Location | null>(null);
  const [contextDate, setContextDate] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (messageText?: string) => {
    const textToSend = messageText || input;
    if (!textToSend.trim()) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: textToSend,
      timestamp: Date.now(),
      context: {
        location: contextLocation || undefined,
        date: contextDate || undefined,
      },
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.sendChatMessage(textToSend, {
        location: contextLocation?.name,
        date: contextDate,
      });

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.message,
        timestamp: Date.now(),
        context: response.context,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Update store if context changed
      if (response.context?.location) {
        setContextLocation(response.context.location);
      }
      if (response.context?.date) {
        setContextDate(response.context.date);
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to get response";
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-[calc(100vh-200px)] flex flex-col space-y-4">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-4xl font-bold text-gray-800">Travel Assistant</h1>
        <p className="text-gray-600">Ask questions about Vietnam travel, weather, and recommendations</p>
      </div>

      {/* Context Section */}
      <div className="bg-white rounded-lg shadow p-4">
        <h3 className="font-bold text-gray-700 mb-3">Conversation Context</h3>
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="text-sm text-gray-600 mb-1 block">Destination (optional)</label>
            <LocationSearch
              value={contextLocation}
              onChange={setContextLocation}
              placeholder="Set context location..."
            />
          </div>
          <div>
            <label className="text-sm text-gray-600 mb-1 block">Travel Date (optional)</label>
            <DateInput
              value={contextDate}
              onChange={setContextDate}
              placeholder="Set context date..."
            />
          </div>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 bg-white rounded-lg shadow overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            <p className="text-lg mb-6">👋 Hello! I'm your travel assistant. Ask me anything about Vietnam travel.</p>
            <div className="space-y-2">
              <p className="font-semibold text-gray-700 mb-3">💡 Example questions:</p>
              <div className="grid md:grid-cols-2 gap-2">
                {EXAMPLE_QUESTIONS.map((question, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSendMessage(question)}
                    className="text-left p-3 bg-blue-50 hover:bg-blue-100 rounded text-sm text-blue-700 transition"
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-xs lg:max-w-md px-4 py-3 rounded-lg ${
                msg.role === "user"
                  ? "bg-blue-600 text-white rounded-br-none"
                  : "bg-gray-100 text-gray-800 rounded-bl-none"
              }`}
            >
              <p className="text-sm">{msg.content}</p>
              {msg.context && (msg.context.location || msg.context.date) && (
                <div className="text-xs mt-2 opacity-75">
                  {msg.context.location && <p>📍 {msg.context.location.name}</p>}
                  {msg.context.date && <p>📅 {msg.context.date}</p>}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 text-gray-800 px-4 py-3 rounded-lg rounded-bl-none">
              <div className="flex gap-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="flex justify-center">
            <div className="bg-red-50 border border-red-300 text-red-800 px-4 py-2 rounded text-sm">
              ⚠️ {error}
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Section */}
      <div className="bg-white rounded-lg shadow p-4">
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="Ask a question about Vietnam travel..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === "Enter" && !loading && handleSendMessage()}
            disabled={loading}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          />
          <button
            onClick={() => handleSendMessage()}
            disabled={!input.trim() || loading}
            className={`px-6 py-2 rounded-lg font-bold transition ${
              input.trim() && !loading
                ? "bg-blue-600 text-white hover:bg-blue-700"
                : "bg-gray-300 text-gray-500 cursor-not-allowed"
            }`}
          >
            {loading ? "..." : "Send"}
          </button>
        </div>
      </div>
    </div>
  );
}
