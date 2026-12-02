import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    container: {
      center: true,
      padding: "2rem",
      screens: {
        "2xl": "1400px",
      },
    },
    extend: {
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        popover: {
          DEFAULT: "hsl(var(--popover))",
          foreground: "hsl(var(--popover-foreground))",
        },
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
        // Civic categories
        civic: {
          water: {
            DEFAULT: "#0284c7", // Sky 600
            light: "#e0f2fe",
            dark: "#0369a1",
          },
          garbage: {
            DEFAULT: "#ea580c", // Orange 600
            light: "#ffedd5",
            dark: "#c2410c",
          },
          road: {
            DEFAULT: "#475569", // Slate 600
            light: "#f1f5f9",
            dark: "#334155",
          },
          lighting: {
            DEFAULT: "#eab308", // Yellow 500
            light: "#fef9c3",
            dark: "#ca8a04",
          },
          other: {
            DEFAULT: "#8b5cf6", // Violet 500
            light: "#ede9fe",
            dark: "#7c3aed",
          },
        },
        // Report Priorities & SLA Alert States
        priority: {
          critical: {
            DEFAULT: "#ef4444", // Red 500
            light: "#fee2e2",
            border: "#b91c1c",
          },
          high: {
            DEFAULT: "#f97316", // Orange 500
            light: "#ffedd5",
            border: "#c2410c",
          },
          medium: {
            DEFAULT: "#f59e0b", // Amber 500
            light: "#fef3c7",
            border: "#b45309",
          },
          low: {
            DEFAULT: "#10b981", // Emerald 500
            light: "#d1fae5",
            border: "#047857",
          },
        },
        // Status Colors
        status: {
          submitted: "#3b82f6",     // Blue
          ai_analyzing: "#8b5cf6",  // Violet
          pending_review: "#f59e0b",// Amber
          routed: "#f97316",        // Orange
          in_progress: "#06b6d4",   // Cyan
          escalated: "#ef4444",     // Red
          resolved: "#10b981",      // Emerald
          rejected: "#64748b",      // Slate
          duplicate: "#a855f7",     // Purple
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      fontFamily: {
        sans: [
          "Cairo",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
        arabic: ["Cairo", "Tahoma", "sans-serif"],
        english: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [require("tailwindcss-animate"), require("tailwindcss-rtl")],
};
export default config;
