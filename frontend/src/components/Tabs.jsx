import React from "react";
import { GlassTabs } from "@/components/liquid-glass";

export function Tabs({ tabs, activeId, onChange, ariaLabel = "Navigation tabs", size = "lg" }) {
  const options = tabs.map((tab) => ({
    value: tab.id,
    label: tab.label,
  }));

  return (
    <GlassTabs
      aria-label={ariaLabel}
      options={options}
      value={activeId}
      onValueChange={onChange}
      size={size}
      highlightClassName="bg-accent text-accent-contrast"
    />
  );
}
