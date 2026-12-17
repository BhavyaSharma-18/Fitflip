import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { LogOut, Moon, Sparkles, Sun } from "lucide-react";
import {
  GlassButton,
  GlassButtonGroup,
  GlassButtonGroupItem,
  GlassTabs,
} from "@/components/liquid-glass";
import { NAV_ITEMS } from "../config/features";
import { strings } from "../content/strings";
import { useTheme } from "../design/ThemeContext";

export function AppShell({ user, onSignOut, children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const navItems = NAV_ITEMS.filter((item) => item.showInNav);

  const activeItem =
    navItems.find((item) =>
      item.path === "/"
        ? location.pathname === "/"
        : location.pathname.startsWith(item.path)
    ) || navItems[0];

  return (
    <div className="min-h-screen text-ink flex flex-col">
      {/* Top Floating Liquid Glass Navigation Bar */}
      <header className="sticky top-0 z-40 px-4 sm:px-6 pt-3 pb-2">
        <div className="max-w-[1280px] mx-auto flex items-center justify-between gap-3">
          {/* Brand */}
          <button
            type="button"
            onClick={() => navigate("/")}
            className="flex items-center gap-2.5 text-left rounded-full px-2 py-1 hover:opacity-90 transition-opacity"
          >
            <span className="inline-flex items-center justify-center w-9 h-9 rounded-full bg-accent text-accent-contrast shadow-sm">
              <Sparkles className="w-4 h-4" aria-hidden="true" />
            </span>
            <span className="font-display text-xl font-bold text-ink tracking-tight">
              {strings.appName}
            </span>
          </button>

          {/* Desktop Center GlassTabs */}
          <div className="hidden md:flex items-center">
            <GlassTabs
              aria-label="Primary navigation"
              size="lg"
              value={activeItem.id}
              onValueChange={(id) => {
                const target = navItems.find((n) => n.id === id);
                if (target) navigate(target.path);
              }}
              highlightClassName="bg-accent text-accent-contrast"
              options={navItems.map((item) => {
                const Icon = item.icon;
                return {
                  value: item.id,
                  label: item.label,
                  icon: <Icon className="w-4 h-4" aria-hidden="true" />,
                };
              })}
            />
          </div>

          {/* Right User Pill + Theme Toggle + Sign Out */}
          <div className="flex items-center gap-2">
            {user?.name ? (
              <span className="hidden lg:inline-flex items-center h-10 px-3.5 rounded-full bg-surface border border-border text-xs font-medium text-muted backdrop-blur-md">
                {user.name}
              </span>
            ) : null}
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
            <GlassButton
              material="clear"
              size="md"
              onClick={onSignOut}
              aria-label={strings.nav.signOut}
              className="w-10 !px-0"
              title={strings.nav.signOut}
            >
              <LogOut className="w-4 h-4" aria-hidden="true" />
            </GlassButton>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 pb-24 md:pb-12">
        <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </div>
      </main>

      {/* Mobile Floating Liquid Glass Bottom Dock */}
      <nav
        aria-label="Mobile navigation"
        className="md:hidden fixed bottom-3 inset-x-3 z-40 flex justify-center pointer-events-none"
      >
        <div className="pointer-events-auto">
          <GlassButtonGroup
            aria-label="Mobile navigation"
            size="lg"
            material="clear"
          >
            {navItems.slice(0, 5).map((item) => {
              const Icon = item.icon;
              const isActive = activeItem.id === item.id;
              return (
                <GlassButtonGroupItem
                  key={item.id}
                  onClick={() => navigate(item.path)}
                  aria-label={item.label}
                  className={isActive ? "text-accent font-semibold" : ""}
                >
                  <Icon className="w-4 h-4" aria-hidden="true" />
                </GlassButtonGroupItem>
              );
            })}
          </GlassButtonGroup>
        </div>
      </nav>
    </div>
  );
}
