/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          900: '#080D19',
          800: '#0B1120',
          700: '#121A2E',
          600: '#182338',
          500: '#233150',
        },
        mist: {
          400: '#5B6786',
          300: '#8C97B3',
          100: '#E7ECF6',
        },
        brand: {
          DEFAULT: '#6E8CFF',
          dim: '#4A5FBF',
        },
        high: '#45D9B0',
        low: '#F5B14C',
        err: '#FF6B6B',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
}
