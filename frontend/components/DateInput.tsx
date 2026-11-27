/**
 * DateInput Component
 * Supports natural language date input and date picker
 * Examples: "today", "tomorrow", "ngày mai", "tuần sau", "3 ngày nữa"
 */

"use client";

import React, { useState } from "react";
import { format, addDays, parseISO, isValid } from "date-fns";

interface DateInputProps {
  value: string | null;
  onChange: (date: string | null) => void;
  placeholder?: string;
}

const QUICK_DATES = [
  { label: "Today", value: "today", emoji: "📅" },
  { label: "Tomorrow", value: "tomorrow", emoji: "⏭️" },
  { label: "+2 Days", value: "in 2 days", emoji: "📆" },
  { label: "+7 Days", value: "in 7 days", emoji: "📋" },
];

const NATURAL_EXPRESSIONS = [
  "today",
  "tomorrow",
  "ngày hôm nay",
  "ngày mai",
  "trong 2 ngày",
  "trong 3 ngày",
  "trong 1 tuần",
  "tuần sau",
];

export function DateInput({
  value,
  onChange,
  placeholder = "Select travel date...",
}: DateInputProps) {
  const [showPicker, setShowPicker] = useState(false);
  const [inputValue, setInputValue] = useState(value || "");
  const [suggestion, setSuggestion] = useState<string>("");

  const handleQuickDate = (expr: string) => {
    onChange(expr);
    setInputValue(expr);
    setSuggestion("");
    setShowPicker(false);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const input = e.target.value;
    setInputValue(input);

    // Suggest natural expressions
    const lowercaseInput = input.toLowerCase();
    const suggestions = NATURAL_EXPRESSIONS.filter(
      (expr) => expr.includes(lowercaseInput) && expr !== lowercaseInput
    );

    if (suggestions.length > 0) {
      setSuggestion(suggestions[0]);
    } else {
      setSuggestion("");
    }
  };

  const handleSuggestClick = () => {
    if (suggestion) {
      onChange(suggestion);
      setInputValue(suggestion);
      setSuggestion("");
      setShowPicker(false);
    }
  };

  const handleDatePicker = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.value) {
      const dateObj = parseISO(e.target.value);
      if (isValid(dateObj)) {
        const formatted = format(dateObj, "yyyy-MM-dd");
        onChange(formatted);
        setInputValue(formatted);
        setSuggestion("");
        setShowPicker(false);
      }
    }
  };

  const handleClear = () => {
    onChange(null);
    setInputValue("");
    setSuggestion("");
  };

  return (
    <div className="w-full space-y-2">
      <div className="relative">
        <div className="flex gap-2">
          <input
            type="text"
            placeholder={placeholder}
            value={inputValue}
            onChange={handleInputChange}
            onFocus={() => setShowPicker(true)}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          {value && (
            <button
              onClick={handleClear}
              className="px-3 py-2 text-gray-400 hover:text-gray-600 bg-gray-100 rounded-lg"
              title="Clear date"
            >
              ✕
            </button>
          )}
        </div>

        {suggestion && (
          <button
            onClick={handleSuggestClick}
            className="mt-1 text-sm text-blue-600 hover:text-blue-700"
          >
            Did you mean: <span className="font-semibold">{suggestion}</span>?
          </button>
        )}
      </div>

      {showPicker && (
        <div className="bg-white border border-gray-300 rounded-lg p-4 shadow-lg space-y-4">
          {/* Quick Selection */}
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Quick Selection</h4>
            <div className="grid grid-cols-2 gap-2">
              {QUICK_DATES.map((date) => (
                <button
                  key={date.value}
                  onClick={() => handleQuickDate(date.value)}
                  className={`py-2 px-3 rounded text-sm font-medium transition ${
                    inputValue === date.value
                      ? "bg-blue-600 text-white"
                      : "bg-gray-100 hover:bg-gray-200 text-gray-700"
                  }`}
                >
                  {date.emoji} {date.label}
                </button>
              ))}
            </div>
          </div>

          {/* Calendar Picker */}
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Pick Specific Date</h4>
            <input
              type="date"
              onChange={handleDatePicker}
              defaultValue={
                value && value.match(/^\d{4}-\d{2}-\d{2}$/)
                  ? value
                  : format(new Date(), "yyyy-MM-dd")
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {/* Natural Expressions Help */}
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Natural Expressions</h4>
            <div className="grid grid-cols-2 gap-2">
              {NATURAL_EXPRESSIONS.map((expr) => (
                <button
                  key={expr}
                  onClick={() => handleQuickDate(expr)}
                  className="text-left py-1 px-2 text-xs bg-blue-50 hover:bg-blue-100 rounded transition text-gray-700"
                >
                  {expr}
                </button>
              ))}
            </div>
          </div>

          <button
            onClick={() => setShowPicker(false)}
            className="w-full py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-sm font-medium transition"
          >
            Done
          </button>
        </div>
      )}
    </div>
  );
}
