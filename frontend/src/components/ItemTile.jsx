import React from "react";
import { Card } from "./Card";

export function ItemTile({ item, onClick }) {
  return (
    <Card
      padding="p-0"
      className="group overflow-hidden cursor-pointer hover:border-accent/60 hover:shadow-[0_14px_34px_rgba(37,99,235,0.12)] transition-all duration-base"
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
      <div className="relative aspect-[3/4] bg-surface-subtle overflow-hidden">
        {item.image_url ? (
          <img
            src={item.image_url}
            alt={item.ai_description || item.name || item.category}
            className="w-full h-full object-cover transition-transform duration-base group-hover:scale-[1.03]"
            loading="lazy"
          />
        ) : null}
        <span className="absolute top-2.5 right-2.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-black/55 text-white backdrop-blur-md">
          {item.wear_count ?? 0}x
        </span>
      </div>
      <div className="p-3.5 flex flex-col gap-1.5">
        <span className="text-sm font-semibold text-ink truncate">
          {item.name || item.category}
        </span>
        <div className="flex items-center gap-2 text-xs text-muted">
          {item.color_hex ? (
            <span
              className="inline-block w-3 h-3 rounded-full border border-black/15 dark:border-white/20 shrink-0"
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
