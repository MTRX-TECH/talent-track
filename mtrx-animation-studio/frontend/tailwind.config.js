/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        studio: {
          bg: "#0B0F17",
          card: "#121824",
          border: "#1E293B",
          accent: "#6366F1",
          gold: "#F59E0B",
          amber: "#D97706",
          emerald: "#10B981"
        }
      }
    },
  },
  plugins: [],
}
