import React from "react";
import { Card } from "./Card";

export function CalendarView({ entries = [], onSelectEntry }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
      {entries.map((entry) => (
        <Card
          key={entry.history_id}
          padding="p-4"
          className="cursor-pointer hover:border-accent transition-colors duration-fast"
          onClick={() => onSelectEntry?.(entry)}
        >
          <div className="flex items-center justify-between gap-2 mb-1">
            <span className="text-sm font-semibold text-ink">{entry.worn_date}</span>
            {entry.occasion ? (
              <span className="text-xs px-2.5 py-0.5 rounded-pill bg-surface-subtle text-muted">
                {entry.occasion}
              </span>
            ) : null}
          </div>
          {entry.weather_note ? (
            <p className="text-xs text-muted">{entry.weather_note}</p>
          ) : null}
        </Card>
      ))}
    </div>
  );
}
