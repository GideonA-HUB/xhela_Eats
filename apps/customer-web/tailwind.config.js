/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#f5b800",
          dark: "#d9a300",
          light: "#ffd54f",
        },
        cocoa: "#3d2314",
        rust: "#9d0208",
        orange: "#e85d04",
        cream: "#fffdf5",
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
      },
      boxShadow: {
        glow: "0 0 40px rgba(245, 184, 0, 0.35)",
        card: "0 8px 32px rgba(61, 35, 20, 0.08)",
      },
      animation: {
        "fade-up": "fadeUp 0.5s ease-out forwards",
        float: "float 4s ease-in-out infinite",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
    },
  },
  plugins: [],
};
