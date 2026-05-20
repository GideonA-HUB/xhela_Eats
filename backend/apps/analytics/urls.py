from django.urls import path

from apps.analytics.views import LiveMetricsView, PeriodReportView, RevenueChartView

urlpatterns = [
    path("admin/metrics/live/", LiveMetricsView.as_view(), name="live-metrics"),
    path("admin/analytics/revenue/", RevenueChartView.as_view(), name="revenue-chart"),
    path("admin/analytics/report/", PeriodReportView.as_view(), name="period-report"),
]
