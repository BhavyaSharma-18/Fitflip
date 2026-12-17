import React from "react";
import { GlassInput } from "@/components/liquid-glass/glass-input";

export function FormField({
  id,
  label,
  error,
  helper,
  required = false,
  className = "",
  children,
  onChange,
  onValueChange,
  ...inputProps
}) {
  const errorId = error ? `${id}-error` : undefined;
  const helperId = helper ? `${id}-helper` : undefined;

  const handleValueChange = (nextVal) => {
    if (onValueChange) onValueChange(nextVal);
    if (onChange) {
      onChange({ target: { value: nextVal, id, name: inputProps.name } });
    }
  };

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
        <GlassInput
          id={id}
          size="lg"
          required={required}
          aria-invalid={Boolean(error)}
          aria-describedby={[errorId, helperId].filter(Boolean).join(" ") || undefined}
          onValueChange={handleValueChange}
          className={`!w-full ${error ? "!border-danger" : ""}`}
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
