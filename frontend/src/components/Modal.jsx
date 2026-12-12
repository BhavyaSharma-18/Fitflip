import React from "react";
import {
  GlassDialog,
  GlassDialogClose,
  GlassDialogContent,
  GlassDialogTitle,
} from "@/components/liquid-glass/glass-dialog";

export function Modal({ open, onClose, title, children, footer }) {
  return (
    <GlassDialog
      open={open}
      onOpenChange={(next) => {
        if (!next) onClose?.();
      }}
    >
      <GlassDialogContent>
        <GlassDialogTitle>{title}</GlassDialogTitle>
        <div className="min-h-0 overflow-y-auto text-sm text-ink mt-2">{children}</div>
        {footer ? (
          <div className="mt-5 flex flex-wrap justify-end gap-2">
            {footer}
          </div>
        ) : (
          <div className="mt-5 flex justify-end">
            <GlassDialogClose>Close</GlassDialogClose>
          </div>
        )}
      </GlassDialogContent>
    </GlassDialog>
  );
}
