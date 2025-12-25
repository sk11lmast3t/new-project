/** @type {import('tailwindcss').Config} */
export default {
    content: [
        './index.html',
        './src/**/*.{vue,js,ts,jsx,tsx}',
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                'bg-primary': '#0a0a0f',
                'bg-secondary': '#12121a',
                'bg-tertiary': '#1a1a24',
                'bg-elevated': '#22222e',
                'bg-hover': '#2a2a38',
                'border': '#2a2a38',
                'border-active': '#4a4a5a',
                'accent': '#6366f1',
                'accent-hover': '#818cf8',
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
            },
        },
    },
    plugins: [],
}
