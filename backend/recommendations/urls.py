"""URL routes for recommendations app."""
from django.urls import path

from .views import OutfitFeedbackView, OutfitListCreateView, OutfitRecommendView

urlpatterns = [
    path("outfits/recommend", OutfitRecommendView.as_view(), name="outfits-recommend"),
    path("outfits", OutfitListCreateView.as_view(), name="outfits-list-create"),
    path("outfits/<int:outfit_id>/feedback", OutfitFeedbackView.as_view(), name="outfits-feedback"),
]
