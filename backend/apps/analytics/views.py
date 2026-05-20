from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics.services import get_live_metrics, get_period_report, get_revenue_chart
from apps.core.permissions import IsAdminUser


class LiveMetricsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        return Response(get_live_metrics())


class RevenueChartView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        days = int(request.query_params.get("days", 7))
        return Response(get_revenue_chart(days=min(days, 365)))


class PeriodReportView(APIView):
    """GET ?period=daily|weekly|monthly|annual"""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        if period not in ("daily", "weekly", "monthly", "annual"):
            period = "weekly"
        return Response(get_period_report(period))
