"""REST API views for outfit wear history and insights."""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import HistoryCreateSerializer
from .services import (
    delete_history_entry,
    get_history_insights,
    list_history,
    log_outfit_worn,
)


class HistoryListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: list})
    def get(self, request):
        return Response(list_history(request.user, request=request), status=status.HTTP_200_OK)

    @extend_schema(request=HistoryCreateSerializer, responses={201: dict})
    def post(self, request):
        serializer = HistoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = log_outfit_worn(request.user, **serializer.validated_data, request=request)
        return Response(data, status=status.HTTP_201_CREATED)


class HistoryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={204: None})
    def delete(self, request, history_id: int):
        delete_history_entry(request.user, history_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class HistoryInsightsView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(get_history_insights(request.user, request=request), status=status.HTTP_200_OK)
