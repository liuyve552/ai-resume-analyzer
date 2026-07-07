import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./app/**/*.{js,ts,jsx,tsx,mdx}', './components/**/*.{js,ts,jsx,tsx,mdx}'],
  theme: {
    extend: {
      colors: {
        ink: '#20242A',
        panel: '#F7F8FA',
        line: '#D9DEE7',
        accent: '#0F9F8F',
        coral: '#D8644A',
        gold: '#B8872E'
      },
      boxShadow: {
        soft: '0 18px 60px rgba(32, 36, 42, 0.10)'
      }
    }
  },
  plugins: []
};

export default config;
