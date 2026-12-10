import React from "react";
import { AlertTriangle, CheckCircle2 } from "lucide-react";
import { strings } from "../content/strings";

export function ConfidenceMeter({ score = 0 }) {
  const pct = Math.round(Math.max(0, Math.min(1, score)) * 100);
  const low = score < 0.7;

  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-center justify-between text-xs font-medium">
        <span className="text-muted flex items-center gap-1.5">
          {low ? (
            <AlertTriangle className="w-4 h-4 text-warning" aria-hidden="true" />
          ) : (
            <CheckCircle2 className="w-4 h-4 text-success" aria-hidden="true" />
          )}
          {strings.confidence.label}
        </span>
        <span className={low ? "text-warning" : "text-success"}>{pct}%</span>
      </div>
      <div className="h-2 w-full rounded-pill bg-surface-subtle overflow-hidden">
        <div
          className={`h-full rounded-pill transition-all duration-base ${
            low ? "bg-warning" : "bg-success"
          }`}
          style={{ width: `${pct}%` }}
        />
      </div>
      {low ? (
        <p className="text-xs text-warning">{strings.confidence.lowWarning}</p>
      ) : null}
    </div>
  );
}
