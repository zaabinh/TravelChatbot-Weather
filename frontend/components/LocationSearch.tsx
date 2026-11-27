/**
 * LocationSearch Component
 * Searchable dropdown for selecting Vietnamese destinations
 */

"use client";

import React, { useState, useRef, useEffect } from "react";
import { Location } from "@/types";
import { searchLocations } from "@/lib/locations";

interface LocationSearchProps {
  value: Location | null;
  onChange: (location: Location | null) => void;
  placeholder?: string;
}

export function LocationSearch({
  value,
  onChange,
  placeholder = "Search destinations...",
}: LocationSearchProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [results, setResults] = useState<Location[]>([]);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (searchQuery.trim()) {
      const filtered = searchLocations(searchQuery);
      setResults(filtered);
    } else {
      setResults(searchLocations(""));
    }
  }, [searchQuery]);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleSelect = (location: Location) => {
    onChange(location);
    setSearchQuery("");
    setIsOpen(false);
  };

  return (
    <div className="relative w-full" ref={dropdownRef}>
      <input
        type="text"
        placeholder={placeholder}
        value={value ? value.name : searchQuery}
        onChange={(e) => {
          setSearchQuery(e.target.value);
          if (value) onChange(null);
          setIsOpen(true);
        }}
        onFocus={() => setIsOpen(true)}
        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
      />

      {isOpen && (
        <div className="absolute z-10 w-full mt-2 bg-white border border-gray-300 rounded-lg shadow-lg max-h-64 overflow-y-auto">
          {results.length > 0 ? (
            results.map((location, index) => (
              <button
                key={`${location.id}-${index}`}
                onClick={() => handleSelect(location)}
                className="w-full text-left px-4 py-2 hover:bg-blue-50 transition flex justify-between items-center"
              >
                <span className="font-medium">{location.name}</span>
                <span className="text-xs text-gray-500">
                  {location.region.replace(/_/g, " ")}
                </span>
              </button>
            ))
          ) : (
            <div className="px-4 py-3 text-gray-500 text-center">No results found</div>
          )}
        </div>
      )}

      {value && (
        <button
          onClick={() => {
            onChange(null);
            setSearchQuery("");
          }}
          className="absolute right-3 top-2.5 text-gray-400 hover:text-gray-600"
        >
          ✕
        </button>
      )}
    </div>
  );
}
