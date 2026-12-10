"""REST API views for outfit recommendations, saving, and feedback."""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import OutfitFeedbackSerializer, OutfitSaveSerializer
from .services import (
    get_recommendations_for_user,
    list_saved_outfits,
    record_outfit_feedback,
    save_outfit_for_user,
)


class OutfitRecommendView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        occasion = request.query_params.get("occasion") or "Casual"
        weather = request.query_params.get("weather") or "moderate"
        rainy = (request.query_params.get("rainy") or "").lower() in ("1", "true", "yes")
        temp_raw = request.query_params.get("temp_c")
        temp_c = None
        if temp_raw not in (None, ""):
            try:
                temp_c = float(temp_raw)
            except ValueError:
                return Response(
                    {"detail": "temp_c must be a valid number."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        exclude_raw = request.query_params.get("exclude") or ""
        exclude_sigs = {s.strip() for s in exclude_raw.split(",") if s.strip()}

        data = get_recommendations_for_user(
            request.user,
            occasion=occasion,
            weather=weather,
            temp_c=temp_c,
            rainy=rainy,
            exclude_signatures=exclude_sigs,
            request=request,
        )
        return Response(data, status=status.HTTP_200_OK)


class OutfitListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: list})
    def get(self, request):
        return Response(list_saved_outfits(request.user, request=request), status=status.HTTP_200_OK)

    @extend_schema(request=OutfitSaveSerializer, responses={201: dict})
    def post(self, request):
        serializer = OutfitSaveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = save_outfit_for_user(
            request.user, **serializer.validated_data, request=request
        )
        return Response(data, status=status.HTTP_201_CREATED)


class OutfitFeedbackView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=OutfitFeedbackSerializer, responses={200: dict})
    def post(self, request, outfit_id: int):
        serializer = OutfitFeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = record_outfit_feedback(
            request.user, outfit_id, serializer.validated_data["value"]
        )
        return Response(data, status=status.HTTP_200_OK)
