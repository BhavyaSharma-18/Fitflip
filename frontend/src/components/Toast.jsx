import React, { useEffect, useRef } from "react";
import { toast } from "@/components/liquid-glass/glass-toast";

export function Toast({ message, tone = "info", onDismiss }) {
  const lastShownRef = useRef(null);

  useEffect(() => {
    if (!message) {
      lastShownRef.current = null;
      return;
    }
    const key = `${tone}:${message}`;
    if (lastShownRef.current === key) return;
    lastShownRef.current = key;

    const fn =
      tone === "success"
        ? toast.success
        : tone === "warning"
          ? toast.warning
          : tone === "danger"
            ? toast.error
            : toast.info;

    fn(message, {
      onDismiss: () => onDismiss?.(),
    });
  }, [message, tone, onDismiss]);

  return null;
}
