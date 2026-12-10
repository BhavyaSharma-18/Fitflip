import React from "react";
import { Card } from "./Card";

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <Card className="text-center py-10 px-6 flex flex-col items-center gap-3">
      {Icon ? (
        <div className="w-12 h-12 rounded-pill bg-surface-subtle flex items-center justify-center text-muted">
          <Icon className="w-6 h-6" aria-hidden="true" />
        </div>
      ) : null}
      <h3 className="text-lg font-medium text-ink">{title}</h3>
      {description ? <p className="text-sm text-muted max-w-md">{description}</p> : null}
      {action ? <div className="mt-2">{action}</div> : null}
    </Card>
  );
}
