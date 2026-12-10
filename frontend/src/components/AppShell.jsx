import React from "react";
import { NavLink } from "react-router-dom";
import { LogOut } from "lucide-react";
import { NAV_ITEMS } from "../config/features";
import { strings } from "../content/strings";

export function AppShell({ user, onSignOut, children }) {
  const navItems = NAV_ITEMS.filter((item) => item.showInNav);

  return (
    <div className="min-h-screen bg-bg text-ink flex flex-col md:flex-row">
      {/* Desktop Side Rail */}
      <aside
        aria-label="Primary navigation"
        className="hidden md:flex md:w-60 md:flex-col md:fixed md:inset-y-0 bg-surface border-r border-border p-4 justify-between"
      >
        <div className="flex flex-col gap-6">
          <div className="px-2 pt-2">
            <span className="font-display text-2xl font-semibold text-ink tracking-tight">
              {strings.appName}
            </span>
            {user?.name ? (
              <p className="text-xs text-muted mt-0.5 truncate">{user.name}</p>
            ) : null}
          </div>

          <nav className="flex flex-col gap-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.id}
                  to={item.path}
                  end={item.path === "/"}
                  className={({ isActive }) =>
                    `min-h-[44px] flex items-center gap-3 px-3 py-2.5 rounded-control text-sm font-medium transition-colors duration-fast ${
                      isActive
                        ? "bg-accent text-accent-contrast"
                        : "text-muted hover:bg-surface-subtle hover:text-ink"
                    }`
                  }
                >
                  <Icon className="w-5 h-5 shrink-0" aria-hidden="true" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        <button
          type="button"
          onClick={onSignOut}
          className="min-h-[44px] flex items-center gap-3 px-3 py-2.5 rounded-control text-sm font-medium text-muted hover:bg-surface-subtle hover:text-ink transition-colors duration-fast"
        >
          <LogOut className="w-5 h-5 shrink-0" aria-hidden="true" />
          <span>{strings.nav.signOut}</span>
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 md:pl-60 pb-20 md:pb-8">
        <div className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </div>
      </main>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="md:hidden fixed bottom-0 inset-x-0 z-40 bg-surface border-t border-border flex items-center justify-around px-1 py-1"
      >
        {navItems.slice(0, 5).map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.id}
              to={item.path}
              end={item.path === "/"}
              className={({ isActive }) =>
                `min-w-[44px] min-h-[44px] flex flex-col items-center justify-center gap-0.5 px-2 py-1 rounded-control text-[11px] font-medium ${
                  isActive ? "text-accent" : "text-muted"
                }`
              }
            >
              <Icon className="w-5 h-5" aria-hidden="true" />
              <span className="truncate max-w-[56px]">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
