/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'crypto-blue': '#1e40af',
        'crypto-green': '#10b981',
        'crypto-red': '#ef4444',
        'crypto-gray': '#6b7280',
        'crypto-dark': '#1f2937',
        'crypto-light': '#f9fafb',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      }
    },
  },
  plugins: [],
}