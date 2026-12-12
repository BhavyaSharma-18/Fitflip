import React from "react";

export function Card({ children, className = "", padding = "p-5", ...props }) {
  return (
    <div
      className={`bg-surface backdrop-blur-xl border border-border rounded-card shadow-[0_8px_30px_rgba(15,23,42,0.05)] ${padding} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
