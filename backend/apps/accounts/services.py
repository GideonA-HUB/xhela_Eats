import random
import string
from datetime import timedelta

from django.utils import timezone

from apps.accounts.models import User, VerificationCode


def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def create_verification_code(user: User, code_type: str, hours: int = 1) -> VerificationCode:
    VerificationCode.objects.filter(
        user=user, code_type=code_type, is_used=False
    ).update(is_used=True)
    return VerificationCode.objects.create(
        user=user,
        code=generate_otp(),
        code_type=code_type,
        expires_at=timezone.now() + timedelta(hours=hours),
    )


def verify_code(user: User, code: str, code_type: str) -> bool:
    record = (
        VerificationCode.objects.filter(
            user=user,
            code=code,
            code_type=code_type,
            is_used=False,
            expires_at__gt=timezone.now(),
        )
        .order_by("-created_at")
        .first()
    )
    if not record:
        return False
    record.is_used = True
    record.save(update_fields=["is_used"])
    if code_type == "email":
        user.email_verified = True
    elif code_type == "phone":
        user.phone_verified = True
    user.is_verified = user.email_verified or user.phone_verified
    user.save(update_fields=["email_verified", "phone_verified", "is_verified"])
    return True
