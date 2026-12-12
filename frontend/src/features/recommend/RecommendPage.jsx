import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RefreshCw, Shirt, Sparkles } from "lucide-react";
import {
  Button,
  Card,
  EmptyState,
  OutfitCard,
  Skeleton,
  Toast,
  WeatherChips,
} from "../../components";
import { GlassActionButton, GlassTabs } from "@/components/liquid-glass";
import { apiRequest } from "../../api/client";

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
      setToast({ tone: "success", message: "Outfit saved." });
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
      setToast({ tone: "success", message: "Logged as worn today!" });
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
          <h1 className="text-3xl font-medium text-ink">Outfit Recommendations</h1>
          <p className="text-sm text-muted mt-1">
            Ranked locally from your wardrobe descriptions, colour harmony, weather, and wear history.
          </p>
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
          <span className="text-sm font-medium text-ink">Occasion</span>
          <div className="overflow-x-auto pb-1">
            <GlassTabs
              aria-label="Occasion"
              size="md"
              value={occasion}
              onValueChange={(occ) => {
                setOccasion(occ);
                setExcluded([]);
              }}
              highlightClassName="bg-accent text-accent-contrast"
              options={OCCASIONS.map((occ) => ({ value: occ, label: occ }))}
            />
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <span className="text-sm font-medium text-ink">Weather</span>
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
          title="Cannot build an outfit yet"
          description={missingMsg || "Add more items or try clearing your regenerate exclusions."}
          action={
            excluded.length > 0 ? (
              <Button variant="secondary" onClick={() => setExcluded([])}>
                Show all combinations
              </Button>
            ) : (
              <Link to="/upload">
                <Button variant="primary">
                  <Sparkles className="w-4 h-4" aria-hidden="true" />
                  Add missing item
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
