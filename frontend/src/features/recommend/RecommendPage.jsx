import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RefreshCw, Shirt, Sparkles } from "lucide-react";
import {
  Button,
  Card,
  Chip,
  EmptyState,
  OutfitCard,
  Skeleton,
  Toast,
  WeatherChips,
} from "../../components";
import { GlassActionButton } from "@/components/liquid-glass";
import { apiRequest } from "../../api/client";
import { strings } from "../../content/strings";

const OCCASIONS = ["Casual", "College", "Office", "Party", "Formal", "Sports"];

export function RecommendPage() {
  const queryClient = useQueryClient();
  const [occasion, setOccasion] = useState("Casual");
  const [weather, setWeather] = useState("moderate");
  const [rainy, setRainy] = useState(false);
  const [tempC, setTempC] = useState("");
  const [excluded, setExcluded] = useState([]);
  const [busyId, setBusyId] = useState(null);
  const [toast, setToast] = useState(null);

  const params = new URLSearchParams({
    occasion,
    weather,
    ...(rainy ? { rainy: "true" } : {}),
    ...(tempC !== "" ? { temp_c: tempC } : {}),
    ...(excluded.length ? { exclude: excluded.join(",") } : {}),
  }).toString();

  const recQuery = useQuery({
    queryKey: ["recommend", params],
    queryFn: () => apiRequest(`outfits/recommend?${params}`),
  });

  const handleFeedback = async (outfitId, value) => {
    setBusyId(outfitId);
    try {
      await apiRequest(`outfits/${outfitId}/feedback`, {
        method: "POST",
        body: JSON.stringify({ value }),
      });
      setToast({
        tone: "success",
        message: value === "like" ? "Liked! We will favour similar looks." : "Noted — we will adjust future picks.",
      });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setBusyId(null);
    }
  };

  const handleSave = async (outfitId) => {
    setBusyId(outfitId);
    try {
      await apiRequest("outfits", {
        method: "POST",
        body: JSON.stringify({ outfit_id: outfitId }),
      });
      queryClient.invalidateQueries({ queryKey: ["outfits"] });
      setToast({ tone: "success", message: strings.recommend.outfitSaved });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setBusyId(null);
    }
  };

  const handleMarkWorn = async (outfitId) => {
    setBusyId(outfitId);
    try {
      const weatherNote = tempC !== "" ? `${tempC}°C` : weather;
      await apiRequest("history", {
        method: "POST",
        body: JSON.stringify({
          outfit_id: outfitId,
          weather_note: weatherNote,
          occasion,
        }),
      });
      queryClient.invalidateQueries({ queryKey: ["history"] });
      queryClient.invalidateQueries({ queryKey: ["history-insights"] });
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "success", message: strings.recommend.outfitWorn });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setBusyId(null);
    }
  };

  const handleRegenerate = () => {
    const currentSigs = (recQuery.data?.outfits || []).map((o) => o.signature).filter(Boolean);
    setExcluded((prev) => [...new Set([...prev, ...currentSigs])]);
  };

  const outfits = recQuery.data?.outfits || [];
  const missingMsg = recQuery.data?.message;

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-medium text-ink">{strings.recommend.title}</h1>
          <p className="text-sm text-muted mt-1">{strings.recommend.subtitle}</p>
        </div>
        {outfits.length > 0 ? (
          <GlassActionButton
            material="tinted"
            size="lg"
            className="bg-accent text-accent-contrast"
            pendingLabel="Refreshing"
            successLabel="Updated"
            resetAfter={1200}
            onAction={async () => {
              handleRegenerate();
              await recQuery.refetch();
            }}
          >
            Regenerate
          </GlassActionButton>
        ) : null}
      </header>

      <Card className="flex flex-col gap-5">
        <div className="flex flex-col gap-2">
          <span className="text-sm font-medium text-ink">{strings.recommend.occasionLabel}</span>
          <div className="flex flex-wrap gap-2" role="group" aria-label="Occasion">
            {OCCASIONS.map((occ) => (
              <Chip
                key={occ}
                selected={occasion === occ}
                onClick={() => {
                  setOccasion(occ);
                  setExcluded([]);
                }}
              >
                {occ}
              </Chip>
            ))}
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <span className="text-sm font-medium text-ink">{strings.recommend.weatherLabel}</span>
          <WeatherChips
            weather={weather}
            onWeatherChange={(w) => {
              setWeather(w);
              setExcluded([]);
            }}
            rainy={rainy}
            onRainyChange={(r) => {
              setRainy(r);
              setExcluded([]);
            }}
            tempC={tempC}
            onTempChange={(t) => {
              setTempC(t);
              setExcluded([]);
            }}
          />
        </div>
      </Card>

      {recQuery.isLoading ? (
        <div className="flex flex-col gap-4">
          <Skeleton className="h-56 w-full rounded-card" />
          <Skeleton className="h-56 w-full rounded-card" />
        </div>
      ) : outfits.length === 0 ? (
        <EmptyState
          icon={Shirt}
          title={strings.recommend.emptyTitle}
          description={missingMsg || strings.recommend.emptyDescription}
          action={
            excluded.length > 0 ? (
              <Button variant="secondary" onClick={() => setExcluded([])}>
                {strings.recommend.showAllBtn}
              </Button>
            ) : (
              <Link to="/upload">
                <Button variant="primary">
                  <Sparkles className="w-4 h-4" aria-hidden="true" />
                  {strings.recommend.addMissingBtn}
                </Button>
              </Link>
            )
          }
        />
      ) : (
        <div className="flex flex-col gap-4">
          {outfits.map((outfit) => (
            <OutfitCard
              key={outfit.outfit_id}
              outfit={outfit}
              busy={busyId === outfit.outfit_id}
              onLike={() => handleFeedback(outfit.outfit_id, "like")}
              onDislike={() => handleFeedback(outfit.outfit_id, "dislike")}
              onSave={() => handleSave(outfit.outfit_id)}
              onMarkWorn={() => handleMarkWorn(outfit.outfit_id)}
            />
          ))}
        </div>
      )}

      <Toast message={toast?.message} tone={toast?.tone} onDismiss={() => setToast(null)} />
    </div>
  );
}
