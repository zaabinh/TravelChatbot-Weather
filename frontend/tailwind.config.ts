import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        weather: {
          sunny: "#FFC107",
          cloudy: "#9E9E9E",
          rainy: "#2196F3",
          windy: "#1976D2",
        },
        risk: {
          low: "#4CAF50",
          medium: "#FF9800",
          high: "#F44336",
        },
      },
    },
  },
  plugins: [],
};

export default config;
