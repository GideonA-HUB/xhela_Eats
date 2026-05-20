from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import SiteSettings
from apps.core.serializers import SiteSettingsPublicSerializer


class SiteSettingsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        settings = SiteSettings.load()
        return Response(SiteSettingsPublicSerializer(settings).data)
