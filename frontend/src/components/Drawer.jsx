import React, { useEffect } from "react";
import { X } from "lucide-react";
import { GlassButton } from "@/components/liquid-glass";

export function Drawer({ open, onClose, title, children }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e) => {
      if (e.key === "Escape") onClose?.();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-black/35 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-label={title}
    >
      <div className="bg-surface backdrop-blur-2xl border-l border-border w-full max-w-md h-full overflow-y-auto p-6 flex flex-col gap-4 shadow-2xl">
        <div className="flex items-center justify-between gap-4 border-b border-border pb-3">
          <h2 className="text-xl font-semibold text-ink">{title}</h2>
          <GlassButton
            material="clear"
            size="md"
            onClick={onClose}
            aria-label="Close drawer"
            className="w-10 !px-0"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </GlassButton>
        </div>
        <div className="flex-1">{children}</div>
      </div>
    </div>
  );
}
