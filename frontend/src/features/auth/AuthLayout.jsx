import React from "react";
import { Card } from "../../components";
import { strings } from "../../content/strings";

export function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="min-h-screen bg-bg text-ink flex flex-col items-center justify-center px-4 py-10">
      <div className="w-full max-w-md flex flex-col gap-6">
        <div className="text-center">
          <p className="font-display text-3xl font-semibold text-ink tracking-tight">
            {strings.appName}
          </p>
          <p className="text-sm text-muted mt-1">{strings.tagline}</p>
        </div>

        <Card className="flex flex-col gap-5">
          <div>
            <h1 className="text-2xl font-medium text-ink">{title}</h1>
            {subtitle ? <p className="text-sm text-muted mt-1">{subtitle}</p> : null}
          </div>
          {children}
        </Card>
      </div>
    </div>
  );
}
