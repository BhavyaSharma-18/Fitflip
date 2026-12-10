import React from "react";
import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";

const TONE = {
  success: { icon: CheckCircle2, border: "border-success", text: "text-success" },
  warning: { icon: AlertCircle, border: "border-warning", text: "text-warning" },
  danger: { icon: AlertCircle, border: "border-danger", text: "text-danger" },
  info: { icon: Info, border: "border-border", text: "text-ink" },
};

export function Toast({ message, tone = "info", onDismiss }) {
  if (!message) return null;
  const cfg = TONE[tone] || TONE.info;
  const Icon = cfg.icon;

  return (
    <div
      role="status"
      aria-live="polite"
      className={`fixed bottom-20 md:bottom-6 right-4 z-50 max-w-sm bg-surface border ${cfg.border} rounded-card px-4 py-3 shadow-md flex items-center gap-3`}
    >
      <Icon className={`w-5 h-5 shrink-0 ${cfg.text}`} aria-hidden="true" />
      <p className="text-sm text-ink flex-1">{message}</p>
      {onDismiss ? (
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Dismiss notification"
          className="min-w-[36px] min-h-[36px] flex items-center justify-center text-muted hover:text-ink"
        >
          <X className="w-4 h-4" aria-hidden="true" />
        </button>
      ) : null}
    </div>
  );
}
