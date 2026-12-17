import React from "react";
import { Moon, Sparkles, Sun } from "lucide-react";
import { GlassButton } from "@/components/liquid-glass";
import { Card } from "../../components";
import { strings } from "../../content/strings";
import { useTheme } from "../../design/ThemeContext";

export function AuthLayout({ title, subtitle, children }) {
  const { theme, toggleTheme } = useTheme();
  return (
    <div className="min-h-screen text-ink flex flex-col items-center justify-center px-4 py-10 relative">
      <div className="fixed top-4 right-4 z-40">
        <GlassButton
          material="clear"
          size="md"
          onClick={toggleTheme}
          aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
          className="w-10 !px-0"
          title={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
        >
          {theme === "dark" ? (
            <Sun className="w-4 h-4" aria-hidden="true" />
          ) : (
            <Moon className="w-4 h-4" aria-hidden="true" />
          )}
        </GlassButton>
      </div>
      <div className="w-full max-w-md flex flex-col gap-6">
        <div className="flex flex-col items-center text-center gap-2">
          <div className="inline-flex items-center gap-2.5">
            <span className="inline-flex items-center justify-center w-10 h-10 rounded-full bg-accent text-accent-contrast shadow-md">
              <Sparkles className="w-5 h-5" aria-hidden="true" />
            </span>
            <p className="font-display text-3xl font-bold text-ink tracking-tight">
              {strings.appName}
            </p>
          </div>
          <p className="text-sm text-muted">{strings.tagline}</p>
        </div>

        <Card className="flex flex-col gap-5 p-6 sm:p-7">
          <div>
            <h1 className="text-2xl font-semibold text-ink">{title}</h1>
            {subtitle ? <p className="text-sm text-muted mt-1">{subtitle}</p> : null}
          </div>
          {children}
        </Card>
      </div>
    </div>
  );
}
