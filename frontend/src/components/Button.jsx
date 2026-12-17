import React from "react";
import { GlassButton } from "@/components/liquid-glass";

const VARIANT_CONFIG = {
  primary: {
    material: "tinted",
    className: "bg-accent text-accent-contrast",
  },
  secondary: {
    material: "tinted",
    className: "bg-surface-subtle text-ink border border-border",
  },
  ghost: {
    material: "clear",
    className: "text-ink",
  },
  danger: {
    material: "tinted",
    className: "bg-danger text-white",
  },
};

export function Button({
  children,
  variant = "primary",
  type = "button",
  disabled = false,
  loading = false,
  size = "lg",
  className = "",
  ...props
}) {
  const cfg = VARIANT_CONFIG[variant] || VARIANT_CONFIG.primary;
  return (
    <GlassButton
      type={type}
      material={cfg.material}
      size={size}
      disabled={disabled || loading}
      className={`${cfg.className} ${className}`}
      {...props}
    >
      {loading ? (
        <span
          className="inline-block w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin"
          aria-hidden="true"
        />
      ) : null}
      {children}
    </GlassButton>
  );
}
