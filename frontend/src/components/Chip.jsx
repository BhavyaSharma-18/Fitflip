import React from "react";
import { X } from "lucide-react";

export function Chip({
  children,
  selected = false,
  onClick,
  onRemove,
  className = "",
  ...props
}) {
  const base =
    "inline-flex items-center gap-1.5 min-h-[36px] px-3.5 py-1.5 rounded-pill text-sm font-medium border transition-colors duration-fast ease-out";
  const stateClass = selected
    ? "bg-accent text-accent-contrast border-accent"
    : "bg-surface text-ink border-border hover:bg-surface-subtle";

  if (onClick) {
    return (
      <button
        type="button"
        onClick={onClick}
        aria-pressed={selected}
        className={`${base} ${stateClass} ${className}`}
        {...props}
      >
        {children}
      </button>
    );
  }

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
