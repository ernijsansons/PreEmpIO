/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ["class"],
  content: [
    './pages/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './app/**/*.{ts,tsx}',
    './src/**/*.{ts,tsx}',
    './node_modules/@tremor/**/*.{js,ts,jsx,tsx}',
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
        // Custom Domain Radar brand colors
        crystal: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          200: '#bae6fd',
          300: '#7dd3fc',
          400: '#38bdf8',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
          800: '#075985',
          900: '#0c4a6e',
        },
        neural: {
          50: '#fdf4ff',
          100: '#fae8ff',
          200: '#f5d0fe',
          300: '#f0abfc',
          400: '#e879f9',
          500: '#d946ef',
          600: '#c026d3',
          700: '#a21caf',
          800: '#86198f',
          900: '#701a75',
        },
        quantum: {
          50: '#f0fdf4',
          100: '#dcfce7',
          200: '#bbf7d0',
          300: '#86efac',
          400: '#4ade80',
          500: '#22c55e',
          600: '#16a34a',
          700: '#15803d',
          800: '#166534',
          900: '#14532d',
        }
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      keyframes: {
        "accordion-down": {
          from: { height: 0 },
          to: { height: "var(--radix-accordion-content-height)" },
        },
        "accordion-up": {
          from: { height: "var(--radix-accordion-content-height)" },
          to: { height: 0 },
        },
        // Crystal ball animations
        "pulse-glow": {
          "0%, 100%": { 
            boxShadow: "0 0 5px rgb(59 130 246 / 0.5)" 
          },
          "50%": { 
            boxShadow: "0 0 25px rgb(59 130 246 / 0.8), 0 0 50px rgb(59 130 246 / 0.4)" 
          },
        },
        "neural-flow": {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" },
        },
        "data-stream": {
          "0%": { 
            transform: "translateY(100%)",
            opacity: "0"
          },
          "50%": { opacity: "1" },
          "100%": { 
            transform: "translateY(-100%)",
            opacity: "0"
          },
        },
        "quantum-spin": {
          "0%": { transform: "rotateY(0deg)" },
          "100%": { transform: "rotateY(360deg)" },
        },
        // Bento box slide animations
        "slide-in-from-left": {
          "0%": { 
            transform: "translateX(-100%)",
            opacity: "0"
          },
          "100%": { 
            transform: "translateX(0)",
            opacity: "1"
          },
        },
        "slide-in-from-right": {
          "0%": { 
            transform: "translateX(100%)",
            opacity: "0"
          },
          "100%": { 
            transform: "translateX(0)",
            opacity: "1"
          },
        },
        "slide-in-from-top": {
          "0%": { 
            transform: "translateY(-100%)",
            opacity: "0"
          },
          "100%": { 
            transform: "translateY(0)",
            opacity: "1"
          },
        },
        "slide-in-from-bottom": {
          "0%": { 
            transform: "translateY(100%)",
            opacity: "0"
          },
          "100%": { 
            transform: "translateY(0)",
            opacity: "1"
          },
        }
      },
      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
        "pulse-glow": "pulse-glow 2s infinite",
        "neural-flow": "neural-flow 3s infinite linear",
        "data-stream": "data-stream 4s infinite ease-in-out",
        "quantum-spin": "quantum-spin 10s infinite linear",
        "slide-in-left": "slide-in-from-left 0.5s ease-out",
        "slide-in-right": "slide-in-from-right 0.5s ease-out",
        "slide-in-top": "slide-in-from-top 0.5s ease-out",
        "slide-in-bottom": "slide-in-from-bottom 0.5s ease-out",
      },
      // Custom gradients for 2025 trends
      backgroundImage: {
        'crystal-gradient': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'neural-gradient': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        'quantum-gradient': 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
        'disruption-gradient': 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
        'vc-gradient': 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
        'viral-gradient': 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
      },
      // Custom blur effects
      backdropBlur: {
        'xs': '2px',
      },
      // Custom glass morphism
      backgroundColor: {
        'glass': 'rgba(255, 255, 255, 0.25)',
        'glass-dark': 'rgba(0, 0, 0, 0.25)',
      }
    },
  },
  plugins: [
    require("tailwindcss-animate"),
    // Custom plugin for glass morphism
    function({ addUtilities }) {
      addUtilities({
        '.glass': {
          background: 'rgba(255, 255, 255, 0.25)',
          'backdrop-filter': 'blur(10px)',
          'border': '1px solid rgba(255, 255, 255, 0.18)',
        },
        '.glass-dark': {
          background: 'rgba(0, 0, 0, 0.25)',
          'backdrop-filter': 'blur(10px)',
          'border': '1px solid rgba(255, 255, 255, 0.1)',
        },
        '.bento-card': {
          background: 'rgba(255, 255, 255, 0.1)',
          'backdrop-filter': 'blur(20px)',
          'border-radius': '24px',
          'border': '1px solid rgba(255, 255, 255, 0.2)',
          'box-shadow': '0 8px 32px rgba(0, 0, 0, 0.1)',
        }
      })
    }
  ],
}