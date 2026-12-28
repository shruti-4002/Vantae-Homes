"""URL patterns for the listings API."""

from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter

from .views import (
    PropertyViewSet,
    UnitViewSet,
    PropertyDocumentViewSet,
    DocumentChunkViewSet,
    VisitBookingViewSet,
    # dashboard & health views
    dashboard_overview,
    dashboard_leads,
    dashboard_visits,
    property_document_upload,
    dashboard_properties_create,
    health,
)

router = DefaultRouter(trailing_slash=False)
router.register(r"properties", PropertyViewSet, basename="property")
router.register(r"units", UnitViewSet, basename="unit")
router.register(r"documents", PropertyDocumentViewSet, basename="document")
router.register(r"chunks", DocumentChunkViewSet, basename="chunk")
router.register(r"visits", VisitBookingViewSet, basename="visit")

urlpatterns = [
    # Router URLs under /api/
    path("", include(router.urls)),
    # Stand‑alone endpoints
    path("health/", health, name="health"),
    path(
        "properties/<slug:slug>/availability/",
        property_document_upload,  # placeholder; replace with real view if needed
        name="property_availability",
    ),
    # Auth token endpoints (SimpleJWT)
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Dashboard endpoints (require IsAuthenticated)
    path("dashboard/overview/", dashboard_overview, name="dashboard_overview"),
    path("dashboard/leads/", dashboard_leads, name="dashboard_leads"),
    path("dashboard/visits/", dashboard_visits, name="dashboard_visits"),
    path(
        "dashboard/properties/<slug:slug>/documents/",
        property_document_upload,
        name="property_document_upload",
    ),
    path("dashboard/properties/", dashboard_properties_create, name="dashboard_properties_create"),
]