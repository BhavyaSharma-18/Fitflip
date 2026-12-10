import React, { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarDays, List, Trash2 } from "lucide-react";
import {
  Button,
  CalendarView,
  Card,
  EmptyState,
  ItemTile,
  Skeleton,
  Toast,
} from "../../components";
import { apiRequest } from "../../api/client";

export function HistoryPage() {
  const queryClient = useQueryClient();
  const [viewMode, setViewMode] = useState("list");
  const [toast, setToast] = useState(null);

  const historyQuery = useQuery({
    queryKey: ["history"],
    queryFn: () => apiRequest("history"),
  });

  const insightsQuery = useQuery({
    queryKey: ["history-insights"],
    queryFn: () => apiRequest("history/insights"),
  });

  const handleDelete = async (historyId) => {
    try {
      await apiRequest(`history/${historyId}`, { method: "DELETE" });
      queryClient.invalidateQueries({ queryKey: ["history"] });
      queryClient.invalidateQueries({ queryKey: ["history-insights"] });
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "info", message: "History entry removed and wear counts updated." });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    }
  };

  const entries = historyQuery.data || [];
  const insights = insightsQuery.data;

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-medium text-ink">Outfit History &amp; Insights</h1>
          <p className="text-sm text-muted mt-1">
            Track what you wear and keep your whole wardrobe in rotation.
          </p>
        </div>

        <div className="flex gap-2">
          <Button
            variant={viewMode === "list" ? "primary" : "secondary"}
            onClick={() => setViewMode("list")}
          >
            <List className="w-4 h-4" aria-hidden="true" />
            List
          </Button>
          <Button
            variant={viewMode === "calendar" ? "primary" : "secondary"}
            onClick={() => setViewMode("calendar")}
          >
            <CalendarDays className="w-4 h-4" aria-hidden="true" />
            Calendar
          </Button>
        </div>
      </header>

      {insights ? (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card>
            <p className="text-xs font-medium text-muted uppercase tracking-wide">
              90-day utilisation
            </p>
            <p className="font-display text-3xl font-semibold text-ink mt-2">
              {insights.utilisation_pct}%
            </p>
            <div className="h-2 w-full rounded-pill bg-surface-subtle mt-3 overflow-hidden">
              <div
                className="h-full bg-accent rounded-pill"
                style={{ width: `${Math.min(100, insights.utilisation_pct)}%` }}
              />
            </div>
          </Card>

          <Card>
            <p className="text-xs font-medium text-muted uppercase tracking-wide">
              Most worn item
            </p>
            <p className="text-base font-medium text-ink mt-2 truncate">
              {insights.most_worn?.[0]?.name || "—"}
            </p>
            <p className="text-xs text-muted mt-0.5">
              {insights.most_worn?.[0] ? `${insights.most_worn[0].wear_count} wears` : "No wears yet"}
            </p>
          </Card>

          <Card>
            <p className="text-xs font-medium text-muted uppercase tracking-wide">
              Unworn 60+ days
            </p>
            <p className="font-display text-3xl font-semibold text-ink mt-2">
              {insights.unworn_60_days?.length ?? 0}
            </p>
          </Card>
        </div>
      ) : null}

      {historyQuery.isLoading ? (
        <Skeleton className="h-48 w-full rounded-card" />
      ) : entries.length === 0 ? (
        <EmptyState
          icon={CalendarDays}
          title="No worn outfits logged yet"
          description="Mark an outfit as worn from Outfit Recommendations to start tracking."
        />
      ) : viewMode === "calendar" ? (
        <CalendarView entries={entries} />
      ) : (
        <div className="flex flex-col gap-3">
          {entries.map((entry) => (
            <Card key={entry.history_id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex flex-col gap-2">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-ink">{entry.worn_date}</span>
                  {entry.occasion ? (
                    <span className="text-xs px-2.5 py-0.5 rounded-pill bg-surface-subtle text-muted">
                      {entry.occasion}
                    </span>
                  ) : null}
                  {entry.weather_note ? (
                    <span className="text-xs text-muted">· {entry.weather_note}</span>
                  ) : null}
                </div>
                <div className="flex flex-wrap gap-2">
                  {(entry.items || []).map((item) => (
                    <span
                      key={item.clothing_id}
                      className="text-xs px-2.5 py-1 rounded-control bg-surface-subtle text-ink border border-border"
                    >
                      {item.name || item.category}
                    </span>
                  ))}
                </div>
              </div>
              <Button
                variant="ghost"
                onClick={() => handleDelete(entry.history_id)}
                aria-label="Delete history entry"
              >
                <Trash2 className="w-4 h-4 text-danger" aria-hidden="true" />
              </Button>
            </Card>
          ))}
        </div>
      )}

      {insights?.unworn_60_days?.length > 0 ? (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl font-medium text-ink">Unworn for 60+ days</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
            {insights.unworn_60_days.slice(0, 5).map((item) => (
              <ItemTile key={item.clothing_id} item={item} />
            ))}
          </div>
        </section>
      ) : null}

      <Toast message={toast?.message} tone={toast?.tone} onDismiss={() => setToast(null)} />
    </div>
  );
}
