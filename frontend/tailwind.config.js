/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Base colors - Chalk Paint palette
        chalk: {
          white: '#F5F2EB',
          cream: '#FBF8F3',
          sage: '#A8B5A0',
          teal: '#7A9E9F',
          charcoal: '#4A4A48',
          gray: '#8B8B89',
        },
        // Status colors
        status: {
          completed: {
            DEFAULT: '#C8E0C8',
            dark: '#6B9B6B',
            border: '#A8C8A8',
          },
          todo: {
            DEFAULT: '#C5D5E8',
            dark: '#5B7BA3',
            border: '#A5B5C8',
          },
          'due-today': {
            DEFAULT: '#F5E6B8',
            dark: '#B8A050',
            border: '#E5D6A8',
          },
          overdue: {
            DEFAULT: '#E8C5C5',
            dark: '#A35B5B',
            border: '#D8B5B5',
          },
        },
        // Supporting colors
        lavender: '#D5C5E0',
        peach: '#F0D8C8',
        'powder-blue': '#B8D4E3',
        rose: '#D4A5A5',
      },
      fontFamily: {
        sans: ['Nunito', 'Segoe UI', 'sans-serif'],
        display: ['Quicksand', 'Nunito', 'sans-serif'],
      },
      borderRadius: {
        'xl': '16px',
        '2xl': '24px',
      },
      boxShadow: {
        'soft': '0 2px 8px rgba(74, 74, 72, 0.08)',
        'medium': '0 4px 16px rgba(74, 74, 72, 0.12)',
        'large': '0 8px 24px rgba(74, 74, 72, 0.16)',
      },
    },
  },
  plugins: [],
}
