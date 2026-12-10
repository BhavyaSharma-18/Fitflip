import React from "react";
import { Bookmark, Check, ThumbsDown, ThumbsUp } from "lucide-react";
import { Card } from "./Card";
import { Button } from "./Button";

export function OutfitCard({
  outfit,
  onLike,
  onDislike,
  onSave,
  onMarkWorn,
  busy = false,
}) {
  return (
    <Card className="flex flex-col gap-4">
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {(outfit.items || []).map((item) => (
          <div key={item.clothing_id} className="flex flex-col gap-1">
            <div className="aspect-[3/4] rounded-control bg-surface-subtle overflow-hidden border border-border">
              {item.image_url ? (
                <img
                  src={item.image_url}
                  alt={item.ai_description || item.name || item.category}
                  className="w-full h-full object-cover"
                />
              ) : null}
            </div>
            <span className="text-xs font-medium text-ink truncate">
              {item.name || item.category}
            </span>
          </div>
        ))}
      </div>

      {outfit.explanation ? (
        <p className="text-sm text-muted">{outfit.explanation}</p>
      ) : null}

      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-border">
        <div className="flex items-center gap-2">
          {onLike ? (
            <Button variant="ghost" onClick={onLike} disabled={busy} aria-label="Like outfit">
              <ThumbsUp className="w-4 h-4" aria-hidden="true" />
            </Button>
          ) : null}
          {onDislike ? (
            <Button variant="ghost" onClick={onDislike} disabled={busy} aria-label="Dislike outfit">
              <ThumbsDown className="w-4 h-4" aria-hidden="true" />
            </Button>
          ) : null}
          {onSave ? (
            <Button variant="secondary" onClick={onSave} disabled={busy}>
              <Bookmark className="w-4 h-4" aria-hidden="true" />
              Save
            </Button>
          ) : null}
        </div>
        {onMarkWorn ? (
          <Button variant="primary" onClick={onMarkWorn} disabled={busy}>
            <Check className="w-4 h-4" aria-hidden="true" />
            Wear today
          </Button>
        ) : null}
      </div>
    </Card>
  );
}
