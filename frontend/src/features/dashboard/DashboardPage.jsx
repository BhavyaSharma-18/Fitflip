import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { KeyRound, PlusCircle, Shirt, Sparkles } from "lucide-react";
import { Button, Card, EmptyState, OutfitCard, WeatherChips } from "../../components";
import { GlassCard } from "@/components/liquid-glass";
import { apiRequest } from "../../api/client";
import { strings } from "../../content/strings";
import { useAuth } from "../auth/AuthContext";

export function DashboardPage() {
  const { user } = useAuth();
  const [weather, setWeather] = useState("moderate");

  const aiQuery = useQuery({
    queryKey: ["ai-settings"],
    queryFn: () => apiRequest("ai-settings"),
  });

  const insightsQuery = useQuery({
    queryKey: ["history-insights"],
    queryFn: () => apiRequest("history/insights"),
  });

  const outfitsQuery = useQuery({
    queryKey: ["outfits"],
    queryFn: () => apiRequest("outfits"),
  });

  const missingKey = aiQuery.data && !aiQuery.data.has_key;
  const totalItems = insightsQuery.data?.total_items ?? 0;
  const utilisationPct = insightsQuery.data?.utilisation_pct ?? 0;
  const recentOutfits = outfitsQuery.data || [];

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-medium text-ink">
            {strings.dashboard.greeting(user?.name || "there")}
          </h1>
          <p className="text-sm text-muted mt-1">{strings.dashboard.subtitle}</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link to="/upload">
            <Button variant="secondary">
              <PlusCircle className="w-4 h-4" aria-hidden="true" />
              {strings.dashboard.addItemCta}
            </Button>
          </Link>
          <Link to={`/recommend?weather=${weather}`}>
            <Button variant="primary">
              <Sparkles className="w-4 h-4" aria-hidden="true" />
              {strings.dashboard.suggestOutfitCta}
            </Button>
          </Link>
        </div>
      </header>

      {missingKey ? (
        <Card className="border-warning/50 bg-surface-subtle flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <KeyRound className="w-5 h-5 text-warning shrink-0 mt-0.5" aria-hidden="true" />
            <div>
              <h2 className="text-base font-medium text-ink">
                {strings.dashboard.missingKeyBannerTitle}
              </h2>
              <p className="text-sm text-muted mt-0.5">
                {strings.dashboard.missingKeyBannerBody}
              </p>
            </div>
          </div>
          <Link to="/profile?tab=ai" className="shrink-0">
            <Button variant="secondary">{strings.dashboard.missingKeyBannerCta}</Button>
          </Link>
        </Card>
      ) : null}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Card>
          <p className="text-xs font-medium text-muted uppercase tracking-wide">
            {strings.dashboard.statsItemsLabel}
          </p>
          <p className="font-display text-3xl font-semibold text-ink mt-2">{totalItems}</p>
        </Card>
        <Card>
          <p className="text-xs font-medium text-muted uppercase tracking-wide">
            {strings.dashboard.statsUtilisationLabel}
          </p>
          <p className="font-display text-3xl font-semibold text-ink mt-2">{utilisationPct}%</p>
        </Card>
      </div>

      <div className="relative rounded-card overflow-hidden p-4 sm:p-6 bg-gradient-to-br from-[#DBEAFE] via-[#EDE9FE] to-[#E0F2FE] dark:from-[#172554] dark:via-[#1E1B4B] dark:to-[#0F172A] border border-border">
        <GlassCard className="rounded-card p-4 sm:p-5 flex flex-col gap-3">
          <h2 className="text-lg font-medium text-ink">{strings.dashboard.weatherTitle}</h2>
          <WeatherChips weather={weather} onWeatherChange={setWeather} />
        </GlassCard>
      </div>

      <section className="flex flex-col gap-3">
        <h2 className="text-xl font-medium text-ink">
          {strings.dashboard.recentOutfitsTitle}
        </h2>
        {recentOutfits.length === 0 ? (
          <EmptyState
            icon={Shirt}
            title={strings.common.noData}
            description={strings.dashboard.recentOutfitsEmpty}
            action={
              <Link to="/upload">
                <Button variant="primary">{strings.dashboard.addItemCta}</Button>
              </Link>
            }
          />
        ) : (
          <div className="flex flex-col gap-4">
            {recentOutfits.slice(0, 3).map((outfit) => (
              <OutfitCard key={outfit.outfit_id} outfit={outfit} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
