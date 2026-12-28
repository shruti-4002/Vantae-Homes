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
    dashboard_lead_detail,
    dashboard_visit_detail,
    property_document_upload,
    dashboard_properties_create,
    health,
    ai_search,
    ai_compare,
    doc_qa,
    ai_chat,
    ai_chat_detail,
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
    path("dashboard/leads/<int:pk>/", dashboard_lead_detail, name="dashboard_lead_detail"),
    path("dashboard/visits/", dashboard_visits, name="dashboard_visits"),
    path("dashboard/visits/<int:pk>/", dashboard_visit_detail, name="dashboard_visit_detail"),
    path(
        "dashboard/properties/<slug:slug>/documents/",
        property_document_upload,
        name="property_document_upload",
    ),
    path("dashboard/properties/", dashboard_properties_create, name="dashboard_properties_create"),
    path("ai/search/", ai_search, name="ai_search"),
    path("ai/compare/", ai_compare, name="ai_compare"),
    path("properties/<slug:slug>/doc-qa/", doc_qa, name="property_doc_qa"),
    path("ai/chat/", ai_chat, name="ai_chat"),
    path("ai/chat/<uuid:session_id>/", ai_chat_detail, name="ai_chat_detail"),
]