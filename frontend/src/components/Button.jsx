import React from "react";

const VARIANT_CLASSES = {
  primary:
    "bg-accent text-accent-contrast hover:opacity-90 border border-transparent",
  secondary:
    "bg-surface text-ink border border-border hover:bg-surface-subtle",
  ghost:
    "bg-transparent text-ink border border-transparent hover:bg-surface-subtle",
  danger:
    "bg-danger text-accent-contrast hover:opacity-90 border border-transparent",
};

export function Button({
  children,
  variant = "primary",
  type = "button",
  disabled = false,
  loading = false,
  className = "",
  ...props
}) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={`inline-flex items-center justify-center gap-2 min-h-[44px] px-4 py-2.5 rounded-control font-medium text-sm transition-opacity duration-fast ease-out disabled:opacity-50 disabled:cursor-not-allowed ${VARIANT_CLASSES[variant] || VARIANT_CLASSES.primary} ${className}`}
      {...props}
    >
      {loading ? <span className="inline-block w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" aria-hidden="true" /> : null}
      {children}
    </button>
  );
}
