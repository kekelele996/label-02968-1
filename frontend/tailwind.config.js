/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        "tech-cyan": "#00d2ff",
        "tech-blue": "#3a7bd5",
        "tech-dark": "#0f172a",
        "tech-panel": "rgba(15, 23, 42, 0.7)",
        "tech-border": "rgba(0, 210, 255, 0.3)",
      },
    },
  },
  plugins: [],
};
