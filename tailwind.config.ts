import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}",
    "./lib/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f5f8ff",
          100: "#e6edff",
          200: "#c8d5ff",
          300: "#a5baff",
          400: "#809cff",
          500: "#5874ff",
          600: "#3f5aea",
          700: "#3145bf",
          800: "#273797",
          900: "#1e2b72",
        },
      },
      boxShadow: {
        card: "0 20px 40px -15px rgba(30, 43, 114, 0.25)",
      },
    },
  },
  plugins: [],
};

export default config;
