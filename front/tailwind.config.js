/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Цвета из референса https://icjob.sagirov.com/
        primary: {
          DEFAULT: '#8B5CF6', // Фиолетовый основной
          dark: '#7C3AED',
          light: '#A78BFA',
        },
        accent: {
          DEFAULT: '#F97316', // Оранжевый акцентный
          dark: '#EA580C',
          light: '#FB923C',
        },
        gradient: {
          from: '#F97316', // Оранжевый
          via: '#EC4899', // Розовый
          to: '#8B5CF6', // Фиолетовый
        },
      },
    },
  },
  plugins: [],
}

