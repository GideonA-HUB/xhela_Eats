from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.models import Address
from apps.accounts.serializers import (
    AddressSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterCustomerSerializer,
    RegisterRiderSerializer,
    RegisterVendorSerializer,
    UserSerializer,
    VerifyCodeSerializer,
)
from apps.accounts.services import create_verification_code, verify_code
from apps.accounts.tokens import PhoneTokenObtainPairSerializer
from apps.riders.models import RiderProfile

User = get_user_model()


class AuthThrottle(AnonRateThrottle):
    scope = "auth"


class PhoneTokenObtainPairView(TokenObtainPairView):
    serializer_class = PhoneTokenObtainPairSerializer
    throttle_classes = [AuthThrottle]


class RegisterCustomerView(generics.CreateAPIView):
    serializer_class = RegisterCustomerSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        create_verification_code(user, "phone")
        return Response(
            {"message": "Registration successful. Verify your phone.", "user_id": str(user.id)},
            status=status.HTTP_201_CREATED,
        )


class RegisterVendorView(generics.CreateAPIView):
    serializer_class = RegisterVendorSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": "Vendor account created. Complete business profile for approval.",
                "user_id": str(user.id),
            },
            status=status.HTTP_201_CREATED,
        )


class RegisterRiderView(generics.CreateAPIView):
    serializer_class = RegisterRiderSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        RiderProfile.objects.create(user=user)
        return Response(
            {"message": "Rider registration successful. Upload documents for approval.", "user_id": str(user.id)},
            status=status.HTTP_201_CREATED,
        )


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class VerifyCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ok = verify_code(
            request.user,
            serializer.validated_data["code"],
            serializer.validated_data["code_type"],
        )
        if not ok:
            return Response({"detail": "Invalid or expired code."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": "Verification successful."})


class RequestVerificationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code_type = request.data.get("code_type", "phone")
        record = create_verification_code(request.user, code_type)
        # Phase 1: log OTP in dev; Phase 2: SMS/email dispatch
        return Response(
            {
                "message": f"Verification code sent via {code_type}.",
                "debug_code": record.code if request.user.is_staff else None,
            }
        )


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(phone=serializer.validated_data["phone"]).first()
        if user:
            create_verification_code(user, "password_reset")
        return Response({"message": "If the phone exists, a reset code was sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AuthThrottle]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = User.objects.filter(phone=data["phone"]).first()
        if not user or not verify_code(user, data["code"], "password_reset"):
            return Response({"detail": "Invalid or expired code."}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(data["new_password"])
        user.save()
        return Response({"message": "Password reset successful."})


class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)
