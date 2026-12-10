"""URL routes for history app."""
from django.urls import path

from .views import HistoryDetailView, HistoryInsightsView, HistoryListCreateView

urlpatterns = [
    path("history", HistoryListCreateView.as_view(), name="history-list-create"),
    path("history/<int:history_id>", HistoryDetailView.as_view(), name="history-detail"),
    path("history/insights", HistoryInsightsView.as_view(), name="history-insights"),
]
