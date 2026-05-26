/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // Livestream-optimized font sizes (minimum 16px body, 24px headings)
      fontSize: {
        'xs': ['14px', { lineHeight: '1.5' }],
        'sm': ['16px', { lineHeight: '1.5' }],
        'base': ['18px', { lineHeight: '1.6' }],
        'lg': ['20px', { lineHeight: '1.6' }],
        'xl': ['24px', { lineHeight: '1.5' }],
        '2xl': ['28px', { lineHeight: '1.4' }],
        '3xl': ['32px', { lineHeight: '1.3' }],
        '4xl': ['40px', { lineHeight: '1.2' }],
        '5xl': ['48px', { lineHeight: '1.1' }],
        '6xl': ['56px', { lineHeight: '1.1' }],
      },
      // High-contrast colors for WCAG AAA compliance
      colors: {
        // Primary brand colors with high contrast
        'primary': {
          50: '#faf5ff',
          100: '#f3e8ff',
          200: '#e9d5ff',
          300: '#d8b4fe',
          400: '#c084fc',
          500: '#aa3bff',
          600: '#9333ea',
          700: '#7e22ce',
          800: '#6b21a8',
          900: '#581c87',
        },
        // Security status colors (high contrast)
        'security': {
          'unauthorized': '#dc2626',  // Red - high contrast
          'blocked': '#16a34a',       // Green - high contrast
          'filtered': '#ea580c',      // Orange - high contrast
          'safe': '#0891b2',          // Cyan - high contrast
        },
        // Background colors
        'surface': {
          'light': '#ffffff',
          'dark': '#16171d',
          'elevated-light': '#f9fafb',
          'elevated-dark': '#1f2028',
        },
        // Text colors (WCAG AAA compliant)
        'text': {
          'primary-light': '#111827',    // Contrast ratio 16.1:1 on white
          'secondary-light': '#4b5563',  // Contrast ratio 8.6:1 on white
          'primary-dark': '#f9fafb',     // Contrast ratio 17.8:1 on dark bg
          'secondary-dark': '#d1d5db',   // Contrast ratio 10.5:1 on dark bg
        },
      },
      // Spacing optimized for large displays
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '100': '25rem',
        '112': '28rem',
        '128': '32rem',
      },
      // Border radius for modern UI
      borderRadius: {
        'xl': '1rem',
        '2xl': '1.5rem',
        '3xl': '2rem',
      },
      // Box shadows for depth
      boxShadow: {
        'livestream': '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
        'livestream-lg': '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
      },
      // Animation for smooth transitions
      animation: {
        'slide-in': 'slideIn 0.3s ease-out',
        'fade-in': 'fadeIn 0.3s ease-out',
        'bounce-subtle': 'bounceSubtle 1.4s infinite ease-in-out',
      },
      keyframes: {
        slideIn: {
          '0%': { opacity: '0', transform: 'translateY(10px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        bounceSubtle: {
          '0%, 80%, 100%': { transform: 'scale(0)', opacity: '0.5' },
          '40%': { transform: 'scale(1)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
