import React from "react";
import { X } from "lucide-react";
import { GlassButton } from "@/components/liquid-glass";

export function Chip({
  children,
  selected = false,
  onClick,
  onRemove,
  className = "",
  ...props
}) {
  if (onClick) {
    return (
      <GlassButton
        type="button"
        size="md"
        material={selected ? "tinted" : "clear"}
        onClick={onClick}
        aria-pressed={selected}
        className={`${selected ? "bg-accent text-accent-contrast" : "text-ink"} ${className}`}
        {...props}
      >
        {children}
      </GlassButton>
    );
  }

  const base =
    "inline-flex items-center gap-1.5 min-h-[38px] px-3.5 py-1.5 rounded-pill text-sm font-medium border backdrop-blur-md transition-all duration-fast ease-out";
  const stateClass = selected
    ? "bg-accent text-accent-contrast border-accent shadow-sm"
    : "bg-white/60 dark:bg-white/10 text-ink border-border hover:bg-white/85 dark:hover:bg-white/15";

  return (
    <span className={`${base} ${stateClass} ${className}`} {...props}>
      {children}
      {onRemove ? (
        <button
          type="button"
          onClick={onRemove}
          aria-label="Remove"
          className="ml-1 rounded-pill p-0.5 hover:opacity-75"
        >
          <X className="w-3.5 h-3.5" aria-hidden="true" />
        </button>
      ) : null}
    </span>
  );
}
