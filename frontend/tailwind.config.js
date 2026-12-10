/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        bg: "var(--ff-bg)",
        surface: "var(--ff-surface)",
        "surface-subtle": "var(--ff-surface-subtle)",
        ink: "var(--ff-ink)",
        muted: "var(--ff-muted)",
        border: "var(--ff-border)",
        accent: "var(--ff-accent)",
        "accent-contrast": "var(--ff-accent-contrast)",
        success: "var(--ff-success)",
        warning: "var(--ff-warning)",
        danger: "var(--ff-danger)",
      },
      fontFamily: {
        display: ["var(--ff-font-display)"],
        sans: ["var(--ff-font-sans)"],
      },
      borderRadius: {
        card: "var(--ff-radius-card)",
        pill: "var(--ff-radius-pill)",
        control: "var(--ff-radius-control)",
      },
      transitionDuration: {
        fast: "var(--ff-motion-fast)",
        base: "var(--ff-motion-base)",
      },
    },
  },
  plugins: [],
};
