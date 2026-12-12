import React from "react";
import { Bookmark, Check, ThumbsDown, ThumbsUp } from "lucide-react";
import {
  GlassButtonGroup,
  GlassButtonGroupItem,
  GlassButtonGroupSeparator,
} from "@/components/liquid-glass";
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
  const hasSecondaryActions = Boolean(onLike || onDislike || onSave);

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
        {hasSecondaryActions ? (
          <GlassButtonGroup
            aria-label="Outfit actions"
            size="lg"
            material="clear"
            disabled={busy}
          >
            {onLike ? (
              <GlassButtonGroupItem onClick={onLike} aria-label="Like outfit">
                <ThumbsUp className="w-4 h-4" aria-hidden="true" />
              </GlassButtonGroupItem>
            ) : null}
            {onDislike ? (
              <GlassButtonGroupItem onClick={onDislike} aria-label="Dislike outfit">
                <ThumbsDown className="w-4 h-4" aria-hidden="true" />
              </GlassButtonGroupItem>
            ) : null}
            {(onLike || onDislike) && onSave ? <GlassButtonGroupSeparator /> : null}
            {onSave ? (
              <GlassButtonGroupItem onClick={onSave} aria-label="Save outfit">
                <Bookmark className="w-4 h-4" aria-hidden="true" />
                <span>Save</span>
              </GlassButtonGroupItem>
            ) : null}
          </GlassButtonGroup>
        ) : (
          <span />
        )}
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
