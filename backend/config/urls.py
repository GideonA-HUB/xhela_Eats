from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.core.views import SiteSettingsView
from apps.core.urls import health_check

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("api/v1/site-settings/", SiteSettingsView.as_view(), name="site-settings"),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.vendors.urls")),
    path("api/v1/", include("apps.menus.urls")),
    path("api/v1/", include("apps.orders.urls")),
    path("api/v1/", include("apps.riders.urls")),
    path("api/v1/", include("apps.notifications.urls")),
    path("api/v1/", include("apps.analytics.urls")),
    path("api/v1/", include("apps.support.urls")),
    path("api/v1/", include("apps.tracking.urls")),
    path("api/v1/", include("apps.payments.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]

admin.site.site_header = "DexiRush Administration"
admin.site.site_title = "DexiRush Admin"
admin.site.index_title = "Operations Control Center"
