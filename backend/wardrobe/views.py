"""Wardrobe REST API views."""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.providers import AIProviderError
from .image_utils import ImageValidationError
from .serializers import ClothingUpdateSerializer
from .services import (
    delete_clothing_item,
    get_owned_clothing,
    list_clothing_items,
    redescribe_clothing_item,
    serialize_clothing,
    update_clothing_item,
    upload_and_describe_clothing,
)


class ClothingListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: list})
    def get(self, request):
        items = list_clothing_items(request.user, request.query_params, request=request)
        return Response(items, status=status.HTTP_200_OK)

    @extend_schema(responses={201: dict})
    def post(self, request):
        self.parser_classes = [MultiPartParser]
        uploaded = request.FILES.get("image")
        if uploaded is None:
            return Response(
                {"detail": "Please attach an image file under the 'image' field."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            data = upload_and_describe_clothing(request.user, uploaded, request=request)
        except ImageValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data, status=status.HTTP_201_CREATED)


class ClothingDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request, clothing_id: int):
        item = get_owned_clothing(request.user, clothing_id)
        return Response(serialize_clothing(item, request=request), status=status.HTTP_200_OK)

    @extend_schema(request=ClothingUpdateSerializer, responses={200: dict})
    def put(self, request, clothing_id: int):
        serializer = ClothingUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = update_clothing_item(
            request.user, clothing_id, serializer.validated_data, request=request
        )
        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(responses={204: None})
    def delete(self, request, clothing_id: int):
        delete_clothing_item(request.user, clothing_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ClothingRedescribeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def post(self, request, clothing_id: int):
        try:
            data = redescribe_clothing_item(request.user, clothing_id, request=request)
        except AIProviderError as exc:
            return Response({"detail": exc.message, "code": exc.code}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data, status=status.HTTP_200_OK)
