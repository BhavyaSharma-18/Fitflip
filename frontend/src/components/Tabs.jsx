import React from "react";

export function Tabs({ tabs, activeId, onChange }) {
  return (
    <div role="tablist" className="flex flex-wrap gap-2 border-b border-border pb-2">
      {tabs.map((tab) => {
        const selected = tab.id === activeId;
        return (
          <button
            key={tab.id}
            role="tab"
            type="button"
            aria-selected={selected}
            onClick={() => onChange(tab.id)}
            className={`min-h-[44px] px-4 py-2 rounded-control text-sm font-medium transition-colors duration-fast ${
              selected
                ? "bg-accent text-accent-contrast"
                : "text-muted hover:bg-surface-subtle hover:text-ink"
            }`}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}
