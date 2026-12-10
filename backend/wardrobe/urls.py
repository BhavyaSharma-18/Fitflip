"""URL routes for wardrobe app."""
from django.urls import path

from .views import ClothingDetailView, ClothingListCreateView, ClothingRedescribeView

urlpatterns = [
    path("clothes", ClothingListCreateView.as_view(), name="clothes-list-create"),
    path("clothes/<int:clothing_id>", ClothingDetailView.as_view(), name="clothes-detail"),
    path(
        "clothes/<int:clothing_id>/redescribe",
        ClothingRedescribeView.as_view(),
        name="clothes-redescribe",
    ),
]
