/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark professional theme
        background: {
          main: '#0F172A',      // slate-900
          card: '#1E293B',      // slate-800
          hover: '#334155',     // slate-700
          border: '#475569',    // slate-600
        },
        text: {
          primary: '#F8FAFC',   // slate-50
          secondary: '#94A3B8', // slate-400
          muted: '#64748B',     // slate-500
        },
        accent: {
          primary: '#3B82F6',   // blue-500
          success: '#10B981',   // green-500
          warning: '#F59E0B',   // amber-500
          danger: '#EF4444',    // red-500
        },
        // Signal type colors
        signal: {
          yuexiaxi: '#10B981',    // 月下吸 - green
          longhuitou: '#3B82F6',  // 龙回头 - blue
          takeprofit: '#F59E0B',  // 止盈 - amber
          stoploss: '#EF4444',    // 止损 - red
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      fontSize: {
        'display': ['2.5rem', { lineHeight: '1.2', fontWeight: '700' }],
        'title': ['1.5rem', { lineHeight: '1.3', fontWeight: '600' }],
        'subtitle': ['1.125rem', { lineHeight: '1.4', fontWeight: '500' }],
        'body': ['0.875rem', { lineHeight: '1.5' }],
        'small': ['0.75rem', { lineHeight: '1.5' }],
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
      },
      borderRadius: {
        'xl': '0.75rem',
        '2xl': '1rem',
      },
      boxShadow: {
        'card': '0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2)',
        'glow': '0 0 20px rgba(59, 130, 246, 0.3)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'fade-in': 'fadeIn 0.3s ease-out',
        'slide-in': 'slideIn 0.3s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideIn: {
          '0%': { transform: 'translateX(-10px)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
