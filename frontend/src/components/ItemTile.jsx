import React from "react";
import { Card } from "./Card";

export function ItemTile({ item, onClick }) {
  return (
    <Card
      padding="p-0"
      className="overflow-hidden cursor-pointer hover:border-accent transition-colors duration-fast"
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onClick?.();
        }
      }}
    >
      <div className="aspect-[3/4] bg-surface-subtle overflow-hidden">
        {item.image_url ? (
          <img
            src={item.image_url}
            alt={item.ai_description || item.name || item.category}
            className="w-full h-full object-cover"
            loading="lazy"
          />
        ) : null}
      </div>
      <div className="p-3 flex flex-col gap-1">
        <div className="flex items-center justify-between gap-2">
          <span className="text-sm font-medium text-ink truncate">
            {item.name || item.category}
          </span>
          <span className="text-xs text-muted shrink-0">{item.wear_count ?? 0}x</span>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-muted">
          {item.color_hex ? (
            <span
              className="inline-block w-3 h-3 rounded-pill border border-border shrink-0"
              style={{ backgroundColor: item.color_hex }}
              aria-hidden="true"
            />
          ) : null}
          <span className="truncate">
            {item.category} · {item.color}
          </span>
        </div>
      </div>
    </Card>
  );
}
