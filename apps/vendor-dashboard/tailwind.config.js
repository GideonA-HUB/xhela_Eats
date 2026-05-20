/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#f5b800",
        cocoa: "#3d2314",
        rust: "#9d0208",
      },
    },
  },
  plugins: [],
};
