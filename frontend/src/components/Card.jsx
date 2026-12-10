import React from "react";

export function Card({ children, className = "", padding = "p-5", ...props }) {
  return (
    <div
      className={`bg-surface border border-border rounded-card ${padding} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
