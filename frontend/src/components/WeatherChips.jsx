import React from "react";
import { GlassTabs } from "@/components/liquid-glass";
import { Switch } from "@/components/liquid-glass/controls/Switch";
import { GlassInput } from "@/components/liquid-glass/glass-input";
import { strings } from "../content/strings";

const BANDS = [
  { value: "hot", label: strings.weather.hot },
  { value: "warm", label: strings.weather.warm },
  { value: "moderate", label: strings.weather.moderate },
  { value: "cold", label: strings.weather.cold },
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
      <div className="flex flex-wrap items-center gap-3">
        <GlassTabs
          aria-label="Weather condition"
          size="md"
          value={weather}
          onValueChange={onWeatherChange}
          highlightClassName="bg-accent text-accent-contrast"
          options={BANDS}
        />
        {onRainyChange ? (
          <Switch
            checked={rainy}
            onChange={onRainyChange}
            label={strings.weather.rainy}
            color="#2563EB"
            size="md"
          />
        ) : null}
      </div>
      {onTempChange ? (
        <div className="flex items-center gap-3 max-w-xs">
          <label htmlFor="weather-temp-c" className="text-xs font-medium text-muted whitespace-nowrap">
            {strings.weather.tempLabel}
          </label>
          <GlassInput
            id="weather-temp-c"
            size="md"
            type="number"
            value={tempC}
            onValueChange={onTempChange}
            placeholder={strings.weather.tempPlaceholder}
            className="!w-32"
          />
        </div>
      ) : null}
    </div>
  );
}
