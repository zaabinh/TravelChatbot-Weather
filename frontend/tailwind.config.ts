import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./components/**/*.{ts,tsx}", "./app/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: { DEFAULT: "#15233B", soft: "#4A5A72", faint: "#7D8AA0" },
        mist: "#F3F6F8",
        line: "#DDE4EA",
        jade: { DEFAULT: "#0E7C6B", dark: "#0A5E52", tint: "#E3F2EF" },
        sun: { DEFAULT: "#E8912D", tint: "#FCEFDF" },
        rain: { DEFAULT: "#2F7FC1", tint: "#E2EEF8" },
      },
      fontFamily: { sans: ["var(--font-sans)", "system-ui", "sans-serif"] },
    },
  },
  plugins: [],
};

export default config;
