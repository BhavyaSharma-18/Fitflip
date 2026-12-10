"""Authentication, Profile, and AI Settings API views for FitFlip."""
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    AISettingsUpdateSerializer,
    ChangePasswordSerializer,
    DeleteAccountSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
)
from .services import (
    AccountLockedError,
    AccountValidationError,
    AuthenticationFailedError,
    authenticate_user,
    change_password,
    confirm_password_reset,
    delete_account,
    delete_ai_key,
    export_user_data,
    get_ai_settings,
    get_profile,
    issue_tokens_for_user,
    register_user,
    request_password_reset,
    test_ai_settings,
    update_ai_settings,
    update_profile,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=RegisterSerializer, responses={201: dict})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payload = register_user(**serializer.validated_data)
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(payload, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=LoginSerializer, responses={200: dict})
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payload = authenticate_user(**serializer.validated_data)
        except AccountLockedError as exc:
            return Response(
                {"detail": str(exc), "locked_until": exc.locked_until.isoformat()},
                status=status.HTTP_423_LOCKED,
            )
        except AuthenticationFailedError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(payload, status=status.HTTP_200_OK)


class DemoLoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: dict})
    def post(self, request):
        from .demo import seed_demo_account

        user = seed_demo_account()
        return Response(issue_tokens_for_user(user), status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=PasswordResetRequestSerializer, responses={200: dict})
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_password_reset(serializer.validated_data["email"])
        return Response(
            {"detail": "If an account exists for that email, a reset link has been sent."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(request=PasswordResetConfirmSerializer, responses={200: dict})
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            confirm_password_reset(**serializer.validated_data)
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"detail": "Your password has been reset. You can now sign in."},
            status=status.HTTP_200_OK,
        )


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(get_profile(request.user), status=status.HTTP_200_OK)

    @extend_schema(request=ProfileUpdateSerializer, responses={200: dict})
    def put(self, request):
        serializer = ProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            data = update_profile(request.user, **serializer.validated_data)
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(request=DeleteAccountSerializer, responses={204: None})
    def delete(self, request):
        serializer = DeleteAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            delete_account(request.user, confirmation=serializer.validated_data["confirmation"])
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=ChangePasswordSerializer, responses={200: dict})
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            change_password(request.user, **serializer.validated_data)
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Password updated successfully."}, status=status.HTTP_200_OK)


class ProfileExportView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(export_user_data(request.user), status=status.HTTP_200_OK)


class AISettingsView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(get_ai_settings(request.user), status=status.HTTP_200_OK)

    @extend_schema(request=AISettingsUpdateSerializer, responses={200: dict})
    def put(self, request):
        serializer = AISettingsUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            data = update_ai_settings(request.user, **serializer.validated_data)
        except AccountValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data, status=status.HTTP_200_OK)


class AISettingsTestView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def post(self, request):
        ok, message = test_ai_settings(request.user)
        if ok:
            return Response({"ok": True, "detail": message}, status=status.HTTP_200_OK)
        return Response({"ok": False, "detail": message}, status=status.HTTP_400_BAD_REQUEST)


class AISettingsKeyDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def delete(self, request):
        return Response(delete_ai_key(request.user), status=status.HTTP_200_OK)
