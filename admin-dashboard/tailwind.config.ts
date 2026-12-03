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
        // Civic categories (design-system hues)
        civic: {
          water: { DEFAULT: "#075985", light: "#E0F2FE", dark: "#0C4A6E" },
          garbage: { DEFAULT: "#0F5E63", light: "#CAE5E7", dark: "#004549" },
          road: { DEFAULT: "#9A3412", light: "#FFEDD5", dark: "#7C2D12" },
          lighting: { DEFAULT: "#92400E", light: "#FEF3C7", dark: "#78350F" },
          other: { DEFAULT: "#4B6364", light: "#ECEEEE", dark: "#3F4849" },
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
        // Status colors (design-system semantic pairs)
        status: {
          submitted: "#075985",
          ai_analyzing: "#0F5E63",
          pending_review: "#92400E",
          routed: "#92400E",
          in_progress: "#9A3412",
          escalated: "#9A3412",
          resolved: "#166534",
          rejected: "#6F7979",
          duplicate: "#4B6364",
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      fontFamily: {
        sans: [
          "IBM Plex Sans Arabic",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
        arabic: ["IBM Plex Sans Arabic", "Tahoma", "sans-serif"],
        english: ["IBM Plex Sans Arabic", "system-ui", "sans-serif"],
        mono: ["IBM Plex Mono", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 2px 16px rgba(0, 28, 30, 0.05)",
        dock: "0 8px 32px rgba(0, 28, 30, 0.12)",
      },
    },
  },
  plugins: [require("tailwindcss-animate"), require("tailwindcss-rtl")],
};
export default config;
