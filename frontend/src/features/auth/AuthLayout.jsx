import React from "react";
import { Sparkles } from "lucide-react";
import { GlassBadge } from "@/components/liquid-glass";
import { Card } from "../../components";
import { strings } from "../../content/strings";

export function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="min-h-screen text-ink flex flex-col items-center justify-center px-4 py-10">
      <div className="w-full max-w-md flex flex-col gap-6">
        <div className="flex flex-col items-center text-center gap-2">
          <div className="inline-flex items-center gap-2.5">
            <span className="inline-flex items-center justify-center w-10 h-10 rounded-full bg-accent text-accent-contrast shadow-md">
              <Sparkles className="w-5 h-5" aria-hidden="true" />
            </span>
            <p className="font-display text-3xl font-bold text-ink tracking-tight">
              {strings.appName}
            </p>
            <GlassBadge>AI</GlassBadge>
          </div>
          <p className="text-sm text-muted">{strings.tagline}</p>
        </div>

        <Card className="flex flex-col gap-5 p-6 sm:p-7">
          <div>
            <h1 className="text-2xl font-semibold text-ink">{title}</h1>
            {subtitle ? <p className="text-sm text-muted mt-1">{subtitle}</p> : null}
          </div>
          {children}
        </Card>
      </div>
    </div>
  );
}
