/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        pln: {
          yellow: "#FFFF00", // Pantone 803 C
          "yellow-tint": "#FFFDE0",
          red: "#FF0000", // Pantone Red 032 C
          "red-tint": "#FDEEEE",
          blue: "#00AFF0", // Pantone 2995 C
          "blue-tint": "#E6F7FD",
          "corp-dark": "#035B71", // Pantone 7477 C
          "corp-dark-tint": "#EBF3F5",
          "corp-light": "#00A2B9", // Pantone 3135 C
          "corp-light-tint": "#E6F8FA",
        },
        brand: {
          blue: "#00AFF0", // Official PLN Logo Blue (Pantone 2995 C)
          "blue-deep": "#035B71", // Official PLN Corporate Dark Cyan (Pantone 7477 C)
          cyan: "#00A2B9", // Official PLN Corporate Toska (Pantone 3135 C)
          yellow: "#FFFF00", // Official PLN Yellow (Pantone 803 C)
          "yellow-accent": "#F5A623",
          red: "#FF0000", // Official PLN Red (Pantone Red 032 C)
          green: "#19A96B",
          navy: "#035B71", // Standardized to PLN Corporate Deep Cyan
          mist: "#F4F8FA",
          gray: "#5E6C84",
          border: "#E2E8F0"
        }
      },
      fontFamily: {
        sans: ['"Myriad Pro"', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'Arial', 'sans-serif'],
        condensed: ['"Myriad Pro Condensed"', '"Myriad Pro"', 'sans-serif'],
        heading: ['"Myriad Pro"', 'sans-serif']
      },
      boxShadow: {
        float: "0 18px 48px rgba(23, 48, 74, 0.08)",
        card: "0 2px 8px rgba(23, 48, 74, 0.04)"
      }
    },
  },
  plugins: [],
}
