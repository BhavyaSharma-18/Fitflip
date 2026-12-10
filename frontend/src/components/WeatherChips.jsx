import React from "react";
import { Chip } from "./Chip";
import { strings } from "../content/strings";

const BANDS = [
  { id: "hot", label: strings.weather.hot },
  { id: "warm", label: strings.weather.warm },
  { id: "moderate", label: strings.weather.moderate },
  { id: "cold", label: strings.weather.cold },
];

export function WeatherChips({
  weather,
  onWeatherChange,
  rainy = false,
  onRainyChange,
  tempC = "",
  onTempChange,
}) {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap gap-2">
        {BANDS.map((band) => (
          <Chip
            key={band.id}
            selected={weather === band.id}
            onClick={() => onWeatherChange(band.id)}
          >
            {band.label}
          </Chip>
        ))}
        {onRainyChange ? (
          <Chip selected={rainy} onClick={() => onRainyChange(!rainy)}>
            {strings.weather.rainy}
          </Chip>
        ) : null}
      </div>
      {onTempChange ? (
        <div className="flex items-center gap-3 max-w-xs">
          <label htmlFor="weather-temp-c" className="text-xs font-medium text-muted whitespace-nowrap">
            {strings.weather.tempLabel}
          </label>
          <input
            id="weather-temp-c"
            type="number"
            value={tempC}
            onChange={(e) => onTempChange(e.target.value)}
            placeholder={strings.weather.tempPlaceholder}
            className="min-h-[44px] w-28 px-3 py-2 rounded-control bg-surface text-ink border border-border text-sm"
          />
        </div>
      ) : null}
    </div>
  );
}
