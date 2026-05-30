import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        ink: "#111827",
        signal: "#00a36c",
        amberline: "#f59e0b",
        panel: "#f7f7f2"
      }
    }
  },
  plugins: []
};

export default config;
