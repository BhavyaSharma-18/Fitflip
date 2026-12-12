import React from "react";

export function FormField({
  id,
  label,
  error,
  helper,
  required = false,
  className = "",
  children,
  ...inputProps
}) {
  const errorId = error ? `${id}-error` : undefined;
  const helperId = helper ? `${id}-helper` : undefined;

  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      {label ? (
        <label htmlFor={id} className="text-sm font-medium text-ink">
          {label}
          {required ? <span className="text-danger ml-0.5" aria-hidden="true">*</span> : null}
        </label>
      ) : null}
      {children ? (
        children
      ) : (
        <input
          id={id}
          required={required}
          aria-invalid={Boolean(error)}
          aria-describedby={[errorId, helperId].filter(Boolean).join(" ") || undefined}
          className={`min-h-[44px] w-full px-3.5 py-2.5 rounded-control bg-white/70 dark:bg-white/10 backdrop-blur-md text-ink border text-sm placeholder:text-muted transition-colors duration-fast ${
            error ? "border-danger" : "border-border focus:border-accent"
          }`}
          {...inputProps}
        />
      )}
      {helper && !error ? (
        <p id={helperId} className="text-xs text-muted">
          {helper}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} role="alert" className="text-xs text-danger font-medium">
          {error}
        </p>
      ) : null}
    </div>
  );
}
